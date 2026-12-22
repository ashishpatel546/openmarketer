"""Offline structure checks across every skill, reference, eval set and pipeline.

build.py --check covers frontmatter, SKILL.md links, scripts and pipeline skills.
These tests cover what it does not: links inside references, eval sets,
names left over from the upstream packs, and trigger phrases two skills share.
"""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIRS = sorted(p.parent for p in list(ROOT.glob("skills/*/SKILL.md")) + list(ROOT.glob("packs/*/skills/*/SKILL.md")))
NAMES = {d.name for d in SKILL_DIRS}
# Skills that are commands, not tasks: they route to other skills and need no evals.
NO_EVALS = {"openmarketer"}
# Upstream skill names that are also ordinary words or field values (UTM mediums,
# schema properties, URL paths), so a backticked use is not a skill reference.
GENERIC = {"ads", "analytics", "offers", "schema", "seo", "signup", "sms", "social", "video", "shopify", "onboarding"}


def frontmatter(path: Path) -> dict:
    return yaml.safe_load(path.read_text().split("---", 2)[1])


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def md_files():
    for d in SKILL_DIRS:
        yield from sorted(d.rglob("*.md"))


@pytest.mark.parametrize("md", list(md_files()), ids=lambda p: str(p.relative_to(ROOT)))
def test_relative_links_resolve(md):
    text = strip_code(md.read_text())
    broken = []
    for link in re.findall(r"\]\(([^)#\s]+)\)", text):
        if "://" in link or link.startswith(("mailto:", "tel:")):
            continue
        if not (md.parent / link).exists():
            broken.append(link)
    assert not broken, f"broken links: {broken}"


@pytest.mark.parametrize("skill", SKILL_DIRS, ids=lambda p: p.name)
def test_eval_set(skill):
    f = skill / "evals" / "evals.json"
    if skill.name in NO_EVALS:
        return
    assert f.exists(), "every skill needs evals/evals.json"
    data = json.loads(f.read_text())
    assert data.get("skill_name") == skill.name
    evals = data.get("evals", [])
    assert len(evals) >= 3, "at least 3 eval cases"
    ids = [e.get("id") for e in evals]
    assert len(set(ids)) == len(ids), "eval ids must be unique"
    for e in evals:
        assert e.get("prompt", "").strip(), f"eval {e.get('id')}: prompt"
        assert e.get("expected_output", "").strip(), f"eval {e.get('id')}: expected_output"
        a = e.get("assertions")
        assert isinstance(a, list) and a and all(isinstance(x, str) and x.strip() for x in a), \
            f"eval {e.get('id')}: assertions must be a non-empty list of strings"
        also = e.get("also_triggers", [])
        assert isinstance(also, list) and all(x in NAMES and x != skill.name for x in also), \
            f"eval {e.get('id')}: also_triggers must list other existing skills"
        ws = e.get("workspace")
        assert ws is None or (ROOT / "evals" / "workspaces" / ws / ".openmarketer").is_dir(), \
            f"eval {e.get('id')}: workspace '{ws}' is not in evals/workspaces/"
    prompts = [e["prompt"].strip().lower() for e in evals]
    assert len(set(prompts)) == len(prompts), "duplicate eval prompts"


def upstream_only_names() -> set[str]:
    lock = (ROOT / "upstream.lock.json").read_text()
    return set(re.findall(r"skills/([a-z0-9-]+)/", lock)) - NAMES - GENERIC


def test_no_upstream_skill_names():
    """A skill or reference must name OpenMarketer skills, not the upstream ones they were adapted from."""
    stale = upstream_only_names()
    hits = []
    for md in md_files():
        if md.name == "ops-stack.md":  # the mapping table from upstream names to ours
            continue
        for i, line in enumerate(md.read_text().splitlines(), 1):
            if "Adapted from" in line or "OpenMarketer note" in line:
                continue
            for name in re.findall(r"`/?([a-z0-9]+(?:-[a-z0-9]+)*)`", line):
                if name in stale:
                    hits.append(f"{md.relative_to(ROOT)}:{i} `{name}`")
    assert not hits, "upstream skill names (use the OpenMarketer name):\n" + "\n".join(hits)


def test_named_skill_references_exist():
    """'the `x` skill' and 'skill `x`' must point at a skill that exists."""
    hits = []
    pat = re.compile(r"(?:the|use|see)\s+`([a-z0-9]+(?:-[a-z0-9]+)*)`\s+skill", re.I)
    for md in md_files():
        for i, line in enumerate(md.read_text().splitlines(), 1):
            if "Adapted from" in line or "ops-stack" in md.name:
                continue
            for name in pat.findall(line):
                if name not in NAMES:
                    hits.append(f"{md.relative_to(ROOT)}:{i} `{name}`")
    assert not hits, "\n".join(hits)


def quoted_triggers(desc: str) -> list[str]:
    return [q.strip().lower() for q in re.findall(r"(?:^|[\s(])'([^']{4,}?)'(?=[\s,.;:)]|$)", desc)]


def test_trigger_phrases_unique():
    """A quoted trigger phrase in one description must not appear in another, or routing becomes a coin toss."""
    seen: dict[str, str] = {}
    clashes = []
    for d in SKILL_DIRS:
        for phrase in quoted_triggers(frontmatter(d / "SKILL.md").get("description", "")):
            if phrase in seen and seen[phrase] != d.name:
                clashes.append(f"'{phrase}': {seen[phrase]} and {d.name}")
            seen.setdefault(phrase, d.name)
    assert not clashes, "\n".join(clashes)


def test_handoffs_in_descriptions_exist():
    """'use <skill>' hand-offs inside descriptions must name real skills."""
    bad = []
    for d in SKILL_DIRS:
        desc = frontmatter(d / "SKILL.md").get("description", "")
        for name in re.findall(r"\buse ([a-z0-9]+(?:-[a-z0-9]+)+)\b", desc):
            if name not in NAMES:
                bad.append(f"{d.name}: {name}")
    assert not bad, "\n".join(bad)


PIPELINES = sorted((ROOT / "skills/om/pipelines").glob("*.md"))


@pytest.mark.parametrize("pipe", [p for p in PIPELINES if p.name != "README.md"], ids=lambda p: p.stem)
def test_pipeline_outputs_are_runs_or_workspace_files(pipe):
    """Stage outputs go in the client folder (shared files) or runs/{run}/ (this run only)."""
    fm = frontmatter(pipe)
    workspace = {"profile.md", "brand.md", "audience.md", "competitors.md", "region.md", "keywords.csv",
                 "findings.md", "actions.md", "history.jsonl", "connectors.json"}
    for st in fm["stages"]:
        for out in st.get("outputs", []):
            ok = out in workspace or out.startswith(("runs/{run}/", "reports/", "snapshots/"))
            assert ok, f"stage {st['id']}: unexpected output path {out}"
