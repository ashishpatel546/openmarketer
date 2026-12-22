#!/usr/bin/env python3
"""Build wa.me click-to-chat links with prefilled text and a source code, one or many.

Follows references/entry-points.md: the number is the full international number, digits
only (no +, spaces, brackets, dashes or leading zero); the text is UTF-8 percent-encoded
(any script: Devanagari, Arabic, Thai, accents, emoji); each entry point gets its own
source code at the end of the text in brackets, for example "... fees (WEB)", so staff
can label chats by source.

  wa_link.py --phone "+91 98765 43210" --text "नमस्ते, मुझे NEET बैच की फ़ीस जाननी है" --code WEB
  wa_link.py --phone 098765 43210 --country-code 91 --text "Hi, I'd like a table for 4" --code QR-SHOP \\
      --qr reports/qr-shop.png
  wa_link.py --phone 919876543210 --csv entry-points.csv --out reports/wa-links.csv --qr-dir reports/qr

Phone: + or 00 marks an international number; otherwise a leading 0 (trunk prefix) is
dropped and --country-code is added. A number already starting with the country code
and at least 11 digits long is kept. 8 to 15 digits after cleaning, or exit 2.
Text: "\\n" in --text becomes a line break. --code is upper-cased; letters, digits and
hyphens only. Without --code, batch rows use their source as the code (gbp -> GBP).

Batch CSV columns: source, message; optional code, phone (overrides --phone). Output
columns: source, code, phone, message, link, qr_file, warnings.

QR codes (--qr FILE.png|.svg, or --qr-dir with --qr-format) need the optional `segno`
package (pip install segno). Without it the script prints a note and the link (paste it
into any QR generator) and still succeeds. Test every link on Android and iPhone before
printing.

Output: JSON on stdout, or --out FILE (.csv or .json).
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import pathlib
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

CODE_RE = re.compile(r"^[A-Z0-9]+(-[A-Z0-9]+)*$")
MAX_URL = 2000


def normalize_phone(raw: str, country_code: str | None = None) -> str:
    """International digits-only number for wa.me, or OMError."""
    s = (raw or "").strip()
    if not s:
        raise omlib.OMError("no phone number given")
    cc = re.sub(r"\D", "", country_code or "")
    international = s.startswith("+") or re.sub(r"[\s().-]", "", s).startswith("00")
    digits = re.sub(r"\D", "", s)
    if international:
        if digits.startswith("00"):
            digits = digits[2:]
    elif digits.startswith("0"):
        if not cc:
            raise omlib.OMError(f"{raw!r} is a national number (leading 0); pass --country-code, e.g. 91")
        digits = cc + digits.lstrip("0")
    elif cc and not (digits.startswith(cc) and len(digits) >= 11):
        digits = cc + digits
    elif not cc and len(digits) <= 10:
        raise omlib.OMError(f"{raw!r} has no country code; write it as +<country code> <number> "
                            f"or pass --country-code")
    if digits.startswith("0"):
        raise omlib.OMError(f"{raw!r}: an international number cannot start with 0 after the country code")
    if not 8 <= len(digits) <= 15:
        raise omlib.OMError(f"{raw!r} -> {digits}: {len(digits)} digits; a full international number has 8 to 15")
    return digits


def normalize_code(code: str) -> str:
    c = re.sub(r"[^A-Za-z0-9]+", "-", (code or "").strip()).strip("-").upper()
    if c and not CODE_RE.match(c):
        raise omlib.OMError(f"bad source code {code!r}: use letters, digits and hyphens, e.g. QR-SHOP")
    return c


def with_code(text: str, code: str) -> str:
    """Append ' (CODE)' as in entry-points.md, unless the text already ends with it."""
    text = (text or "").rstrip()
    if not code:
        return text
    token = f"({code})"
    if text.endswith(token):
        return text
    return f"{text} {token}" if text else token


def build_link(phone: str, text: str = "") -> str:
    link = f"https://wa.me/{phone}"
    if text:
        link += "?text=" + urllib.parse.quote(text, safe="")
    return link


def make_qr(link: str, path: str) -> str:
    """Save a QR code if segno is installed. Returns the file path, or '' with a note on stderr."""
    try:
        import segno  # type: ignore
    except ImportError:
        print(f"note: QR not made ({path}): install the optional 'segno' package (pip install segno), "
              f"or paste the link into any QR generator: {link}", file=sys.stderr)
        return ""
    try:
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        segno.make(link, error="m").save(path, scale=10, border=4)
    except Exception as e:  # never fail the run over a QR image
        print(f"note: QR not made ({path}): {e}", file=sys.stderr)
        return ""
    print(f"wrote {path}", file=sys.stderr)
    return path


def one(phone: str, text: str, code: str, source: str = "") -> dict:
    code = normalize_code(code)
    msg = with_code(text, code)
    link = build_link(phone, msg)
    warnings = []
    if len(link) > MAX_URL:
        warnings.append(f"link is {len(link)} characters; shorten the message (some apps cut long links)")
    if not code:
        warnings.append("no source code: chats from this entry point can't be counted by source")
    return {"source": source, "code": code, "phone": phone, "message": msg, "link": link, "qr_file": "",
            "warnings": "; ".join(warnings)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--phone", help="business WhatsApp number, any format")
    ap.add_argument("--country-code", help="country calling code for national numbers, e.g. 91, 55, 62")
    ap.add_argument("--text", default="", help="prefilled message (\\n for a line break)")
    ap.add_argument("--code", default="", help="source code appended as ' (CODE)', e.g. WEB, GBP, IG, QR-SHOP")
    ap.add_argument("--csv", help="batch: CSV with source, message[, code, phone]")
    ap.add_argument("--qr", help="single link: save a QR code to this .png or .svg (needs segno)")
    ap.add_argument("--qr-dir", help="batch: save one QR per row in this folder (needs segno)")
    ap.add_argument("--qr-format", choices=["png", "svg"], default="png")
    ap.add_argument("--out", help="write .csv or .json instead of printing JSON")
    a = ap.parse_args(argv)

    if a.csv:
        try:
            text = pathlib.Path(a.csv).read_text(encoding="utf-8-sig")
        except OSError as e:
            raise omlib.OMError(f"cannot read {a.csv}: {e.strerror}")
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(io.StringIO(text))]
        if not rows:
            raise omlib.OMError(f"{a.csv} has no rows")
        default_phone = normalize_phone(a.phone, a.country_code) if a.phone else ""
        out = []
        for i, r in enumerate(rows, start=2):
            src = r.get("source", "")
            try:
                phone = normalize_phone(r["phone"], a.country_code) if r.get("phone") else default_phone
                if not phone:
                    raise omlib.OMError("no phone (give --phone or a phone column)")
                rec = one(phone, r.get("message", "").replace("\\n", "\n"), r.get("code") or src, src)
            except omlib.OMError as e:
                rec = {"source": src, "code": "", "phone": r.get("phone", ""), "message": r.get("message", ""),
                       "link": "", "qr_file": "", "warnings": f"row {i}: {e}"}
            if rec["link"] and a.qr_dir:
                name = omlib.slugify(rec["code"] or src or f"row-{i}") + "." + a.qr_format
                rec["qr_file"] = make_qr(rec["link"], str(pathlib.Path(a.qr_dir) / name))
            out.append(rec)
        print(f"{sum(1 for r in out if r['link'])} of {len(out)} links built", file=sys.stderr)
        omlib.emit(out, a.out)
        return 0

    if not a.phone:
        raise omlib.OMError("give --phone (and --text, --code), or --csv FILE")
    rec = one(normalize_phone(a.phone, a.country_code), a.text.replace("\\n", "\n"), a.code, a.code.lower())
    if a.qr:
        if not a.qr.lower().endswith((".png", ".svg")):
            raise omlib.OMError("--qr must end in .png or .svg")
        rec["qr_file"] = make_qr(rec["link"], a.qr)
    omlib.emit([rec] if a.out and a.out.endswith(".csv") else rec, a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
