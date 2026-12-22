#!/usr/bin/env python3
"""Check that requests route to the right skill, using only the skill descriptions.

An agent picks a skill from its name and description alone, so this test gives
a model the same list and asks which skill it would load first for each request.
Cases: every prompt in skills/*/evals/evals.json (expected: that skill, or one in
the case's also_triggers when two skills both fit), plus the
near-miss cases in evals/triggers.json. Prompts that start with "/" are skipped,
because a slash command names its skill.

Needs the Claude Code CLI (`claude`), logged in; it uses your subscription.
No network access is needed beyond that.

Usage:
  python3 scripts/eval_triggers.py                  # all cases, model sonnet
  python3 scripts/eval_triggers.py --model haiku --cases near-miss
  python3 scripts/eval_triggers.py --skill seo-page --skill seo-audit

Writes evals/results/triggers-<model>-<date>.json and prints the misses.
Exit code 1 when accuracy is below --min (default 0.9).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

SYSTEM = """You are a coding agent working in a user's project folder. You have skills: packaged instructions you load before doing a task they cover. You see only each skill's name and description; when a request matches a skill you load it first, and when none fits you just answer.

Available skills:
{catalog}

You will get several numbered requests. Each is independent: the first message of a new session. For each, give the ONE skill you would load first, or "none" if no skill fits. Do not do the tasks.
Reply with JSON only, no prose: {{"1": "skill-name", "2": "none", ...}}"""


def load_skills() -> list[tuple[str, str]]:
    out = []
    for p in sorted(list(ROOT.glob("skills/*/SKILL.md")) + list(ROOT.glob("packs/*/skills/*/SKILL.md"))):
        fm = yaml.safe_load(p.read_text().split("---", 2)[1])
        if fm.get("disable-model-invocation"):
            continue
        out.append((fm["name"], " ".join(fm["description"].split())))
    return out


def load_cases(which: str, only: set[str]) -> list[dict]:
    cases = []
    if which in ("all", "evals"):
        for f in sorted(list(ROOT.glob("skills/*/evals/evals.json")) + list(ROOT.glob("packs/*/skills/*/evals/evals.json"))):
            data = json.loads(f.read_text())
            for e in data["evals"]:
                if e["prompt"].lstrip().startswith("/"):
                    continue
                cases.append({"prompt": e["prompt"], "expect": [data["skill_name"], *e.get("also_triggers", [])], "source": f"{data['skill_name']}#{e['id']}"})
    if which in ("all", "near-miss"):
        data = json.loads((ROOT / "evals" / "triggers.json").read_text())
        for i, c in enumerate(data["cases"], 1):
            cases.append({"prompt": c["prompt"], "expect": c["expect"], "source": f"near-miss#{i}"})
    if only:
        cases = [c for c in cases if set(c["expect"]) & only]
    return cases


def ask(model: str, system: str, batch: list[dict], timeout: int) -> dict:
    body = "\n\n".join(f"{i}. {c['prompt']}" for i, c in enumerate(batch, 1))
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--system-prompt", system]
    # Run outside the repo so no project CLAUDE.md or local skills leak into the test.
    r = subprocess.run(cmd, input=body, capture_output=True, text=True, timeout=timeout, cwd="/")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    m = re.search(r"\{.*\}", r.stdout, re.S)
    if not m:
        raise RuntimeError(f"no JSON in reply: {r.stdout[:300]}")
    return json.loads(m.group(0))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--cases", choices=["all", "evals", "near-miss"], default="all")
    ap.add_argument("--skill", action="append", default=[], help="only cases expecting this skill (repeatable)")
    ap.add_argument("--batch", type=int, default=20, help="requests per call")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--min", type=float, default=0.9, help="minimum accuracy for exit code 0")
    args = ap.parse_args()

    skills = load_skills()
    names = {n for n, _ in skills}
    catalog = "\n".join(f"- {n}: {d}" for n, d in skills)
    system = SYSTEM.format(catalog=catalog)
    cases = load_cases(args.cases, set(args.skill))
    if not cases:
        print("no cases", file=sys.stderr)
        return 2
    batches = [cases[i:i + args.batch] for i in range(0, len(cases), args.batch)]
    print(f"{len(cases)} cases, {len(batches)} calls, model {args.model}", file=sys.stderr)

    with cf.ThreadPoolExecutor(args.workers) as pool:
        futs = {pool.submit(ask, args.model, system, b, args.timeout): b for b in batches}
        for fut in cf.as_completed(futs):
            b = futs[fut]
            try:
                ans = fut.result()
            except Exception as e:  # keep the other batches
                print(f"batch failed: {e}", file=sys.stderr)
                ans = {}
            for i, c in enumerate(b, 1):
                got = str(ans.get(str(i), "error")).strip().lower()
                got = got.split(":")[-1]  # tolerate plugin-namespaced names
                c["got"] = got
                c["ok"] = got in c["expect"]
                c["unknown"] = got not in names and got not in ("none", "error")

    ok = sum(c["ok"] for c in cases)
    errors = sum(c["got"] == "error" for c in cases)
    acc = ok / len(cases)
    misses = [c for c in cases if not c["ok"]]
    out_dir = ROOT / "evals" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"triggers-{args.model}-{dt.date.today().isoformat()}.json"
    out.write_text(json.dumps({"model": args.model, "cases": len(cases), "correct": ok, "accuracy": round(acc, 3),
                               "errors": errors, "misses": misses}, indent=2, ensure_ascii=False) + "\n")
    for c in sorted(misses, key=lambda c: c["source"]):
        print(f"MISS {c['source']:<24} expected {'/'.join(c['expect']):<28} got {c['got']}\n     {c['prompt'][:110]}")
    print(f"\n{ok}/{len(cases)} correct ({acc:.1%}), {errors} errors. Saved {out.relative_to(ROOT)}")
    return 0 if acc >= args.min else 1


if __name__ == "__main__":
    sys.exit(main())
