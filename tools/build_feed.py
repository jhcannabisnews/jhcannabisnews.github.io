#!/usr/bin/env python3
"""Build feed.xml (RSS 2.0) from the cards on blog.html.

Run from the repo root:  py -3 tools/build_feed.py
Only articles whose release time has passed (UTC now) are included.
Cards without data-show-after (older articles) are always included; their date
comes from the card's date label (for example "OCTOBER 16, 2026").
The description is each article's own <meta name="description">, falling back
to the card text. Standard library only.
"""
import html
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jhcannabisnews.com"
CARD_RE = re.compile(r'<a\s+class="card"([^>]*)>(.*?)</a>', re.S)
HREF_RE = re.compile(r'href="([^"]+)"')
SHOW_RE = re.compile(r'data-show-after="([^"]+)"')
LABEL_RE = re.compile(r'<p[^>]*>\s*([A-Z]+ \d{1,2}, \d{4})\s*</p>')
H3_RE = re.compile(r'<h3>(.*?)</h3>', re.S)
P_RE = re.compile(r'</h3>\s*<p>(.*?)</p>', re.S)
META_RE = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.I)


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def article_description(href):
    path = ROOT / href
    if path.is_file():
        m = META_RE.search(path.read_text(encoding="utf-8"))
        if m:
            return html.unescape(m.group(1)).strip()
    return None


def main():
    now = datetime.now(timezone.utc)
    blog = (ROOT / "blog.html").read_text(encoding="utf-8")
    items = []
    for attrs, body in CARD_RE.findall(blog):
        href_m = HREF_RE.search(attrs)
        if not href_m:
            continue
        href = href_m.group(1)
        title_m = H3_RE.search(body)
        if not title_m:
            continue
        title = strip_tags(title_m.group(1))
        show_m = SHOW_RE.search(attrs)
        if show_m:
            when = datetime.fromisoformat(show_m.group(1)).astimezone(timezone.utc)
        else:
            lab = LABEL_RE.search(body)
            if not lab:
                continue
            when = datetime.strptime(lab.group(1).title(), "%B %d, %Y").replace(
                hour=12, tzinfo=timezone.utc)
        if when > now:
            continue
        p_m = P_RE.search(body)
        desc = article_description(href) or (strip_tags(p_m.group(1)) if p_m else title)
        items.append((when, title, SITE + "/" + href, desc))
    items.sort(key=lambda t: t[0], reverse=True)

    ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
    rss = ET.Element("rss", {"version": "2.0"})
    ch = ET.SubElement(rss, "channel")
    ET.SubElement(ch, "title").text = "J&H Cannabis News Blog"
    ET.SubElement(ch, "link").text = SITE + "/blog.html"
    ET.SubElement(ch, "description").text = (
        "Plain-English news on Texas marijuana bills, the federal hemp ban, "
        "delta-8 and THCA, written from every J&H Cannabis News episode with sources.")
    ET.SubElement(ch, "language").text = "en-us"
    ET.SubElement(ch, "lastBuildDate").text = format_datetime(now)
    ET.SubElement(ch, "{http://www.w3.org/2005/Atom}link", {
        "href": SITE + "/feed.xml", "rel": "self", "type": "application/rss+xml"})
    for when, title, link, desc in items:
        it = ET.SubElement(ch, "item")
        ET.SubElement(it, "title").text = title
        ET.SubElement(it, "link").text = link
        ET.SubElement(it, "guid", {"isPermaLink": "true"}).text = link
        ET.SubElement(it, "pubDate").text = format_datetime(when)
        ET.SubElement(it, "description").text = desc
    ET.indent(rss, space="  ")
    out = ROOT / "feed.xml"
    ET.ElementTree(rss).write(out, encoding="utf-8", xml_declaration=True)
    out.write_text(out.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    print(f"wrote {out} with {len(items)} items")


if __name__ == "__main__":
    sys.exit(main())
