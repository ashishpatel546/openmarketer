#!/usr/bin/env python3
"""Validate OpenMarketer skills and regenerate the files derived from them.

    python3 scripts/build.py          # validate and write generated sections
    python3 scripts/build.py --check  # validate; fail if anything would change (for CI)

Generated content:
  - the workspace block in every skill (from templates/workspace-block.md)
  - the skill catalog and pipeline list in skills/om/SKILL.md
  - CREDITS.md (from upstream.lock.json)
  - version fields in the Codex manifests (copied from the Claude manifests)

Needs PyYAML (pip install pyyaml). Nothing else.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PACKS = {"core": ROOT / "skills", "sales": ROOT / "packs" / "sales" / "skills"}
PIPELINES = ROOT / "skills" / "om" / "pipelines"
OM_SKILL = ROOT / "skills" / "om" / "SKILL.md"
WORKSPACE_TEMPLATE = ROOT / "templates" / "workspace-block.md"
LOCK = ROOT / "upstream.lock.json"
CREDITS = ROOT / "CREDITS.md"

# Claude Code shows about 30,000 characters of skill descriptions in total, shared
# with every other installed skill; past that, skills show as a bare name.
DESC_MAX = 400
DESC_TOTAL_MAX = 18_000
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NO_WORKSPACE_BLOCK = {"om", "openmarketer"}
CATEGORIES = ["core", "seo", "content", "social", "growth", "ads", "analytics", "regions", "sales"]

errors: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def split_frontmatter(text: str, where: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        err(f"{where}: missing YAML frontmatter")
        return {}, text
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        err(f"{where}: bad YAML frontmatter: {e}")
        return {}, text
    return data, text[m.end():]


def replace_block(text: str, key: str, body: str, where: str) -> str:
    start, end = f"<!-- om:{key}:start -->", f"<!-- om:{key}:end -->"
    if start not in text or end not in text:
        err(f"{where}: missing {start} ... {end} markers")
        return text
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body.strip()}\n{end}{tail}"


def load_skills() -> list[dict]:
    skills, seen = [], {}
    for pack, folder in PACKS.items():
        for path in sorted(folder.glob("*/SKILL.md")):
            rel = path.relative_to(ROOT)
            text = path.read_text(encoding="utf-8")
            fm, _ = split_frontmatter(text, str(rel))
            name, desc = fm.get("name"), fm.get("description")
            folder_name = path.parent.name
            if name != folder_name:
                err(f"{rel}: name '{name}' must equal folder name '{folder_name}'")
            if not isinstance(name, str) or not NAME_RE.match(name) or len(name) > 64:
                err(f"{rel}: name must be lowercase words joined by hyphens, at most 64 characters")
            if not isinstance(desc, str) or not desc.strip():
                err(f"{rel}: description is required")
                desc = ""
            elif len(desc) > DESC_MAX:
                err(f"{rel}: description is {len(desc)} characters; the limit is {DESC_MAX}")
            if fm.get("license") is None:
                err(f"{rel}: license is required (MIT for our own skills; keep the source licence for adapted ones)")
            category = (fm.get("metadata") or {}).get("category")
            if category not in CATEGORIES:
                err(f"{rel}: metadata.category must be one of {', '.join(CATEGORIES)}")
            if name in seen:
                err(f"{rel}: skill name '{name}' already used by {seen[name]}")
            seen[name] = rel
            for link in re.findall(r"\]\(([^)#\s]+)\)", text):
                if "://" in link or link.startswith("mailto:"):
                    continue
                if not (path.parent / link).exists():
                    err(f"{rel}: broken link to {link}")
            skills.append({"pack": pack, "name": name, "desc": desc.strip(), "category": category,
                           "path": path, "text": text, "user_only": bool(fm.get("disable-model-invocation"))})
    total = sum(len(s["desc"]) for s in skills if not s["user_only"])
    if total > DESC_TOTAL_MAX:
        err(f"descriptions total {total} characters across all packs; the budget is {DESC_TOTAL_MAX}")
    return skills


def load_pipelines(skill_names: set[str]) -> list[dict]:
    out = []
    for path in sorted(PIPELINES.glob("*.md")):
        if path.name == "README.md":
            continue
        rel = path.relative_to(ROOT)
        fm, _ = split_frontmatter(path.read_text(encoding="utf-8"), str(rel))
        if fm.get("name") != path.stem:
            err(f"{rel}: name must equal the file name '{path.stem}'")
        stages = fm.get("stages") or []
        if not stages:
            err(f"{rel}: needs at least one stage")
        ids = set()
        for i, st in enumerate(stages, 1):
            sid = st.get("id")
            if not sid or sid in ids:
                err(f"{rel}: stage {i} needs a unique id")
            ids.add(sid)
            if st.get("skill") not in skill_names:
                err(f"{rel}: stage '{sid}' uses unknown skill '{st.get('skill')}'")
            if st.get("gate") not in {"approve", "auto", "optional"}:
                err(f"{rel}: stage '{sid}' gate must be approve, auto or optional")
            if not st.get("goal"):
                err(f"{rel}: stage '{sid}' needs a goal")
        out.append({"name": fm.get("name"), "summary": fm.get("summary", ""), "stages": len(stages)})
    return out


def cell(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ")


def catalog(skills: list[dict]) -> str:
    order = {c: i for i, c in enumerate(CATEGORIES)}
    rows = ["| Skill | Category | Use it for |", "|---|---|---|"]
    core = sorted((s for s in skills if s["pack"] == "core"), key=lambda s: (order[s["category"]], s["name"]))
    rows += [f"| `{s['name']}` | {s['category']} | {cell(s['desc'])} |" for s in core]
    sales = sorted((s for s in skills if s["pack"] == "sales"), key=lambda s: s["name"])
    if sales:
        rows += ["", "**Optional sales pack** (`openmarketer-sales`; present only if installed):", "",
                 "| Skill | Use it for |", "|---|---|"]
        rows += [f"| `{s['name']}` | {cell(s['desc'])} |" for s in sales]
    return "\n".join(rows)


def pipeline_list(pipes: list[dict]) -> str:
    if not pipes:
        return "_No pipelines yet._"
    rows = ["| Pipeline | Stages | What it does |", "|---|---|---|"]
    rows += [f"| `{p['name']}` | {p['stages']} | {cell(p['summary'])} |" for p in pipes]
    return "\n".join(rows)


def credits() -> str:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    lines = ["# Credits", "",
             "OpenMarketer adapts work from these MIT-licensed projects. Full licence texts are in "
             "[THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES). This file is generated from `upstream.lock.json` "
             "by `scripts/build.py`; don't edit it by hand.", "",
             "| Project | Licence | Copyright |", "|---|---|---|"]
    for name, r in lock["repos"].items():
        url = r["url"].removesuffix(".git")
        lines.append(f"| [{name}]({url}) | {r['license']} | {r['copyright'].removeprefix('Copyright (c) ')} |")
    lines += ["", "FLOW framework prompts © Daniel Agrici, CC BY 4.0 (https://github.com/AgriciDaniel/flow), "
              "where included.", "", "## Adapted skills", ""]
    if not lock["sources"]:
        lines.append("_None yet._")
    else:
        lines += ["| OpenMarketer skill | Based on | Source commit |", "|---|---|---|"]
        for skill in sorted(lock["sources"]):
            for src in lock["sources"][skill]:
                url = lock["repos"][src["repo"]]["url"].removesuffix(".git")
                link = f"[{src['repo']}/{src['path']}]({url}/blob/{src['commit']}/{src['path']})"
                lines.append(f"| `{skill}` | {link} | `{src['commit'][:7]}` |")
    return "\n".join(lines) + "\n"


def synced_codex_manifest(claude_manifest: Path, codex_manifest: Path) -> tuple[Path, str] | None:
    if not claude_manifest.exists() or not codex_manifest.exists():
        return None
    src = json.loads(claude_manifest.read_text(encoding="utf-8"))
    dst = json.loads(codex_manifest.read_text(encoding="utf-8"))
    for key in ("name", "version", "description", "license"):
        if key in src:
            dst[key] = src[key]
    return codex_manifest, json.dumps(dst, indent=2, ensure_ascii=False) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="fail instead of writing if generated files are stale")
    args = ap.parse_args()

    skills = load_skills()
    pipes = load_pipelines({s["name"] for s in skills})
    block = WORKSPACE_TEMPLATE.read_text(encoding="utf-8")

    outputs: dict[Path, str] = {}
    for s in skills:
        if s["name"] in NO_WORKSPACE_BLOCK:
            continue
        outputs[s["path"]] = replace_block(s["text"], "workspace", block, str(s["path"].relative_to(ROOT)))
    om_text = OM_SKILL.read_text(encoding="utf-8")
    om_text = replace_block(om_text, "catalog", catalog(skills), "skills/om/SKILL.md")
    om_text = replace_block(om_text, "pipelines", pipeline_list(pipes), "skills/om/SKILL.md")
    outputs[OM_SKILL] = om_text
    outputs[CREDITS] = credits()
    for base in (ROOT, ROOT / "packs" / "sales"):
        synced = synced_codex_manifest(base / ".claude-plugin" / "plugin.json", base / ".codex-plugin" / "plugin.json")
        if synced:
            outputs[synced[0]] = synced[1]

    if errors:
        print("Build failed:", *[f"  - {e}" for e in errors], sep="\n", file=sys.stderr)
        return 1

    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.check:
        if stale:
            print("Generated files are out of date; run python3 scripts/build.py:", file=sys.stderr)
            for p in stale:
                print(f"  - {p.relative_to(ROOT)}", file=sys.stderr)
            return 1
    else:
        for p in stale:
            p.write_text(outputs[p], encoding="utf-8")
            print(f"wrote {p.relative_to(ROOT)}")

    model_chars = sum(len(s["desc"]) for s in skills if not s["user_only"])
    print(f"ok: {len(skills)} skills ({sum(s['pack'] == 'core' for s in skills)} core), {len(pipes)} pipelines, "
          f"descriptions {model_chars}/{DESC_TOTAL_MAX} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())
