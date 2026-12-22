# Testing

OpenMarketer is tested in three layers. The first runs in CI on every push; the other two need a logged-in Claude Code CLI (`claude`) and use your own subscription, so they run on a contributor's machine.

| Layer | Command | What it catches | Cost |
|---|---|---|---|
| 1. Offline checks | `python3 scripts/build.py --check` and `python3 -m pytest -q tests` | Broken frontmatter, links, scripts and pipelines; eval sets in the wrong shape; upstream skill names left in text; a trigger phrase claimed by two skills; script bugs, against a local test site and saved API replies | Free, about 3 seconds |
| 2. Routing | `python3 scripts/eval_triggers.py` | Requests that load the wrong skill, judged from the skill descriptions alone | About 13 short model calls |
| 3. Skill runs | `python3 scripts/eval_skills.py --sample` | What a skill actually does: reads the workspace, follows region rules, writes the right files, stops at gates | One full agent run per case, plus a grading call |

## 1. Offline checks

`tests/test_skill_structure.py` checks every skill, reference, eval set and pipeline:

- relative links in references resolve (code blocks are skipped);
- every skill except the `openmarketer` alias has 3 or more eval cases with prompt, expected output and assertions; `also_triggers` names other real skills; `workspace` names a folder in `evals/workspaces/`;
- no upstream skill name (`ai-seo`, `seo-schema`, `conversion-tracking`, `emails` …) appears in backticks, except in credit lines and the `marketing-plan` mapping table;
- "the `x` skill" and "use x" hand-offs in descriptions name skills that exist;
- no quoted trigger phrase (`'show up in maps'`) appears in two descriptions;
- pipeline outputs go to a shared workspace file or `runs/{run}/`.

The script tests are described in [scripts.md](scripts.md).

## 2. Routing

An agent chooses a skill from its name and description alone. `eval_triggers.py` gives a model the full skill list, as an agent sees it, and asks which skill it would load first for each request. The requests are every eval prompt (the expected answer is that skill, or one in `also_triggers`) plus the near-miss cases in [`evals/triggers.json`](../evals/triggers.json), which target pairs of skills that are easy to confuse and include requests that should load no skill at all. Slash commands are skipped because they name their skill.

```bash
python3 scripts/eval_triggers.py                       # sonnet, all cases
python3 scripts/eval_triggers.py --model haiku         # the weakest model users are likely to run
python3 scripts/eval_triggers.py --skill seo-page --skill seo-audit
```

It prints the misses and saves `evals/results/triggers-<model>-<date>.json`. Results vary a little between runs, so run it twice before chasing a single miss. When a miss shows two skills that both fit, add `also_triggers` to the case; when it shows a description that says the wrong thing, fix the description.

Run it after changing any description. Adding a skill changes the list every other skill competes in, so run the whole set.

## 3. Skill runs

`eval_skills.py` runs real cases headless: `claude -p` with this repo loaded as a plugin, in a fresh copy of a sample workspace in a temporary folder (so the repo's own CLAUDE.md does not leak in). A note tells the agent that nobody will reply, so it lists the questions it would ask and carries on with labelled assumptions, but still stops at approval gates. A second model then grades the reply, the tool calls and the files written against the case's assertions as **pass**, **fail** or **blocked** (the environment prevented it: a made-up domain, no Google login).

```bash
python3 scripts/eval_skills.py --sample                # the spread in evals/sample.json
python3 scripts/eval_skills.py content-brief#3 om#2    # chosen cases
python3 scripts/eval_skills.py --skill copywriting     # every case of one skill
```

Results go to `evals/results/runs/<stamp>/`: per case `transcript.jsonl`, `reply.md`, `files/` and `grade.json`, plus `summary.md` for the run. `evals/results/` is not committed.

The agent may use the file tools, web search and fetch, the skills' own scripts and `python3 -c`; nothing else in the shell.

### Sample workspaces

`evals/workspaces/` holds the starting state for runs:

- `empty`: a workspace with no client, to test onboarding.
- `sharma-dental`: a dental clinic in Kothrud, Pune: regulated (dental advertising rules), customers speak Marathi, Hindi and English, with a brand glossary, keywords.csv (some keywords planned, none mapped) and the India playbook as region.md.

Add a workspace when a case needs a business the existing ones don't cover, and point the case at it with `"workspace"`.

## Results

Baseline from Phase 7 (2026-12-22). Rerun the commands above for current numbers.

**Routing** (242 cases: 180 eval prompts that aren't slash commands, plus 62 near-miss cases):

| Model | Correct | Notes |
|---|---|---|
| sonnet | 97.5% to 98.8% over three runs | All near-miss cases right. The remaining misses move between runs and sit on shared boundaries: one Reel script (video-content or short-video-script), a 300-city-page drop, a LinkedIn-or-not budget question. |
| haiku | about 96% | Also confuses "run the launch pipeline" with the `launch` skill, and sometimes picks a sales-pack skill (braze, sales-enablement) for consumer requests. |

**Skill runs** (sonnet as agent and judge, the 12 cases in `evals/sample.json`): on the first pass, 44 of 55 assertions passed (80%), with 0 blocked; in real runs the expected skill, or an accepted alternative, loaded in 12 of 12. The failures led to these fixes:

- `content-brief` turned a local keyword ("kothrud mein best dentist") into a "how to choose a dentist" guide when the region's rules forbid "best". It now keeps local keywords on a location or service page and leaves out only the forbidden claim.
- `local-seo` never mentioned the local-business pipeline when the owner wanted more calls in general. It now offers it in one line.
- `om` pipelines announced the stage only after finishing it. The command table and pipeline-format.md now say to announce it first, with the total ("Stage 2 of 10: brief").
- Three eval cases were stale (a hard-coded stage count; Diwali 2026 had already passed; a region assertion for a request that names no country) and were rewritten.
- In the harness itself: the agent ran scripts as `python3 -I …`, which the allow list did not cover, and files were cut too short for the judge.

After the fixes, the cases that had failed were run again: ab-testing, content-brief, sms-whatsapp and multilingual-content pass in full. Still open:

- `om#2` (Hinglish clinic request): real routing loads `local-seo` rather than `om`, an accepted alternative, so `om`'s own assertions about onboarding and asking before starting the pipeline don't apply to that run.
- `referrals#3`: the offer timeline is relative (D-35 …), not calendar dates, when there is no region.md to take festival dates from.
- `keyword-research#3`: no marketplace autocomplete (Mercado Libre); see [script-backlog.md](script-backlog.md).
