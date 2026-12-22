---
name: content-engine
title: Content engine
summary: Turn a topic or keyword into a publish-ready article with meta tags, schema, social posts and an optional video script and newsletter blurb.
input: A topic or keyword, or "next" to take the next planned keyword from keywords.csv.
needs: [profile]
stages:
  - id: research
    skill: keyword-research
    goal: Pick one main keyword and 5–10 supporting ones for this topic, in the customers' language(s), check search intent on the live results, and mark the main one as planned in keywords.csv.
    outputs: [keywords.csv, "runs/{run}/research.md"]
    gate: approve
  - id: brief
    skill: content-brief
    goal: Write the brief for one page on the main keyword, with intent, angle, outline with word counts, questions to answer, E-E-A-T needs, meta tags and internal links.
    outputs: ["runs/{run}/brief.md"]
    gate: approve
  - id: draft
    skill: article-writer
    goal: Write the full article from the approved brief in the brand voice, with title, meta description and internal links.
    outputs: ["runs/{run}/draft.md"]
    gate: auto
  - id: edit
    skill: copy-editing
    goal: Tighten the draft without changing its meaning, keyword placement or voice, and remove AI tells.
    outputs: ["runs/{run}/draft.md"]
    gate: auto
  - id: quality
    skill: content-quality
    goal: Score the edited draft against the brief (helpfulness, E-E-A-T, originality, readability in its language) and fix anything that would fail before the user reads it.
    outputs: ["runs/{run}/article.md", "runs/{run}/quality.md"]
    gate: approve
  - id: languages
    skill: multilingual-content
    goal: Adapt the approved article (title, meta, body, CTAs) into the client's other customer languages or varieties by transcreation, with language-specific keywords and native-review flags.
    outputs: ["runs/{run}/languages/"]
    gate: optional
    when: profile.md lists more than one customer language and the user wants other versions of this article.
  - id: schema
    skill: schema-markup
    goal: Write JSON-LD for the article (Article or BlogPosting, BreadcrumbList, plus any type the content truly supports).
    outputs: ["runs/{run}/schema.jsonld"]
    gate: auto
  - id: social
    skill: social-media
    goal: Write 3–5 posts that promote the article on the platforms in profile.md, each in its platform's format and the customers' language.
    outputs: ["runs/{run}/social.md"]
    gate: approve
  - id: video
    skill: video-content
    goal: Write one short vertical video script (30–60 seconds) built from the article's strongest point.
    outputs: ["runs/{run}/video.md"]
    gate: optional
    when: The business posts video (Reels, Shorts, YouTube or a regional short-video app).
  - id: newsletter
    skill: email-marketing
    goal: Write a short newsletter section or standalone email that sends readers to the article.
    outputs: ["runs/{run}/email.md"]
    gate: optional
    when: The business has an email or WhatsApp list.
---

# Content engine

**Use it when** the user wants a blog post, guide or service page that ranks, or says "write about X", "next article", "content for this keyword". For many near-identical pages from a dataset (one per city or product), use the `programmatic-seo` skill instead.

**The user gets:** a researched, edited article ready to paste into their site, its title and meta description, schema code, social posts, and optionally a video script and newsletter text. Everything is in `runs/<run-id>/`.

## Before stage 1

- **Input `next`:** take the highest-priority row in `keywords.csv` whose status is `planned` or empty and whose `target_url` is blank. If there is none, run the research stage on the business's main service instead.
- **Cannibalisation check:** if `keywords.csv` already maps the main keyword (or a close variant) to a live URL, say so and offer to **refresh that page** instead. A refresh skips `research`, starts at `brief` with the existing page as input, and the `quality` stage compares old and new.
- **Language:** write in the customers' language from `profile.md`. If there are several, ask which one this article is for. The run writes that version first; the optional `languages` stage then adapts it into the others (and `seo-international` handles hreflang).

## Stage notes

- **research → brief:** pass the chosen main keyword, intent and supporting keywords through `state.json` `notes.keyword`, `notes.intent` and `notes.supporting`.
- **draft + edit** run back-to-back without stopping; the user sees the result at the `quality` gate. At that gate show the quality score, the 3 biggest fixes made, word count, and the title and meta description.
- **quality** writes the final text to `article.md`. If the score is still below the skill's pass mark after one fix round, stop at the gate and say what is missing (usually first-hand experience, data or examples only the owner has) rather than padding.
- **schema** is code for the user's developer or CMS; don't add FAQPage for rich results.
- **social** posts link to the article's planned URL; use a placeholder `{ARTICLE_URL}` if it isn't known and add a UTM-tagged version if `utm-attribution` conventions exist in `reports/`.

## Finish

1. Write `runs/<run-id>/summary.md`: title, URL slug, main keyword, files, and a publishing checklist (paste article, add schema, set meta, add 2–3 internal links *to* the new page from existing pages, submit the URL in Search Console, post social on the planned days).
2. Update `keywords.csv`: set the main keyword's status to `drafted` and its `target_url` to the planned URL.
3. Add an action "Publish <title>" (owner `owner`, effort `1h`) and an action "Check rankings for <keyword> in 4 weeks".
4. Suggest the next step: the next planned keyword (`/om run content-engine next`) or, if the site has more than about 20 articles, a `content-quality` refresh pass.
