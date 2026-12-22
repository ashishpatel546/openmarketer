# Pipeline format

A pipeline chains skills into one job, with an approval gate between stages and saved state so it can stop and resume. The agent is the orchestrator: there is no runner program, and the agent follows this file.

Pipelines live in `skills/om/pipelines/<name>.md`.

## File shape

```markdown
---
name: content-engine
title: Content engine
summary: Turn a topic into a published-ready article, schema and social posts.
input: A topic or keyword.       # what the user gives when starting the run
needs: [profile]                 # workspace files that must exist first
stages:
  - id: research
    skill: keyword-research
    goal: Pick the main keyword and 5–10 supporting ones for the topic.
    outputs: [keywords.csv, runs/{run}/research.md]
    gate: approve
  - id: brief
    skill: content-brief
    goal: Outline, angle, questions to answer, internal links.
    outputs: [runs/{run}/brief.md]
    gate: approve
  - id: draft
    skill: article-writer
    goal: Write the article from the brief in the brand voice.
    outputs: [runs/{run}/draft.md]
    gate: approve
  - id: video
    skill: video-content
    goal: One short video script from the article's strongest point.
    outputs: [runs/{run}/video.md]
    gate: optional
    when: The business posts video.
---

# Content engine

(When to use it, what the user gets, and stage notes the frontmatter can't express.)
```

### Stage fields

| Field | Meaning |
|---|---|
| `id` | Short name, unique within the pipeline |
| `skill` | The skill that does the work (it must exist; `scripts/build.py` checks this) |
| `goal` | One sentence the agent passes to the skill as its task |
| `outputs` | Files the stage must write. `{run}` is the run id |
| `gate` | `approve` = stop, show a summary and wait for the user. `auto` = continue. `optional` = ask whether to run this stage at all |
| `when` | Optional condition in plain words, for example "only if the site has more than 50 pages". Check it from the workspace before the stage; if it is clearly false, skip the stage and record it in `skipped` with the reason. If unsure, ask |

### Pipeline fields

| Field | Meaning |
|---|---|
| `name` | Same as the file name; used in `/om run <name>` |
| `title`, `summary` | Shown in the `/om` pipeline list (`summary` is generated into the om skill by `scripts/build.py`) |
| `input` | What the user gives when starting. Ask for it if `/om run <name>` came without one |
| `needs` | Workspace files that must exist. If `profile` is missing, run the short onboarding first, then start the run |

### Outputs inside a pipeline

A stage writes its main result to the `outputs` paths listed for it. The skill's usual side effects still happen: findings, actions, `keywords.csv`, `snapshots/` and the profile files it owns. A skill's standalone report in `reports/` is not needed inside a run unless the stage lists `reports/`.

## Running a pipeline

1. **Start:** create `runs/<run-id>/` with run id `YYYYMMDD-HHMM-<pipeline>`, and write `state.json`:

   ```json
   {"pipeline":"content-engine","run":"20261222-1040-content-engine","started":"2026-12-22T10:40:00+05:30",
    "input":"diabetes diet for Indian vegetarians","stage":"research","done":[],"skipped":[],"notes":{}}
   ```
2. **For each stage:** first tell the user which stage this is, in one line before any work on it ("Stage 2 of 10: brief", where 10 is the number of stages in the pipeline file, optional ones included), then run the skill with the stage goal and the workspace context, and write the outputs.
3. **At an `approve` gate:** first save `"waiting": "<stage id>"` in `state.json` (the stage's outputs are written; only the user's answer is missing), then show a short summary (what was produced, the 3–5 key decisions, file paths) and offer: **approve** (continue), **change** (redo with feedback), **skip** (record it in `skipped`) or **stop** (save and end; it can be resumed later). Don't continue without an answer.
4. **After each stage,** update `state.json` (`done`, the next `stage`, and any `notes` later stages need), so `/om resume` can pick up even in a new session.
5. **At the end:** write `runs/<run-id>/summary.md`, append to `history.jsonl`, add any new findings and actions, and tell the user what to do next.

## Resume

`/om resume` lists unfinished runs (a `state.json` whose `stage` is not `done`) for the active client and continues the chosen one from its current stage. It re-reads earlier stage outputs instead of trusting memory.

If `waiting` is set, don't redo that stage: show its gate summary again from the saved outputs and ask for the answer. On **approve**, move the stage to `done`, clear `waiting` and continue. On **change**, redo the stage with the feedback. If the user answers the gate in a later message without saying "resume" ("approved, our prices are…"), treat it the same way: find the waiting run and continue it.
