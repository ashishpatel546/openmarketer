# Pipeline format

A pipeline chains skills into one job, with an approval gate between stages and saved state so it can stop and resume. The agent is the orchestrator: there is no runner program, and the agent follows this file.

Pipelines live in `skills/om/pipelines/<name>.md`.

## File shape

```markdown
---
name: content-engine
title: Content engine
summary: Turn a topic into a published-ready article, schema and social posts.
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
    skill: copywriting
    goal: Write the article from the brief in the brand voice.
    outputs: [runs/{run}/draft.md]
    gate: approve
  - id: social
    skill: social-batch
    goal: Five platform posts that point to the article.
    outputs: [runs/{run}/social.csv]
    gate: auto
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
| `when` | Optional condition in plain words, for example "only if the site has more than 50 pages" |

## Running a pipeline

1. **Start:** create `runs/<run-id>/` with run id `YYYYMMDD-HHMM-<pipeline>`, and write `state.json`:

   ```json
   {"pipeline":"content-engine","run":"20261222-1040-content-engine","started":"2026-12-22T10:40:00+05:30",
    "input":"diabetes diet for Indian vegetarians","stage":"research","done":[],"skipped":[],"notes":{}}
   ```
2. **For each stage:** tell the user which stage this is ("Stage 2 of 4: brief"), run the skill with the stage goal and the workspace context, and write the outputs.
3. **At an `approve` gate:** show a short summary (what was produced, the 3–5 key decisions, file paths) and offer: **approve** (continue), **change** (redo with feedback), **skip** (record it in `skipped`) or **stop** (save and end; it can be resumed later). Don't continue without an answer.
4. **After each stage,** update `state.json` (`done`, the next `stage`, and any `notes` later stages need), so `/om resume` can pick up even in a new session.
5. **At the end:** write `runs/<run-id>/summary.md`, append to `history.jsonl`, add any new findings and actions, and tell the user what to do next.

## Resume

`/om resume` lists unfinished runs (a `state.json` whose `stage` is not `done`) for the active client and continues the chosen one from its current stage. It re-reads earlier stage outputs instead of trusting memory.
