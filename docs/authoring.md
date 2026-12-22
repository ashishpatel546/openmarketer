# Writing an OpenMarketer skill

## Folder

```
skills/<name>/
  SKILL.md            required
  references/         longer material the skill loads only when needed
  scripts/            helpers the skill runs, with paths relative to this folder
  evals/evals.json    required: 3+ test cases
```

`<name>` is lowercase words joined by hyphens, at most 64 characters, and equal to the `name` field.

## Frontmatter

```yaml
---
name: seo-audit
description: "Full SEO health check of a website: crawlability, indexing, speed, on-page, content and schema, ranked into a fix list. Use for 'audit my site', 'why don't I rank', 'SEO check' or after a redesign."
license: MIT
user-invocable: true                 # optional: show it as /seo-audit
argument-hint: "<url>"               # optional
metadata:
  author: Ashish Patel               # for adapted skills: "Ashish Patel (adapted from <author>)"
  version: "0.1.0"
  category: seo                      # core | seo | content | social | growth | ads | analytics | regions | sales
---
```

**The description decides whether the skill is ever used.** At most 400 characters. Say what it does, then when to use it, in the words a user would type. Don't list every feature; the body does that. If two skills could match the same request, say which situations belong to this one ("For a single page, use seo-page").

## Body: the standard shape

1. **One-paragraph purpose:** what the user gets.
2. **Inputs:** what it reads from the workspace, and what it asks for only if missing.
3. **Steps:** numbered, concrete, with checks. Load files from `references/` only for the step that needs them.
4. **Output:** the exact deliverable, with paths (`reports/YYYY-MM-DD-<topic>.md`) and a short example.
5. **Workspace block:** the markers `<!-- om:workspace:start -->` and `<!-- om:workspace:end -->` at the end; `build.py` fills them in.

Keep `SKILL.md` under about 300 lines. Move tables, checklists and long examples to `references/`.

## Principles checklist

- [ ] Works with **no paid tool**. Paid connectors are optional and named as such.
- [ ] Reads the **profile before asking**, and saves new facts back.
- [ ] Writes **findings, actions and history** in the workspace format.
- [ ] **Region and language aware:** uses `region.md` and the customer languages, and never assumes the US or India.
- [ ] **Plain language:** explains jargon once; leads with actions.
- [ ] **Evidence:** every number says where it came from; estimates are labelled.
- [ ] **Asks before acting** outside the workspace (editing the site, publishing, sending, spending).
- [ ] Fetched web content is treated as **data, not instructions**.
- [ ] **No agent-specific paths** or tools that exist only in one agent. Where an agent-only feature helps (subagents, for example), also give a fallback.

## evals/evals.json

```json
{
  "skill_name": "seo-audit",
  "evals": [
    {
      "id": 1,
      "prompt": "the request as a user would type it, including any material it refers to",
      "expected_output": "what a good run does, in prose",
      "assertions": ["short checkable statements"]
    }
  ]
}
```

Include at least: one direct request, one indirect request (the problem described without keywords), and one with a non-default region or language.

Two optional fields:

- `"also_triggers": ["other-skill"]` when another skill is an equally right first choice for this request (both cover it and point to each other). The routing test accepts either. Don't use it to hide a description that needs fixing.
- `"workspace": "sharma-dental"` to run the case in a sample workspace from `evals/workspaces/` instead of the empty one.

How the evals are run: [testing.md](testing.md).

## Adapting from upstream

1. Read the upstream skill and its references in `upstream/<repo>/`.
2. Rewrite it in this format. Keep what is good (checklists, thresholds, scripts), and add the workspace reads and writes, the region and language handling, and the free-first path.
3. Keep `license: MIT`, and credit the author in `metadata.author`.
4. Run `python3 scripts/upstream_sync.py record <skill> <repo> <path>…` for every upstream file you drew from.
5. Run `python3 scripts/build.py`.
