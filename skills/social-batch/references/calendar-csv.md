# Calendar CSV: our columns and scheduler mappings

Last checked: 2026-12-22. Scheduler import formats change without notice. Before a real import, download the tool's current template and compare its header row with the mapping below. If anything differs, the tool's template wins.

## Contents
- [Our columns](#our-columns)
- [Rules for writing the file](#rules-for-writing-the-file)
- [Scheduler mappings](#scheduler-mappings)
- [What we could not verify](#what-we-could-not-verify)
- [Sources](#sources)

## Our columns

One row per post. The same header row is used by the **short-video-script** skill, so video rows and post rows can live in one file.

| # | Column | Format | Example |
|---|---|---|---|
| 1 | `post_id` | `P-01`, `P-02` …; video rows `V-01` … | `P-07` |
| 2 | `date` | `YYYY-MM-DD` | `2027-01-14` |
| 3 | `time` | `HH:MM`, 24-hour, local | `19:30` |
| 4 | `timezone` | IANA name | `Asia/Kolkata` |
| 5 | `channel` | `instagram`, `facebook`, `linkedin`, `x`, `youtube`, `pinterest`, `threads`, `gbp`, `whatsapp-status`, `whatsapp-channel`, `telegram`, `moj`, `josh`, `tiktok`, `other:<name>` | `instagram` |
| 6 | `format` | `image`, `carousel`, `story`, `reel`, `short`, `text`, `link`, `document`, `poll`, `video`, `gbp-update`, `gbp-offer`, `gbp-event` | `carousel` |
| 7 | `pillar` | one of the client's pillars | `myth-vs-fact` |
| 8 | `language` | ISO 639-1, `+` for mixes | `mr+en` |
| 9 | `hook` | first line or first on-screen text | `दात घासताना रक्त येतं?` |
| 10 | `caption` | full text, without hashtags | … |
| 11 | `hashtags` | space-separated, with `#` | `#PuneDentist #Kothrud` |
| 12 | `cta` | the action in words | `Book on WhatsApp` |
| 13 | `cta_button` | button where the platform has one: `BOOK`, `ORDER`, `SHOP`, `LEARN_MORE`, `SIGN_UP`, `CALL`, or blank | `CALL` |
| 14 | `link` | full URL with UTM tags, or blank | `https://…?utm_source=instagram&utm_medium=social&utm_campaign=jan-batch` |
| 15 | `title` | needed for GBP offers and events, Pinterest, YouTube, video | `Sankranti check-up week` |
| 16 | `start_date` | `YYYY-MM-DD`, GBP offers and events only | `2027-01-14` |
| 17 | `end_date` | `YYYY-MM-DD`, GBP offers and events only | `2027-01-20` |
| 18 | `media_brief` | what to shoot or design; for video, `See V-03 in reports/…-video-scripts.md` | `Close-up of receptionist handing a toothbrush kit; warm light` |
| 19 | `media_file` | file name or public direct URL once made | `p07-kit.jpg` |
| 20 | `alt_text` | screen-reader description; several images separated by ` || ` | … |
| 21 | `moment` | festival, holiday or event name, or blank | `Makar Sankranti` |
| 22 | `source` | report or run this came from, `review:<who>`, or `evergreen` | `runs/20261210-content-engine/article.md` |
| 23 | `status` | `idea`, `drafted`, `approved`, `designed`, `scheduled`, `posted`, `skipped` | `drafted` |
| 24 | `notes` | consent, `[NEED: …]`, sensitivity notes | `Written consent from patient on file` |

Header row (copy exactly):

```
post_id,date,time,timezone,channel,format,pillar,language,hook,caption,hashtags,cta,cta_button,link,title,start_date,end_date,media_brief,media_file,alt_text,moment,source,status,notes
```

## Rules for writing the file

- UTF-8, comma-separated, every text field in double quotes, double quotes inside text doubled (`""`). Line breaks inside a caption are allowed inside quotes.
- No blank rows (some importers stop at the first one).
- Non-Latin scripts (Devanagari, Arabic …): some spreadsheet apps mangle UTF-8 CSV on open. Tell the user to import with "UTF-8" chosen, or open it in Google Sheets. HubSpot's help, for example, asks for XLS/XLSX when text has accented or non-Latin characters.
- Converting for a scheduler: write a **separate file per tool, and usually per channel**, generated from ours. Keep ours as the master.

**Script:** `scripts/calendar_csv.py validate <file>` checks these rules and the platform limits; `convert --to buffer|publer|hootsuite --out-dir <folder>` applies the mappings below (one file per channel, Buffer split at 100 rows or 10 with `--plan free`, Hootsuite times rounded to 5 minutes and emoji removed).

## Scheduler mappings

### Buffer: verified on Buffer's help page

- **Columns:** `Text`, `Image URL`, `Tags`, `Posting Time`; Pinterest also `Board Name` (required), and optional `Title`, `Alt Text`, `Link`. Header names are case-sensitive.
- **Posting Time:** `YYYY-MM-DD HH:mm`, 24-hour, zero-padded. Blank means "next free queue slot".
- **One CSV per channel.** Text and single-image posts only: no video, Reels or carousels by CSV. YouTube is not supported. Instagram rows need an image; Stories can be switched in the queue afterwards. No first comments.
- **Limits:** paid plans up to 100 posts per channel per upload; free plan up to 10, within remaining queue slots. Extra rows are skipped without an error. Tags must already exist in Buffer (they are Buffer labels, not hashtags). Images over 5 MB may fail.
- **Channels:** Buffer's page names Instagram, Facebook, LinkedIn and Pinterest. The script also writes files for X, Threads and Google Business Profile, which Buffer schedules but its CSV page doesn't mention: try one row first. Polls, documents, offers and events go in as plain posts; the script notes which rows lose what.

| Buffer | From our columns |
|---|---|
| `Text` | `caption` + blank line + `hashtags`; add `link` at the end (there is no link column outside Pinterest) |
| `Image URL` | `media_file` as a public direct link ending in a file extension (not a Drive or Dropbox share page) |
| `Tags` | `pillar` |
| `Posting Time` | `date` + space + `time` |
| `Board Name`, `Title`, `Alt Text`, `Link` (Pinterest) | board from the user, `title`, `alt_text`, `link` |

### Publer: verified on Publer's help page

- **Columns, in template order:** Date, Text, Link, Media URL(s), Title, Label(s), Alt text(s), Comment(s), Pin board / FB album / Google category, Post subtype, CTA, Reminder. The help page says 11 columns and lists 12; take the header row from the downloaded template, and keep every column even when empty.
- **Date:** preferred `YYYY/MM/DD HH:MM`, 24-hour. Blank date = Publer auto-schedules.
- **Post subtype:** `Short` (YouTube Shorts), `Reel` or `Story` (Meta), `PDF` (LinkedIn document), `Photo`, `Event`, `Offer` (Google Business).
- **CTA, Google Business posts:** `BOOK`, `ORDER`, `SHOP`, `LEARN_MORE`, `SIGN_UP`, `CALL`; all except `CALL` need a link.
- **CTA, Facebook link posts:** Facebook's own names, such as `SHOP_NOW`, `ORDER_NOW`, `LEARN_MORE`, `SIGN_UP`, `CONTACT_US`, `MESSAGE_PAGE`, `GET_QUOTE` or `BOOK_TRAVEL`. There is no plain `BOOK` or `CALL`; for calls, put the phone number in the post. The script maps ours (`SHOP` → `SHOP_NOW`, `ORDER` → `ORDER_NOW`) and leaves the rest blank with a note. Other networks take no CTA value.
- Multiple media URLs comma-separated, not mixed types; alt texts and comments separated by `||`, one alt text per media URL. A Link value takes precedence over Media URL. Publer recommends a separate CSV per network.

| Publer | From our columns |
|---|---|
| Date | `date` with `-` → `/` + space + `time` |
| Text | `caption` + blank line + `hashtags` |
| Link | `link` (leave blank on image posts you want shown as images) |
| Media URL(s) | `media_file` (public URLs, or Publer media-library links) |
| Title | `title` |
| Label(s) | `pillar` |
| Alt text(s) | `alt_text` |
| Comment(s) | blank, or a first comment if the brand uses them |
| Board / album / Google category | from the user |
| Post subtype | from `format`: `reel`→`Reel`, `story`→`Story`, `short`→`Short`, `document`→`PDF`, `gbp-update`→`Photo`, `gbp-event`→`Event`, `gbp-offer`→`Offer` |
| CTA | `cta_button` |
| Reminder | `TRUE` for posts the owner must publish by hand, else blank |

### Hootsuite: partly verified

Hootsuite's own education page (now redirecting elsewhere; read from its indexed text) describes **Bulk Composer**: download the example CSV from it; column 1 date and time (day-first or month-first, chosen on import; 24-hour; rounded to 5 minutes; at least 10 minutes in the future), column 2 the message, column 3 an optional URL. No images, videos or emoji in the CSV (add them after upload). At most 350 scheduled messages at once, counting those already scheduled. A third-party guide says there is no header row and one file goes to one account; we could not confirm that on a current Hootsuite page.

| Hootsuite column | From our columns |
|---|---|
| 1 date/time | `date` reformatted to the chosen order + `time` |
| 2 message | `caption` + `hashtags` (emoji removed, or added after upload) |
| 3 URL | `link` |

### Meta Business Suite: not verified

We found no Meta help page documenting a CSV import for Facebook or Instagram posts. Business Suite does have a bulk upload for Reels and videos (under More), which takes the video files themselves, not a CSV, and posts to one Facebook Page, not Instagram. Use our CSV as the checklist and schedule in Planner by hand, or use a scheduler above. Check the Planner screen in the client's account before promising anything.

### Later: not verified

We found no Later help page documenting a CSV import of posts; third-party guides disagree. Treat Later as drag-and-drop: upload the media named in `media_file`, then paste `caption` and `hashtags` from our CSV.

### Channels without a bulk import

- **WhatsApp Status and Channels:** posted by hand in the WhatsApp Business app. Set phone reminders from the `date` and `time` columns.
- **Google Business Profile:** post in the profile, or through a scheduler that supports it (Publer above). We did not find an official bulk-post import.
- **Telegram channels:** the app can schedule a message ("Schedule message" on long-press of send); bots can post through the Bot API if a developer sets one up.

## What we could not verify

- Meta Business Suite and Later CSV formats (above).
- Hootsuite's header-row rule and current menu names.
- Any scheduler's limits for the free plan beyond those stated on its own page.
If the user's tool is not listed, ask for its template and map from our columns the same way.

## Sources

- Buffer: https://support.buffer.com/articles/how-to-upload-posts-in-bulk-to-buffer-cTIhl4mv6H
- Publer: https://publer.com/help/en/article/what-csv-template-should-i-use-18qhxcq
- Hootsuite (education page, now redirects): https://education.hootsuite.com/pages/schedule-messages-in-bulk ; third-party guide: https://help.vye.agency/knowledge/how-to-schedule-social-posts-in-hootsuite
- Meta Business Suite (conflicting third-party reports): https://socialrails.com/blog/bulk-social-media-scheduling-guide ; https://sagnikbhattacharya.com/blog/metricool-vs-meta-business-suite-worth-paying
- Later (no official page found; third-party): https://skedcast.com/resources/blog/best-bulk-social-media-scheduling-tools
- HubSpot non-Latin characters note: https://knowledge.hubspot.com/social/bulk-upload-and-schedule-social-posts
