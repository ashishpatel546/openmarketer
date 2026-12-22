#!/usr/bin/env python3
"""Validate a social-batch calendar CSV and convert it for Buffer, Publer or Hootsuite.

validate: checks the file against references/calendar-csv.md (24 columns in order,
post_id, date, time, IANA timezone, channel, format, language, cta_button, status,
GBP offer/event title and dates, blank rows, duplicate post_ids) and the platform limits
in the social-media skill's platform-limits.md and gbp-and-whatsapp-posts.md: caption plus
hashtags length, hashtag counts, title length. Limits marked unverified there (GBP text
and titles) and recommended hashtag ranges give warnings; official limits give errors.
Also warns about images without alt text and links without UTM tags.

  calendar_csv.py validate reports/2027-01-05-social-batch.csv
  calendar_csv.py validate batch.csv --out reports/batch-check.csv    # one row per problem

convert: writes scheduler files from our master CSV, as mapped in calendar-csv.md. Rows
with status skipped or posted are left out. Stops if validation finds errors (--force to
convert anyway).

  calendar_csv.py convert batch.csv --to buffer --out-dir reports/buffer [--board "Tips"] [--plan free]
  calendar_csv.py convert batch.csv --to publer --out-dir reports/publer
  calendar_csv.py convert batch.csv --to hootsuite --out-dir reports/hootsuite [--date-order mdy]

  buffer:    one CSV per channel (Text, Image URL, Tags, Posting Time; Pinterest adds Board
             Name, Title, Alt Text, Link), split into parts of 100 rows (10 with --plan free).
             Text and single-image posts only: video, reel, short and carousel rows, and
             YouTube, TikTok, WhatsApp, Telegram, Moj and Josh rows are skipped with a note.
  publer:    one CSV per channel with the 12 template columns; Date as YYYY/MM/DD HH:MM.
  hootsuite: one CSV per channel, no header row (unconfirmed; compare with the Bulk
             Composer example file): date/time, message, URL. Times are rounded up to 5
             minutes, emoji removed, at most 350 rows.

Scheduler formats were last checked on 2026-12-22; compare with the tool's current template
before importing. Output: JSON summary (errors and warnings with CSV line numbers, files
written) on stdout, or --out FILE (.json, or .csv for the problem list).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import re
import sys
import pathlib
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

COLUMNS = ["post_id", "date", "time", "timezone", "channel", "format", "pillar", "language", "hook", "caption",
           "hashtags", "cta", "cta_button", "link", "title", "start_date", "end_date", "media_brief", "media_file",
           "alt_text", "moment", "source", "status", "notes"]
CHANNELS = ["instagram", "facebook", "linkedin", "x", "youtube", "pinterest", "threads", "gbp", "whatsapp-status",
            "whatsapp-channel", "telegram", "moj", "josh", "tiktok"]
FORMATS = ["image", "carousel", "story", "reel", "short", "text", "link", "document", "poll", "video",
           "gbp-update", "gbp-offer", "gbp-event"]
CTA_BUTTONS = ["", "BOOK", "ORDER", "SHOP", "LEARN_MORE", "SIGN_UP", "CALL"]
STATUSES = ["idea", "drafted", "approved", "designed", "scheduled", "posted", "skipped"]
IMAGE_FORMATS = {"image", "carousel"}
MEDIA_FORMATS = {"image", "carousel", "story", "reel", "short", "video", "document"}

# (max chars of caption + hashtags, verified?) from social-media/references/platform-limits.md and
# social-batch/references/gbp-and-whatsapp-posts.md
TEXT_LIMITS = {"instagram": (2200, True), "facebook": (63206, True), "tiktok": (4000, True),
               "linkedin": (3000, True), "x": (280, False), "youtube": (5000, True), "pinterest": (500, True),
               "threads": (500, True), "gbp": (1500, False), "telegram": (4096, True)}
TELEGRAM_CAPTION = 1024  # media captions, official (Bot API)
# hard hashtag maxima stated as official/platform limits
HASHTAG_MAX = {"instagram": 5, "tiktok": 5, "youtube": 15, "pinterest": 20, "threads": 1}
# recommended ranges from the social-batch SKILL.md (warnings only)
HASHTAG_RANGE = {"instagram": (3, 5), "facebook": (0, 2), "x": (0, 2), "linkedin": (3, 5), "threads": (1, 1),
                 "gbp": (0, 0), "whatsapp-status": (0, 0), "whatsapp-channel": (0, 0)}
TITLE_LIMITS = {"youtube": (100, True), "pinterest": (100, True), "gbp": (58, False)}

BUFFER_CHANNELS = {"instagram", "facebook", "linkedin", "x", "pinterest", "threads", "gbp"}
BUFFER_FORMATS = {"image", "text", "link", "story", "gbp-update", "gbp-offer", "gbp-event", "poll", "document"}
# Buffer's CSV carries text and one image only: these go in as plain posts and lose their extra parts.
BUFFER_DOWNGRADED = {"poll": "the poll options", "document": "the PDF", "gbp-offer": "the offer fields",
                     "gbp-event": "the event fields", "story": "the story format"}
PUBLER_COLUMNS = ["Date", "Text", "Link", "Media URL(s)", "Title", "Label(s)", "Alt text(s)", "Comment(s)",
                  "Pin board / FB album / Google category", "Post subtype", "CTA", "Reminder"]
PUBLER_SUBTYPE = {"reel": "Reel", "story": "Story", "short": "Short", "document": "PDF", "gbp-update": "Photo",
                  "gbp-event": "Event", "gbp-offer": "Offer"}
BY_HAND = {"whatsapp-status", "whatsapp-channel"}
HOOTSUITE_MAX = 350
EMOJI = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF\uFE0F\u200D\u2B50\u2B55"
                   "\u2934\u2935\u3030\u303D\u3297\u3299]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
POST_ID_RE = re.compile(r"^[PV]-\d{2,}$")
LANG_RE = re.compile(r"^[a-z]{2}(\+[a-z]{2})*$")
URL_FILE_RE = re.compile(r"^https?://\S+\.(jpe?g|png|gif|webp|heic|mp4|mov|pdf)(\?\S*)?$", re.I)


def _zone_ok(name: str) -> bool | None:
    """True/False if the zone database can tell, None if it is missing (e.g. Windows without tzdata)."""
    if not re.match(r"^[A-Za-z]+(/[A-Za-z0-9_+\-]+)+$|^UTC$", name):
        return False
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(name)
        return True
    except ImportError:
        return None
    except Exception:
        try:
            import zoneinfo
            return False if zoneinfo.available_timezones() else None
        except Exception:
            return None


def _date(s: str) -> dt.date | None:
    if not DATE_RE.match(s or ""):
        return None
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def full_text(r: dict) -> str:
    cap, tags = r.get("caption", "").strip(), r.get("hashtags", "").strip()
    return f"{cap}\n\n{tags}" if cap and tags else cap or tags


def read_calendar(path: str) -> tuple[list[str], list[tuple[int, dict]], list[int]]:
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise omlib.OMError(f"{path} is not UTF-8; save it as 'CSV UTF-8'")
    except OSError as e:
        raise omlib.OMError(f"cannot read {path}: {e.strerror}")
    reader = csv.reader(io.StringIO(text))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise omlib.OMError(f"{path} is empty")
    rows, blanks = [], []
    start = 2
    for raw in reader:
        line = start
        start = reader.line_num + 1
        if not any(c.strip() for c in raw):
            blanks.append(line)
            continue
        rows.append((line, {h: (raw[i] if i < len(raw) else "") for i, h in enumerate(header)}))
    return header, rows, blanks


def validate(header: list[str], rows: list[tuple[int, dict]], blanks: list[int], expect_utm: bool = True) -> list[dict]:
    probs: list[dict] = []

    def add(level, line, post_id, column, msg):
        probs.append({"level": level, "line": line, "post_id": post_id, "column": column, "message": msg})

    missing = [c for c in COLUMNS if c not in header]
    if missing:
        add("error", 1, "", ",".join(missing), f"missing columns: {', '.join(missing)}")
    extra = [h for h in header if h not in COLUMNS]
    if extra:
        add("warning", 1, "", ",".join(extra), f"unknown columns: {', '.join(extra)}")
    if not missing and [h for h in header if h in COLUMNS] != COLUMNS:
        add("warning", 1, "", "", "columns are not in the documented order; copy the header row from calendar-csv.md")
    for b in blanks:
        add("error", b, "", "", "blank row (some importers stop at the first one); delete it")

    ids = Counter(r.get("post_id", "").strip() for _, r in rows)
    for line, r in rows:
        g = lambda k: (r.get(k) or "").strip()  # noqa: E731
        pid, ch, fmt, status = g("post_id"), g("channel"), g("format"), g("status")
        if not POST_ID_RE.match(pid):
            add("error", line, pid, "post_id", f"post_id '{pid}' should look like P-01 or V-01")
        elif ids[pid] > 1:
            add("error", line, pid, "post_id", f"duplicate post_id {pid}")
        if not _date(g("date")):
            add("error", line, pid, "date", f"date '{g('date')}' is not a valid YYYY-MM-DD date")
        if not g("time"):
            add("warning", line, pid, "time", "no time: schedulers put the post in the next free slot")
        elif not TIME_RE.match(g("time")):
            add("error", line, pid, "time", f"time '{g('time')}' is not HH:MM (24-hour)")
        tz = g("timezone")
        ok = _zone_ok(tz) if tz else False
        if ok is False:
            add("error", line, pid, "timezone", f"timezone '{tz}' is not an IANA name like Asia/Kolkata")
        if ch not in CHANNELS and not re.match(r"^other:\S+$", ch):
            add("error", line, pid, "channel", f"channel '{ch}' is not one of {', '.join(CHANNELS)}, other:<name>")
        if fmt not in FORMATS:
            add("error", line, pid, "format", f"format '{fmt}' is not one of {', '.join(FORMATS)}")
        if fmt.startswith("gbp-") and ch != "gbp":
            add("warning", line, pid, "format", f"format {fmt} is for channel gbp")
        if g("language") and not LANG_RE.match(g("language")):
            add("warning", line, pid, "language", f"language '{g('language')}' should be ISO 639-1, e.g. hi or mr+en")
        if g("cta_button") not in CTA_BUTTONS:
            add("error", line, pid, "cta_button", f"cta_button '{g('cta_button')}' is not one of "
                                                  f"{', '.join(c for c in CTA_BUTTONS if c)} or blank")
        elif g("cta_button") and g("cta_button") != "CALL" and not g("link"):
            add("warning", line, pid, "cta_button", f"{g('cta_button')} needs a link")
        if status not in STATUSES:
            add("error", line, pid, "status", f"status '{status}' is not one of {', '.join(STATUSES)}")
        if fmt in ("gbp-offer", "gbp-event"):
            for k in ("title", "start_date", "end_date"):
                if not g(k):
                    add("error", line, pid, k, f"{fmt} needs {k}")
        for k in ("start_date", "end_date"):
            if g(k) and not _date(g(k)):
                add("error", line, pid, k, f"{k} '{g(k)}' is not a valid YYYY-MM-DD date")
        if _date(g("start_date")) and _date(g("end_date")) and _date(g("end_date")) < _date(g("start_date")):
            add("error", line, pid, "end_date", "end_date is before start_date")
        if status not in ("idea", "skipped") and not (g("caption") or g("hook")):
            add("warning", line, pid, "caption", "no caption")
        if "[NEED:" in g("caption") or "[NEED:" in g("hook"):
            add("warning", line, pid, "caption", "caption still has a [NEED: ...] gap")

        text = full_text(r)
        n = len(text)
        if ch in TEXT_LIMITS:
            limit, verified = TEXT_LIMITS[ch]
            if ch == "telegram" and fmt in MEDIA_FORMATS:
                limit = TELEGRAM_CAPTION
            if n > limit:
                if ch == "x":
                    add("warning", line, pid, "caption", f"{n} characters with hashtags; X allows 280 "
                                                         f"(25,000 only with Premium)")
                else:
                    add("error" if verified else "warning", line, pid, "caption",
                        f"{n} characters with hashtags; {ch} limit is {limit:,}" + ("" if verified else " (unverified)"))
        tags = g("hashtags").split()
        bad = [t for t in tags if not t.startswith("#")]
        if bad:
            add("warning", line, pid, "hashtags", f"hashtags must start with #: {' '.join(bad)}")
        if len(tags) != len(set(t.lower() for t in tags)):
            add("warning", line, pid, "hashtags", "repeated hashtag")
        if "#" in g("caption") and re.search(r"(^|\s)#\w", g("caption")):
            add("warning", line, pid, "caption", "hashtags inside the caption; keep them in the hashtags column")
        if ch in HASHTAG_MAX and len(tags) > HASHTAG_MAX[ch]:
            add("error", line, pid, "hashtags", f"{len(tags)} hashtags; {ch} allows at most {HASHTAG_MAX[ch]}")
        elif ch in HASHTAG_RANGE:
            lo, hi = HASHTAG_RANGE[ch]
            if not lo <= len(tags) <= hi and status not in ("idea", "skipped"):
                want = "none" if hi == 0 else f"{lo}-{hi}" if lo != hi else str(lo)
                add("warning", line, pid, "hashtags", f"{len(tags)} hashtags; recommended for {ch}: {want}")
        if ch in TITLE_LIMITS and g("title"):
            limit, verified = TITLE_LIMITS[ch]
            if len(g("title")) > limit:
                add("error" if verified else "warning", line, pid, "title",
                    f"title is {len(g('title'))} characters; {ch} limit is {limit}" + ("" if verified else " (unverified)"))
        if ch in ("youtube", "pinterest") and not g("title") and status not in ("idea", "skipped"):
            add("warning", line, pid, "title", f"{ch} posts need a title")
        if (fmt in IMAGE_FORMATS or ch == "pinterest") and not g("alt_text"):
            add("warning", line, pid, "alt_text", "image without alt text")
        if expect_utm and g("link") and "utm_source=" not in g("link"):
            add("warning", line, pid, "link", "link has no UTM tags (use the utm-attribution taxonomy)")
        if ch == "gbp" and re.search(r"(\+?\d[\s-]?){9,}|@\w", g("caption")):
            add("warning", line, pid, "caption", "phone number, email or handle in a GBP post may get it removed; "
                                                "use the Call button")
    return probs


# ---------------------------------------------------------------------------- convert

def _rows_for(rows):
    out = defaultdict(list)
    for line, r in rows:
        if (r.get("status") or "").strip() in ("skipped", "posted"):
            continue
        ch = (r.get("channel") or "").strip()
        out[ch].append((line, r))
    return out


def _write(path: pathlib.Path, header: list[str] | None, rows: list[list[str]]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    if header:
        w.writerow(header)
    w.writerows(rows)
    path.write_text(buf.getvalue(), encoding="utf-8")
    return str(path)


def _safe(ch: str) -> str:
    return omlib.slugify(ch.replace("other:", "other-"))


def convert_buffer(rows, out_dir: pathlib.Path, board: str, per_file: int, notes: list[str]) -> list[str]:
    files = []
    tzs = {(r.get("timezone") or "").strip() for _, r in rows}
    if len(tzs) > 1:
        notes.append(f"several timezones ({', '.join(sorted(tzs))}): Buffer uses each channel's own timezone")
    for ch, items in sorted(_rows_for(rows).items()):
        if ch not in BUFFER_CHANNELS:
            notes.append(f"{ch}: {len(items)} rows skipped (no Buffer CSV import for this channel)")
            continue
        out = []
        for line, r in items:
            fmt = r.get("format", "").strip()
            if fmt not in BUFFER_FORMATS:
                notes.append(f"line {line} {r.get('post_id')}: {fmt} skipped (Buffer CSV takes text and "
                             f"single-image posts only)")
                continue
            if fmt in BUFFER_DOWNGRADED:
                notes.append(f"line {line} {r.get('post_id')}: {fmt} goes to Buffer as a plain post without "
                             f"{BUFFER_DOWNGRADED[fmt]}; add them in Buffer after import")
            media = r.get("media_file", "").strip()
            if media and not URL_FILE_RE.match(media):
                notes.append(f"line {line} {r.get('post_id')}: Image URL must be a public direct link ending in "
                             f"a file extension, got '{media}'")
            if ch == "instagram" and not media:
                notes.append(f"line {line} {r.get('post_id')}: Instagram rows need an image")
            t = r.get("time", "").strip()
            when = f"{r.get('date', '').strip()} {t}" if t else ""
            text = full_text(r)
            if ch == "pinterest":
                out.append([text, media, r.get("pillar", ""), when, board, r.get("title", ""),
                            r.get("alt_text", ""), r.get("link", "")])
            else:
                link = r.get("link", "").strip()
                out.append([f"{text}\n\n{link}" if link else text, media, r.get("pillar", ""), when])
        if not out:
            continue
        header = ["Text", "Image URL", "Tags", "Posting Time"]
        if ch == "pinterest":
            header += ["Board Name", "Title", "Alt Text", "Link"]
            if not board:
                notes.append("pinterest: Board Name is required by Buffer; pass --board or fill it in")
        parts = [out[i:i + per_file] for i in range(0, len(out), per_file)]
        for n, part in enumerate(parts, start=1):
            name = f"buffer-{_safe(ch)}" + (f"-{n}" if len(parts) > 1 else "") + ".csv"
            files.append(_write(out_dir / name, header, part))
        if len(parts) > 1:
            notes.append(f"{ch}: {len(out)} posts split into {len(parts)} files of up to {per_file} "
                         f"(Buffer skips extra rows without an error)")
    notes.append("Buffer Tags must already exist as labels in Buffer; Posting Time is in the channel's timezone")
    return files


# Publer's CTA column: Google Business posts take our values as they are; Facebook link posts use
# Facebook's own button names; other networks have no CTA column value.
PUBLER_FB_CTA = {"SHOP": "SHOP_NOW", "ORDER": "ORDER_NOW", "LEARN_MORE": "LEARN_MORE", "SIGN_UP": "SIGN_UP"}


def publer_cta(ch: str, cta: str) -> tuple[str, str]:
    """Return (value for Publer's CTA column, note or '')."""
    if not cta:
        return "", ""
    if ch == "gbp":
        return cta, ""
    if ch == "facebook":
        if cta in PUBLER_FB_CTA:
            return PUBLER_FB_CTA[cta], ""
        return "", f"Facebook has no {cta} button in Publer; left blank (for calls, put the phone number in the post)"
    return "", f"{ch} posts take no CTA button in Publer; left blank"


def convert_publer(rows, out_dir: pathlib.Path, board: str, notes: list[str]) -> list[str]:
    files = []
    for ch, items in sorted(_rows_for(rows).items()):
        out = []
        for line, r in items:
            g = lambda k: (r.get(k) or "").strip()  # noqa: E731
            when = f"{g('date').replace('-', '/')} {g('time')}".strip() if g("date") else ""
            cta, why = publer_cta(ch, g("cta_button"))
            if why:
                notes.append(f"line {line} {g('post_id')}: {why}")
            if cta and cta != "CALL" and not g("link"):
                notes.append(f"line {line} {g('post_id')}: Publer CTA {cta} needs a link")
            alt = "||".join(a.strip() for a in g("alt_text").split("||")) if g("alt_text") else ""
            out.append([when, full_text(r), g("link"), g("media_file"), g("title"), g("pillar"), alt, "",
                        board if ch in ("pinterest", "facebook", "gbp") else "", PUBLER_SUBTYPE.get(g("format"), ""),
                        cta, "TRUE" if ch in BY_HAND else ""])
        files.append(_write(out_dir / f"publer-{_safe(ch)}.csv", PUBLER_COLUMNS, out))
    notes.append("Publer: compare the header with the template you download from Publer; the template wins")
    return files


def _hootsuite_time(date: str, time: str, order: str) -> str:
    d = dt.date.fromisoformat(date)
    h, m = (int(x) for x in time.split(":"))
    stamp = dt.datetime(d.year, d.month, d.day, h, m)
    if m % 5:
        stamp += dt.timedelta(minutes=5 - m % 5)
    day = stamp.strftime("%d/%m/%Y") if order == "dmy" else stamp.strftime("%m/%d/%Y")
    return f"{day} {stamp.strftime('%H:%M')}"


def convert_hootsuite(rows, out_dir: pathlib.Path, order: str, notes: list[str]) -> list[str]:
    files, total = [], 0
    for ch, items in sorted(_rows_for(rows).items()):
        out = []
        for line, r in items:
            g = lambda k: (r.get(k) or "").strip()  # noqa: E731
            if not (_date(g("date")) and TIME_RE.match(g("time"))):
                notes.append(f"line {line} {g('post_id')}: skipped, Hootsuite needs a date and time")
                continue
            msg = " ".join(x for x in (g("caption"), g("hashtags")) if x)
            clean = EMOJI.sub("", msg)
            if clean != msg:
                notes.append(f"line {line} {g('post_id')}: emoji removed (add them after upload)")
            if g("media_file"):
                notes.append(f"line {line} {g('post_id')}: attach {g('media_file')} after upload (no media in CSV)")
            out.append([_hootsuite_time(g("date"), g("time"), order), re.sub(r"[ \t]{2,}", " ", clean).strip(),
                        g("link")])
        if out:
            files.append(_write(out_dir / f"hootsuite-{_safe(ch)}.csv", None, out))
            total += len(out)
    if total > HOOTSUITE_MAX:
        notes.append(f"{total} messages: Hootsuite allows at most {HOOTSUITE_MAX} scheduled at once, "
                     f"counting those already scheduled")
    notes.append(f"Hootsuite: dates written {'day' if order == 'dmy' else 'month'}-first; choose the same on "
                 f"import. Times must be at least 10 minutes in the future. No header row (unconfirmed): compare "
                 f"with Bulk Composer's example CSV")
    return files


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="check the calendar CSV")
    c = sub.add_parser("convert", help="write scheduler CSVs")
    for p in (v, c):
        p.add_argument("csv")
        p.add_argument("--no-utm-check", action="store_true", help="don't warn about links without UTM tags")
        p.add_argument("--out", help="write the report (.json, or .csv for the problem list)")
    c.add_argument("--to", required=True, choices=["buffer", "publer", "hootsuite"])
    c.add_argument("--out-dir", required=True, help="folder for the scheduler files")
    c.add_argument("--board", default="", help="Pinterest board (Buffer, Publer) or FB album / Google category")
    c.add_argument("--plan", choices=["paid", "free"], default="paid", help="Buffer: 100 (paid) or 10 (free) per file")
    c.add_argument("--date-order", choices=["dmy", "mdy"], default="dmy", help="Hootsuite date order")
    c.add_argument("--force", action="store_true", help="convert even when validation finds errors")
    a = ap.parse_args(argv)

    header, rows, blanks = read_calendar(a.csv)
    probs = validate(header, rows, blanks, expect_utm=not a.no_utm_check)
    errors = [p for p in probs if p["level"] == "error"]
    report = {"file": a.csv, "posts": len(rows), "valid": not errors, "errors": len(errors),
              "warnings": len(probs) - len(errors),
              "by_channel": dict(Counter((r.get("channel") or "").strip() for _, r in rows)), "problems": probs}

    if a.cmd == "convert":
        if errors and not a.force:
            for p in errors[:10]:
                print(f"line {p['line']} {p['post_id']} {p['column']}: {p['message']}", file=sys.stderr)
            raise omlib.OMError(f"{len(errors)} validation errors; fix them or pass --force")
        if [h for h in COLUMNS if h not in header]:
            raise omlib.OMError("cannot convert: required columns are missing")
        out_dir, notes = pathlib.Path(a.out_dir), []
        if a.to == "buffer":
            files = convert_buffer(rows, out_dir, a.board, 10 if a.plan == "free" else 100, notes)
        elif a.to == "publer":
            files = convert_publer(rows, out_dir, a.board, notes)
        else:
            files = convert_hootsuite(rows, out_dir, a.date_order, notes)
        for f in files:
            print(f"wrote {f}", file=sys.stderr)
        report.update({"to": a.to, "files": files, "notes": notes,
                       "check": "Formats last checked 2026-12-22; compare with the tool's current template."})

    if a.out and a.out.endswith(".csv"):
        omlib.emit(probs or [{"level": "", "line": "", "post_id": "", "column": "", "message": "no problems"}], a.out)
        if a.cmd == "convert":
            omlib.emit({k: v for k, v in report.items() if k != "problems"})
    else:
        omlib.emit(report, a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
