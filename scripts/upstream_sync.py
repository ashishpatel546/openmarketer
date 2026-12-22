#!/usr/bin/env python3
"""Track the upstream skills OpenMarketer adapts, and report when they change.

    python3 scripts/upstream_sync.py fetch                      # clone or update upstream/<repo> (git-ignored)
    python3 scripts/upstream_sync.py record <skill> <repo> <path> [<path> ...]
                                                                # note that <skill> was adapted from these files at upstream HEAD
    python3 scripts/upstream_sync.py check                      # list adapted sources that changed upstream since recorded
    python3 scripts/upstream_sync.py accept <skill>             # after reviewing (and porting) the changes, move <skill> to upstream HEAD

The record is upstream.lock.json; scripts/build.py turns it into CREDITS.md.
Nothing here edits a skill: porting a change is always a reviewed, manual step.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "upstream.lock.json"
UPSTREAM = ROOT / "upstream"


def git(repo: str, *args: str, check: bool = True) -> str:
    res = subprocess.run(["git", "-C", str(UPSTREAM / repo), *args], capture_output=True, text=True)
    if check and res.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed in upstream/{repo}: {res.stderr.strip()}")
    return res.stdout


def file_at(repo: str, commit: str, path: str) -> bytes | None:
    res = subprocess.run(["git", "-C", str(UPSTREAM / repo), "show", f"{commit}:{path}"], capture_output=True)
    return res.stdout if res.returncode == 0 else None


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))


def save(lock: dict) -> None:
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def head(repo: str) -> str:
    return git(repo, "rev-parse", "HEAD").strip()


def need_clone(repo: str) -> None:
    if not (UPSTREAM / repo / ".git").exists():
        sys.exit(f"upstream/{repo} is missing; run: python3 scripts/upstream_sync.py fetch")


def cmd_fetch(lock: dict, _args) -> None:
    UPSTREAM.mkdir(exist_ok=True)
    for repo, info in lock["repos"].items():
        target = UPSTREAM / repo
        if not (target / ".git").exists():
            print(f"cloning {repo}")
            subprocess.run(["git", "clone", "--filter=blob:none", "--quiet", info["url"], str(target)], check=True)
            continue
        if git(repo, "rev-parse", "--is-shallow-repository").strip() == "true":
            git(repo, "fetch", "--quiet", "--unshallow")
        git(repo, "fetch", "--quiet", "origin")
        branch = git(repo, "rev-parse", "--abbrev-ref", "origin/HEAD", check=False).strip() or "origin/main"
        git(repo, "reset", "--quiet", "--hard", branch)
        print(f"{repo}: {head(repo)[:7]}")


def cmd_record(lock: dict, args) -> None:
    if args.repo not in lock["repos"]:
        sys.exit(f"unknown repo '{args.repo}'; known: {', '.join(lock['repos'])}")
    need_clone(args.repo)
    commit = head(args.repo)
    entries = [e for e in lock["sources"].get(args.skill, []) if not (e["repo"] == args.repo and e["path"] in args.paths)]
    for path in args.paths:
        data = file_at(args.repo, commit, path)
        if data is None:
            sys.exit(f"{args.repo}:{path} does not exist at {commit[:7]}")
        entries.append({"repo": args.repo, "path": path, "commit": commit, "sha256": sha(data),
                        "recorded": dt.date.today().isoformat()})
    lock["sources"][args.skill] = entries
    save(lock)
    print(f"recorded {len(args.paths)} source(s) for {args.skill} at {args.repo}@{commit[:7]}")


def cmd_check(lock: dict, _args) -> None:
    changed = 0
    for skill, entries in sorted(lock["sources"].items()):
        for e in entries:
            need_clone(e["repo"])
            now = file_at(e["repo"], "HEAD", e["path"])
            if now is None:
                print(f"GONE     {skill}: {e['repo']}:{e['path']} no longer exists upstream")
                changed += 1
            elif sha(now) != e["sha256"]:
                log = git(e["repo"], "log", "--oneline", f"{e['commit']}..HEAD", "--", e["path"], check=False).strip()
                print(f"CHANGED  {skill}: {e['repo']}:{e['path']}")
                for line in (log.splitlines() or ["(history unavailable; run fetch to unshallow)"])[:5]:
                    print(f"           {line}")
                print(f"           review: git -C upstream/{e['repo']} diff {e['commit'][:7]} HEAD -- {e['path']}")
                changed += 1
    total = sum(len(v) for v in lock["sources"].values())
    print(f"{changed} of {total} tracked source file(s) changed upstream")
    sys.exit(1 if changed else 0)


def cmd_accept(lock: dict, args) -> None:
    entries = lock["sources"].get(args.skill)
    if not entries:
        sys.exit(f"no sources recorded for '{args.skill}'")
    for e in entries:
        need_clone(e["repo"])
        data = file_at(e["repo"], "HEAD", e["path"])
        if data is None:
            sys.exit(f"{e['repo']}:{e['path']} is gone upstream; edit upstream.lock.json by hand")
        e.update(commit=head(e["repo"]), sha256=sha(data), recorded=dt.date.today().isoformat())
    save(lock)
    print(f"{args.skill}: sources moved to upstream HEAD; run python3 scripts/build.py to refresh CREDITS.md")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch")
    r = sub.add_parser("record")
    r.add_argument("skill")
    r.add_argument("repo")
    r.add_argument("paths", nargs="+")
    sub.add_parser("check")
    a = sub.add_parser("accept")
    a.add_argument("skill")
    args = ap.parse_args()
    {"fetch": cmd_fetch, "record": cmd_record, "check": cmd_check, "accept": cmd_accept}[args.cmd](load(), args)


if __name__ == "__main__":
    main()
