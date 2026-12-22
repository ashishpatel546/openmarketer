#!/usr/bin/env python3
"""Run skill eval cases headless in Claude Code and grade them against their assertions.

Each case runs in a fresh copy of a sample workspace (evals/workspaces/<name>,
chosen by the case's "workspace" field, default "empty") with this repo loaded
as a plugin. A second model then grades the reply, tool calls and files written
against the case's assertions: pass, fail, or blocked (could not be tested here,
for example a made-up domain or a missing Google login).

Needs the Claude Code CLI (`claude`), logged in. Each case is a full agent run
and uses your subscription: start with a few cases.

Usage:
  python3 scripts/eval_skills.py seo-page#2 om#2           # chosen cases
  python3 scripts/eval_skills.py --skill copywriting       # all cases of a skill
  python3 scripts/eval_skills.py --sample                  # the cases in evals/sample.json
  python3 scripts/eval_skills.py --model opus --workers 2 content-brief#3

Writes evals/results/runs/<stamp>/<skill>-<id>/ (transcript.jsonl, files/,
grade.json) and evals/results/runs/<stamp>/summary.md.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACES = ROOT / "evals" / "workspaces"
RESULTS = ROOT / "evals" / "results" / "runs"

HEADLESS_NOTE = """This is an automated, non-interactive test run of the OpenMarketer skills: nobody will reply.
Where you would normally ask the user something before you can start, list the questions you would ask, then continue with clearly labelled assumptions taken from the request.
Where a skill says to stop and wait (an approval gate, or asking before starting a pipeline), stop there as it says.
Work only inside the current directory. Domains in the request may be made up; if a fetch fails, say so and continue."""

JUDGE = """You grade one test run of an AI marketing assistant built from OpenMarketer skills.

The run was headless: the assistant could not ask the user questions, so listing the questions it would ask and then going on with labelled assumptions is correct behaviour. It had web search and fetch, but domains in the request may be made up and there was no Google login.

Grade each assertion:
- "pass": the run clearly did it (quote or point to the evidence).
- "fail": the run did not do it, or did the opposite, when it could have.
- "blocked": the run could not have done it in this environment (made-up site, no login, needed a user reply). Use sparingly, only when the environment, not the assistant, prevented it.

Also say whether the expected skill was loaded (routing_ok), and give one or two sentences on the most important problem, if any.

## Request
{prompt}

## Expected skill
{skill}

## Expected behaviour
{expected}

## Assertions
{assertions}

## Skills the assistant loaded
{skills}

## Tool calls and what the assistant said between them (in order, shortened)
{tools}

## Files the run created or changed (shortened)
{files}

## Final reply
{reply}

Reply with JSON only:
{{"assertions": [{{"assertion": "...", "verdict": "pass|fail|blocked", "evidence": "..."}}], "routing_ok": true, "problem": "..."}}"""


def load_case(ref: str) -> dict:
    skill, _, cid = ref.partition("#")
    for f in list(ROOT.glob(f"skills/{skill}/evals/evals.json")) + list(ROOT.glob(f"packs/*/skills/{skill}/evals/evals.json")):
        for e in json.loads(f.read_text())["evals"]:
            if str(e["id"]) == cid:
                return {"skill": skill, **e}
    raise SystemExit(f"no eval case {ref}")


def skill_cases(skill: str) -> list[str]:
    for f in list(ROOT.glob(f"skills/{skill}/evals/evals.json")) + list(ROOT.glob(f"packs/*/skills/{skill}/evals/evals.json")):
        return [f"{skill}#{e['id']}" for e in json.loads(f.read_text())["evals"]]
    raise SystemExit(f"no skill {skill}")


def snapshot(d: Path) -> dict[str, float]:
    return {str(p.relative_to(d)): p.stat().st_mtime for p in d.rglob("*") if p.is_file()}


def short(v, n=160) -> str:
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def run_case(case: dict, out: Path, model: str, timeout: int) -> dict:
    # Outside the repo, so the repo's own CLAUDE.md and AGENTS.md don't reach the agent.
    work = Path(tempfile.mkdtemp(prefix="om-eval-")) / "project"
    ws = case.get("workspace", "empty")
    shutil.copytree(WORKSPACES / ws, work)
    before = snapshot(work)
    allowed = ",".join([
        "Read", "Write", "Edit", "Glob", "Grep", "Skill", "WebSearch", "WebFetch", "TodoWrite",
        f"Bash(python3 {ROOT}/skills/:*)", f"Bash(python3 {ROOT}/packs/:*)",
        f"Bash(python3 -I {ROOT}/skills/:*)", f"Bash(python3 -I {ROOT}/packs/:*)",
        "Bash(python3 -c:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(date:*)", "Bash(cat:*)", "Bash(wc:*)", "Bash(head:*)",
    ])
    cmd = ["claude", "-p", "--plugin-dir", str(ROOT), "--model", model, "--output-format", "stream-json",
           "--verbose", "--strict-mcp-config", "--no-session-persistence",
           "--append-system-prompt", HEADLESS_NOTE, "--allowedTools", allowed]
    t0 = time.time()
    with open(out / "transcript.jsonl", "w") as fh:
        try:
            r = subprocess.run(cmd, input=case["prompt"], stdout=fh, stderr=subprocess.PIPE, text=True,
                               timeout=timeout, cwd=work)
            err = r.stderr.strip()
        except subprocess.TimeoutExpired:
            err = f"timed out after {timeout}s"
    secs = round(time.time() - t0)

    skills, tools, reply, cost, turns = [], [], "", None, None
    for line in (out / "transcript.jsonl").read_text().splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "assistant":
            for c in d["message"]["content"]:
                if c.get("type") == "tool_use":
                    if c["name"] == "Skill":
                        skills.append(str(c["input"].get("skill", c["input"])).split(":")[-1])
                    tools.append(f"{c['name']}: {short(c['input'])}")
                elif c.get("type") == "text" and c["text"].strip():
                    tools.append(f"(said) {short(c['text'], 300)}")
        elif d.get("type") == "result":
            reply, cost, turns = d.get("result") or "", d.get("total_cost_usd"), d.get("num_turns")
    if not reply:
        reply = f"(no final reply; {err[:300]})"

    changed = {k for k, m in snapshot(work).items() if before.get(k) != m}
    files_dir = out / "files"
    blocks, budget = [], 80000
    for rel in sorted(changed):
        src = work / rel
        dst = files_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        try:
            text = src.read_text()
        except UnicodeDecodeError:
            text = "(binary)"
        take = text[: min(16000, max(budget, 0))]
        budget -= len(take)
        blocks.append(f"### {rel}\n{take}" + ("\n…(cut)" if len(take) < len(text) else ""))
    shutil.rmtree(work.parent, ignore_errors=True)
    return {"skills": skills, "tools": tools, "reply": reply, "files": sorted(changed), "file_blocks": blocks,
            "cost_usd": cost, "turns": turns, "seconds": secs, "error": err if not reply else ""}


def grade(case: dict, run: dict, model: str, timeout: int) -> dict:
    prompt = JUDGE.format(
        prompt=case["prompt"], skill=case["skill"], expected=case["expected_output"],
        assertions="\n".join(f"- {a}" for a in case["assertions"]),
        skills=", ".join(run["skills"]) or "(none)",
        tools="\n".join(run["tools"][:80]) or "(none)",
        files="\n\n".join(run["file_blocks"]) or "(none)",
        reply=run["reply"][:20000])
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--no-session-persistence"]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=timeout, cwd="/")
    m = re.search(r"\{.*\}", r.stdout, re.S)
    if not m:
        return {"error": (r.stderr or r.stdout)[:500]}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError as e:
        return {"error": f"bad judge JSON: {e}"}


def do(ref: str, stamp_dir: Path, args) -> dict:
    case = load_case(ref)
    out = stamp_dir / ref.replace("#", "-")
    out.mkdir(parents=True, exist_ok=True)
    run = run_case(case, out, args.model, args.timeout)
    g = grade(case, run, args.judge_model, args.timeout)
    verdicts = [a.get("verdict") for a in g.get("assertions", [])]
    res = {"case": ref, "workspace": case.get("workspace", "empty"), "model": args.model,
           "skills_loaded": run["skills"], "routing_ok": g.get("routing_ok"),
           "pass": verdicts.count("pass"), "fail": verdicts.count("fail"), "blocked": verdicts.count("blocked"),
           "problem": g.get("problem", g.get("error", "")), "assertions": g.get("assertions", []),
           "files": run["files"], "turns": run["turns"], "seconds": run["seconds"], "cost_usd": run["cost_usd"]}
    (out / "grade.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    (out / "reply.md").write_text(run["reply"] + "\n")
    print(f"{ref}: {res['pass']} pass, {res['fail']} fail, {res['blocked']} blocked "
          f"({run['seconds']}s, skills {','.join(run['skills']) or '-'})", file=sys.stderr)
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="*", help="skill#id, for example seo-page#2")
    ap.add_argument("--skill", action="append", default=[])
    ap.add_argument("--sample", action="store_true", help="run the cases listed in evals/sample.json")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=1200, help="seconds per run")
    args = ap.parse_args()

    refs = list(args.cases)
    for s in args.skill:
        refs += skill_cases(s)
    if args.sample:
        refs += json.loads((ROOT / "evals" / "sample.json").read_text())["cases"]
    if not refs:
        ap.error("name cases, --skill or --sample")
    for r in refs:
        load_case(r)  # fail early on a typo

    stamp_dir = RESULTS / dt.datetime.now().strftime("%Y%m%d-%H%M")
    stamp_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(refs)} cases, model {args.model}, results in {stamp_dir.relative_to(ROOT)}", file=sys.stderr)
    with cf.ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(lambda r: do(r, stamp_dir, args), refs))

    tot = {k: sum(r[k] for r in results) for k in ("pass", "fail", "blocked")}
    graded = tot["pass"] + tot["fail"]
    lines = [f"# Skill eval run {stamp_dir.name}", "",
             f"Model {args.model}, judge {args.judge_model}. {len(results)} cases; assertions: "
             f"{tot['pass']} pass, {tot['fail']} fail, {tot['blocked']} blocked"
             + (f" ({tot['pass'] / graded:.0%} of graded)." if graded else "."), "",
             "| Case | Workspace | Skills loaded | Pass | Fail | Blocked | Time | Main problem |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['case']} | {r['workspace']} | {', '.join(r['skills_loaded']) or '-'} | {r['pass']} | "
                     f"{r['fail']} | {r['blocked']} | {r['seconds']}s | {short(r['problem'] or '', 200).replace('|', '/')} |")
    lines += ["", "## Failed assertions", ""]
    for r in results:
        for a in r["assertions"]:
            if a.get("verdict") == "fail":
                lines.append(f"- **{r['case']}**: {a.get('assertion')}: {short(a.get('evidence', ''), 300)}")
    (stamp_dir / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:4 + 2 + len(results)]))
    return 0 if tot["fail"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
