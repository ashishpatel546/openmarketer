"""Offline tests for skills/utm-attribution/scripts/utm.py."""
from __future__ import annotations

import csv
import json

import pytest

from conftest import load_script

utm = load_script("utm-attribution", "utm")


@pytest.mark.parametrize("source,medium,campaign,channel", [
    ("google", "cpc", "x", "Paid Search"),
    ("bing", "ppc", "x", "Paid Search"),
    ("facebook", "paid-social", "x", "Paid Social"),
    ("instagram", "cpc", "x", "Paid Social"),
    ("youtube", "cpc", "x", "Paid Video"),
    ("youtube", "video", "x", "Organic Video"),
    ("dv360", "display", "x", "Display"),
    ("partner-acme", "cpm", "x", "Display"),
    ("newsletter", "paid-email", "x", "Paid Other"),
    ("amazon", "cpc", "x", "Paid Shopping"),
    ("partner", "cpc", "summer-shopping", "Paid Shopping"),
    ("facebook", "social", "x", "Organic Social"),
    ("whatsapp", "social", "x", "Organic Social"),
    ("creator-asha", "social", "x", "Organic Social"),
    ("google", "organic", "", "Organic Search"),
    ("newsletter", "email", "x", "Email"),
    ("e-mail", "", "", "Email"),
    ("partner-acme", "referral", "x", "Referral"),
    ("affiliate-x", "affiliate", "x", "Affiliates"),
    ("podcast-x", "audio", "x", "Audio"),
    ("sms", "", "", "SMS"),
    ("acme", "sms", "x", "SMS"),
    ("firebase", "", "", "Mobile Push Notifications"),
    ("app", "web-push", "x", "Mobile Push Notifications"),
    ("chatgpt.com", "", "", "AI Assistant"),
    ("acme", "ai-assistant", "", "AI Assistant"),
    ("(direct)", "(none)", "", "Direct"),
    ("any", "any", "q1-cross-network", "Cross-network"),
    ("qr-shop", "qr", "x", "Unassigned"),
    ("creator-asha", "influencer", "x", "Unassigned"),
])
def test_ga4_channel(source, medium, campaign, channel):
    assert utm.ga4_channel(source, medium, campaign) == channel


def test_normalize_value_keeps_macros():
    assert utm.normalize_value("Diwali Sale_2026") == "diwali-sale-2026"
    assert utm.normalize_value("  Spring  & Summer ") == "spring-summer"
    assert utm.normalize_value("{{campaign.name}}") == "{{campaign.name}}"
    assert utm.normalize_value("Brand {keyword}") == "brand-{keyword}"
    assert utm.normalize_value("__CAMPAIGN_NAME__") == "__CAMPAIGN_NAME__"
    assert utm.normalize_value("दिवाली ऑफर") == "दिवाली-ऑफर"


def test_build_single_keeps_query_and_fragment(capsys):
    assert utm.main(["build", "--url", "https://ex.com/p?ref=a&utm_source=old#top", "--source", "Facebook",
                     "--medium", "Paid Social", "--campaign", "Diwali Sale 2026", "--content", "{{ad.name}}"]) == 0
    row = json.loads(capsys.readouterr().out)
    assert row["url"] == ("https://ex.com/p?ref=a&utm_source=facebook&utm_medium=paid-social"
                          "&utm_campaign=diwali-sale-2026&utm_content={{ad.name}}#top")
    assert row["ga4_channel"] == "Paid Social"
    assert "replaced existing utm_source=old" in row["warnings"]


def test_build_missing_fields_errors():
    with pytest.raises(utm.omlib.OMError, match="utm_campaign"):
        utm.main(["build", "--url", "https://ex.com/", "--source", "x", "--medium", "email"])
    with pytest.raises(utm.omlib.OMError, match="http"):
        utm.main(["build", "--url", "ex.com", "--source", "x", "--medium", "email", "--campaign", "c"])


def test_build_csv_links_columns(tmp_path, capsys):
    src = tmp_path / "plan.csv"
    src.write_text("channel,base_url,source,medium,campaign,content,term,owner\n"
                   "Instagram bio,https://ex.com/launch,instagram,social,Launch 2027,bio-link,,asha\n"
                   "Newsletter,https://ex.com/launch?x=1,newsletter,Email,launch-2027,hero-cta,,\n"
                   "Flyer,https://ex.com/launch,qr-counter,qr,launch-2027,,,\n"
                   "Bad,,google,cpc,launch-2027,,,\n"
                   "PII,https://ex.com/,email,email,launch-2027,asha@example.com,,\n", encoding="utf-8")
    out = tmp_path / "links.csv"
    assert utm.main(["build", "--csv", str(src), "--out", str(out)]) == 0
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert list(rows[0].keys())[:10] == utm.LINK_COLUMNS
    assert rows[0]["owner"] == "asha"
    assert rows[0]["url"] == ("https://ex.com/launch?utm_source=instagram&utm_medium=social"
                              "&utm_campaign=launch-2027&utm_content=bio-link")
    assert rows[0]["ga4_channel"] == "Organic Social"
    assert rows[1]["url"].startswith("https://ex.com/launch?x=1&utm_source=newsletter&utm_medium=email")
    assert rows[1]["ga4_channel"] == "Email"
    assert "not in the allowed list" in rows[2]["warnings"] and rows[2]["ga4_channel"] == "Unassigned"
    assert rows[3]["url"] == "" and "base_url" in rows[3]["warnings"]
    assert "personal data" in rows[4]["warnings"]
    # allowed list from the client's taxonomy
    utm.main(["build", "--csv", str(src), "--out", str(out), "--allowed-mediums", "social,email,qr,cpc"])
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert "allowed" not in rows[2]["warnings"]


def test_check_flags(tmp_path, capsys):
    urls = tmp_path / "urls.txt"
    urls.write_text("https://ex.com/?utm_source=FB&utm_medium=Paid%20Social\n"
                    "https://shop.ex.com/a?utm_source=facebook&utm_medium=paid-social&utm_campaign=x\n"
                    "https://other.com/?utm_source=fb&utm_medium=cpc&utm_campaign=x&utm_source=facebook\n"
                    "https://other.com/#utm_source=a\n"
                    "https://other.com/?utm_source=google&utm_medium=organic&utm_campaign=seo_launch-2\n"
                    "https://other.com/plain\n", encoding="utf-8")
    assert utm.main(["check", "--file", str(urls), "--site", "www.ex.com"]) == 0
    s = json.loads(capsys.readouterr().out)
    r = s["results"]
    assert s["urls"] == 6 and s["tagged"] == 4
    assert "missing utm_campaign" in r[0]["issues"] and "uppercase" in r[0]["issues"]
    assert "spaces" in r[0]["issues"] and "internal link" in r[0]["issues"]
    assert "internal link" not in r[1]["issues"]  # a subdomain is another host
    assert "more than once with different values" in r[2]["issues"]
    assert "after #" in r[3]["issues"]
    assert "organic search" in r[4]["issues"] and "mixes underscores" in r[4]["issues"]
    assert r[5]["issues"] == "" and not r[5]["tagged"]
    assert any("facebook" in n and "FB" in n for n in s["inconsistent_values"])
    assert s["by_channel"]["Paid Social"] >= 1


def test_check_csv_input_and_csv_output(tmp_path, capsys):
    src = tmp_path / "links.csv"
    src.write_text("channel,url\nig,https://ex.com/?utm_source=instagram&utm_medium=social&utm_campaign=a\n",
                   encoding="utf-8")
    out = tmp_path / "check.csv"
    utm.main(["check", "--file", str(src), "--out", str(out)])
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert rows[0]["ga4_channel"] == "Organic Social" and rows[0]["issues"] == ""


def test_check_needs_input():
    with pytest.raises(utm.omlib.OMError):
        utm.main(["check"])
