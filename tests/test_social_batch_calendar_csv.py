"""Offline tests for skills/social-batch/scripts/calendar_csv.py."""
from __future__ import annotations

import csv
import io
import json

import pytest

from conftest import load_script

cal = load_script("social-batch", "calendar_csv")
HEADER = ("post_id,date,time,timezone,channel,format,pillar,language,hook,caption,hashtags,cta,cta_button,link,"
          "title,start_date,end_date,media_brief,media_file,alt_text,moment,source,status,notes")
LINK = "https://ex.com/?utm_source=instagram&utm_medium=social&utm_campaign=jan-batch"


def row(**kw):
    base = {c: "" for c in cal.COLUMNS}
    base.update({"post_id": "P-01", "date": "2027-01-14", "time": "19:30", "timezone": "Asia/Kolkata",
                 "channel": "instagram", "format": "image", "pillar": "myth-vs-fact", "language": "mr+en",
                 "hook": "दात घासताना रक्त येतं?", "caption": "दात घासताना रक्त येतं? 🦷 Here is why.",
                 "hashtags": "#PuneDentist #Kothrud #DentalCare", "cta": "Book on WhatsApp", "link": LINK,
                 "media_file": "https://cdn.ex.com/p01.jpg", "alt_text": "A toothbrush kit", "source": "evergreen",
                 "status": "approved"})
    base.update(kw)
    return base


def write(tmp_path, rows, header=HEADER, blank_after=None):
    buf = io.StringIO()
    buf.write(header + "\n")
    w = csv.DictWriter(buf, fieldnames=cal.COLUMNS, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for i, r in enumerate(rows):
        w.writerow(r)
        if blank_after == i:
            buf.write("\n")
    p = tmp_path / "batch.csv"
    p.write_text(buf.getvalue(), encoding="utf-8")
    return str(p)


def run(capsys, args):
    assert cal.main(args) == 0
    return json.loads(capsys.readouterr().out)


def problems(report, level=None):
    return [(p["line"], p["column"], p["message"]) for p in report["problems"] if level in (None, p["level"])]


def test_header_matches_doc():
    assert HEADER.split(",") == cal.COLUMNS and len(cal.COLUMNS) == 24


def test_valid_file(tmp_path, capsys):
    r = run(capsys, ["validate", write(tmp_path, [row(), row(post_id="P-02", channel="facebook",
                                                             hashtags="#Pune")])])
    assert r["valid"] and r["errors"] == 0 and r["warnings"] == 0, r["problems"]


def test_errors_and_warnings(tmp_path, capsys):
    rows = [
        row(),
        row(post_id="P-01"),  # duplicate
        row(post_id="P-3", date="2027-02-30", time="7:30pm", timezone="IST", channel="snapchat", format="gif",
            status="done", cta_button="WHATSAPP"),
        row(post_id="P-04", hashtags="#a #b #c #d #e #f", alt_text="", link="https://ex.com/no-utm"),
        row(post_id="P-05", channel="x", caption="x" * 300, hashtags=""),
        row(post_id="P-06", channel="gbp", format="gbp-offer", title="T" * 70, hashtags="#nope",
            caption="Call 98765 43210 today", start_date="2027-01-20", end_date="2027-01-14"),
        row(post_id="P-07", channel="threads", format="text", caption="y" * 501, hashtags="#one"),
        row(post_id="P-08", channel="telegram", format="image", caption="z" * 1100, hashtags=""),
        row(post_id="V-01", channel="youtube", format="short", title="", caption="ok", hashtags=""),
        row(post_id="P-09", channel="other:sharechat", language="Marathi", cta_button="BOOK", link=""),
    ]
    r = run(capsys, ["validate", write(tmp_path, rows, blank_after=0)])
    assert not r["valid"]
    errs = problems(r, "error")
    warns = problems(r, "warning")
    cols = lambda lst: {c for _, c, _ in lst}  # noqa: E731
    assert any("blank row" in m for _, _, m in errs)
    assert any("duplicate post_id P-01" in m for _, _, m in errs)
    p3 = [e for e in errs if e[0] == 5]
    for c in ("post_id", "date", "time", "timezone", "channel", "format", "status", "cta_button"):
        assert c in cols(p3), c
    line_p3 = [ln for ln, c, m in errs if c == "date"][0]
    assert line_p3 == 5  # header 1, P-01 2, blank 3, P-01 4, P-3 5
    assert any("6 hashtags; instagram allows at most 5" in m for _, _, m in errs)
    assert any("image without alt text" in m for _, _, m in warns)
    assert any("no UTM" in m for _, _, m in warns)
    assert any("X allows 280" in m for _, _, m in warns)  # warning, not error
    assert any("(unverified)" in m and "title" in c for _, c, m in warns)  # GBP title 58, unverified
    assert any("recommended for gbp: none" in m for _, _, m in warns)
    assert any("end_date is before" in m for _, _, m in errs)
    assert any("Call button" in m for _, _, m in warns)
    assert any("threads limit is 500" in m for _, _, m in errs)
    assert any("telegram limit is 1,024" in m for _, _, m in errs)
    assert any("youtube posts need a title" in m for _, _, m in warns)
    assert any("ISO 639-1" in m for _, _, m in warns)
    assert any("BOOK needs a link" in m for _, _, m in warns)
    last = max(ln for ln, _, _ in problems(r))
    assert not any(ln == last and c == "channel" for ln, c, _ in errs)  # other:<name> is allowed


def test_missing_and_reordered_columns(tmp_path, capsys):
    p = tmp_path / "x.csv"
    p.write_text("post_id,date\nP-01,2027-01-01\n", encoding="utf-8")
    r = run(capsys, ["validate", str(p)])
    assert "missing columns" in r["problems"][0]["message"]
    hdr = HEADER.replace("post_id,date", "date,post_id")
    r = run(capsys, ["validate", write(tmp_path, [row()], header=hdr)])
    assert any("documented order" in m for _, _, m in problems(r))


def test_problem_list_csv(tmp_path, capsys):
    out = tmp_path / "check.csv"
    cal.main(["validate", write(tmp_path, [row(post_id="bad")]), "--out", str(out)])
    lines = list(csv.DictReader(out.open(encoding="utf-8")))
    assert lines[0]["level"] == "error" and lines[0]["line"] == "2"


def test_convert_refuses_on_errors(tmp_path):
    with pytest.raises(cal.omlib.OMError, match="validation errors"):
        cal.main(["convert", write(tmp_path, [row(date="bad")]), "--to", "buffer", "--out-dir", str(tmp_path / "o")])


def test_buffer(tmp_path, capsys):
    rows = [row(post_id=f"P-{i:02d}") for i in range(1, 13)]
    rows += [row(post_id="P-20", format="reel"), row(post_id="P-21", channel="youtube", format="short", title="t"),
             row(post_id="P-22", channel="pinterest", title="Pin", hashtags="#a"),
             row(post_id="P-23", status="skipped"), row(post_id="P-24", channel="linkedin", time="",
                                                          hashtags="#a #b #c")]
    out = tmp_path / "buf"
    r = run(capsys, ["convert", write(tmp_path, rows), "--to", "buffer", "--out-dir", str(out), "--plan", "free",
                     "--board", "Tips"])
    names = sorted(p.name for p in out.iterdir())
    assert names == ["buffer-instagram-1.csv", "buffer-instagram-2.csv", "buffer-linkedin.csv",
                     "buffer-pinterest.csv"]
    ig = list(csv.DictReader((out / "buffer-instagram-1.csv").open(encoding="utf-8")))
    assert len(ig) == 10 and list(ig[0].keys()) == ["Text", "Image URL", "Tags", "Posting Time"]
    assert ig[0]["Posting Time"] == "2027-01-14 19:30"
    assert ig[0]["Text"].endswith("#PuneDentist #Kothrud #DentalCare\n\n" + LINK)
    assert ig[0]["Tags"] == "myth-vs-fact"
    assert len(list(csv.DictReader((out / "buffer-instagram-2.csv").open(encoding="utf-8")))) == 2  # 12 - reel
    pin = list(csv.DictReader((out / "buffer-pinterest.csv").open(encoding="utf-8")))
    assert list(pin[0].keys())[4:] == ["Board Name", "Title", "Alt Text", "Link"]
    assert pin[0]["Board Name"] == "Tips" and pin[0]["Link"] == LINK and pin[0]["Alt Text"] == "A toothbrush kit"
    li = list(csv.DictReader((out / "buffer-linkedin.csv").open(encoding="utf-8")))
    assert li[0]["Posting Time"] == ""
    notes = " ".join(r["notes"])
    assert "youtube" in notes and "reel skipped" in notes and "split into 2 files" in notes


def test_publer(tmp_path, capsys):
    rows = [row(format="reel", cta_button="BOOK"), row(post_id="P-02", channel="gbp", format="gbp-offer",
                                                         title="Sankranti week", hashtags="",
                                                         start_date="2027-01-14", end_date="2027-01-20",
                                                         alt_text="a || b"),
            row(post_id="P-03", channel="whatsapp-status", hashtags="")]
    out = tmp_path / "pub"
    run(capsys, ["convert", write(tmp_path, rows), "--to", "publer", "--out-dir", str(out)])
    ig = list(csv.DictReader((out / "publer-instagram.csv").open(encoding="utf-8")))
    assert list(ig[0].keys()) == cal.PUBLER_COLUMNS and len(cal.PUBLER_COLUMNS) == 12
    assert ig[0]["Date"] == "2027/01/14 19:30" and ig[0]["Post subtype"] == "Reel" and ig[0]["CTA"] == ""
    assert ig[0]["Label(s)"] == "myth-vs-fact" and ig[0]["Link"] == LINK
    gbp = list(csv.DictReader((out / "publer-gbp.csv").open(encoding="utf-8")))
    assert gbp[0]["Post subtype"] == "Offer" and gbp[0]["Title"] == "Sankranti week"
    assert gbp[0]["Alt text(s)"] == "a||b"
    wa = list(csv.DictReader((out / "publer-whatsapp-status.csv").open(encoding="utf-8")))
    assert wa[0]["Reminder"] == "TRUE"


def test_hootsuite(tmp_path, capsys):
    rows = [row(time="19:32"), row(post_id="P-02", time="09:00", channel="facebook", hashtags="#Pune")]
    out = tmp_path / "hs"
    r = run(capsys, ["convert", write(tmp_path, rows), "--to", "hootsuite", "--out-dir", str(out),
                     "--date-order", "mdy"])
    lines = list(csv.reader((out / "hootsuite-instagram.csv").open(encoding="utf-8")))
    assert lines[0][0] == "01/14/2027 19:35"  # rounded up to 5 minutes, no header row
    assert "🦷" not in lines[0][1] and "#PuneDentist" in lines[0][1] and lines[0][2] == LINK
    fb = list(csv.reader((out / "hootsuite-facebook.csv").open(encoding="utf-8")))
    assert fb[0][0] == "01/14/2027 09:00"
    assert any("emoji removed" in n for n in r["notes"])
    assert cal._hootsuite_time("2027-01-14", "23:58", "dmy") == "15/01/2027 00:00"


def test_publer_cta_by_network():
    assert cal.publer_cta("gbp", "BOOK") == ("BOOK", "")
    assert cal.publer_cta("facebook", "SHOP") == ("SHOP_NOW", "")
    assert cal.publer_cta("facebook", "ORDER") == ("ORDER_NOW", "")
    assert cal.publer_cta("facebook", "BOOK")[0] == "" and "no BOOK" in cal.publer_cta("facebook", "BOOK")[1]
    assert cal.publer_cta("instagram", "BOOK")[0] == ""
    assert cal.publer_cta("linkedin", "") == ("", "")
