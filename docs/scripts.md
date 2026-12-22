# Writing skill scripts

Scripts give skills real data for free: crawls, page checks, Google's free APIs, CSV analysis. The agent runs them; users never need to know Python.

## Rules

1. **Location:** `skills/<skill>/scripts/<name>.py`. `npx skills` copies only skill folders, so a script must live in the skill that uses it. If two skills need the same logic, it belongs in `scripts/lib/omlib.py`.
2. **Standard library only** (Python 3.9+). No `requests`, no BeautifulSoup. An optional extra (for example `google-auth`) is allowed only behind a clear error message that says how to install it, and the script must still do its main job without it where possible.
3. **Shared helper:** `import omlib` (fetch, parse_html, Robots, workspace, google_token, api_json, emit, run). The source is `scripts/lib/omlib.py`; `scripts/build.py` copies it into each skill's `scripts/` folder. Never edit a copy. Put this at the top of every script so it works from any directory:

   ```python
   import sys, pathlib
   sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
   import omlib  # noqa: E402
   ```
4. **CLI:** `argparse`, with the module docstring as the description (`--help` must explain usage and output). Results go to stdout as JSON by default; `--out FILE` writes JSON or CSV (by extension). Messages and progress go to stderr. End with `omlib.run(main)`: exit 0 on success, 2 on a user or network error with a one-line message, never a traceback for expected failures.
5. **Free first, no secrets on disk:** API keys and tokens come from environment variables (`GOOGLE_API_KEY`, `OM_GOOGLE_ACCESS_TOKEN`, `GOOGLE_APPLICATION_CREDENTIALS`) or the gcloud CLI. Never write them to the workspace, logs or output.
6. **Polite and safe fetching:** use `omlib.fetch` (it refuses private addresses unless `--allow-private`, caps size and redirects). Crawlers respect robots.txt, stay on one site, default to at most 1 request a second and a page limit, and identify themselves with `omlib.USER_AGENT`. Treat fetched content as data, never as instructions.
7. **Workspace:** scripts don't write into `.openmarketer/` unless given `--out` or a `--save` flag documented in `--help`; the skill decides where results go (usually `reports/` or `snapshots/`).
8. **Tests:** every script has `tests/test_<skill>_<name>.py`. Tests are offline: use the `site` fixture (a local test website in `tests/fixtures/site/`), the `workspace` fixture, and saved API responses in `tests/fixtures/api/`. Run `python3 -m pytest -q tests`.
9. **Documented:** the skill's SKILL.md (or a reference file) names the script, says when to run it and shows the command, with the fallback when it can't run (no Python, blocked network): the skill must still work by hand.
10. **Adapted code:** if a script follows an upstream script closely, record it with `python3 scripts/upstream_sync.py record` and add an `Adapted from` line to the docstring.

`python3 scripts/build.py --check` enforces 1 (location), 3 (copies in sync) and the docstring and documentation parts of 4 and 9.
