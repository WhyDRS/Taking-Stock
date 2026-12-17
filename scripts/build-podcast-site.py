#!/usr/bin/env python3
"""Build a static, feed-driven Taking Stock site without network access."""

import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import shutil
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ATOM = "http://www.w3.org/2005/Atom"
ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ET.register_namespace("atom", ATOM)
ET.register_namespace("itunes", ITUNES)


class Description(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        if data.strip():
            self.parts.append(data.strip())

    def handle_starttag(self, tag, attrs):
        if tag in {"p", "br", "div", "li"}:
            self.parts.append(" ")


def https(url):
    info = urlsplit(url)
    return info.scheme == "https" and info.hostname and not info.username and not info.password


def page(title, body, path):
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{escape(title)}</title><link rel="stylesheet" href="{path}style.css">
<body><header><img alt="" width="80" height="80" src="{path}logo.png">
<p><a href="{path}">Taking Stock</a> · <a href="{path}feed.xml">RSS</a>
· <a href="https://www.whydrs.org/">WhyDRS</a></p></header><main>{body}</main></body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--feed", type=Path, required=True, help="local XML feed selected for publication")
    parser.add_argument("--base-url", required=True, help="final HTTPS site directory, ending in /")
    parser.add_argument("--output", type=Path, required=True, help="new or empty build directory")
    args = parser.parse_args()
    origin = urlsplit(args.base_url)
    if (not https(args.base_url) or not args.base_url.endswith("/")
            or origin.query or origin.fragment):
        parser.error("base URL must be an HTTPS directory ending in / with no query or fragment")
    if args.output.exists() and (not args.output.is_dir() or any(args.output.iterdir())):
        parser.error("output directory must be new or empty")
    feed = ET.parse(args.feed)
    channel = feed.find("channel")
    if channel is None:
        parser.error("RSS channel is missing")
    episodes = []
    seen = set()
    for index, item in enumerate(channel.findall("item"), start=1):
        title = item.findtext("title", "").strip()
        published = item.findtext("pubDate", "").strip()
        description = Description()
        description.feed(item.findtext("description", ""))
        enclosure = item.find("enclosure")
        url = enclosure.get("url", "") if enclosure is not None else ""
        guid = item.findtext("guid", "").strip()
        if not title or not https(url) or not guid or guid in seen:
            parser.error(f"episode {index} needs a title, unique GUID, and usable HTTPS recording link")
        seen.add(guid)
        episodes.append((guid, title, published, " ".join(" ".join(description.parts).split()), url))
    if not episodes:
        parser.error("no episodes in feed")
    for node in channel.findall(f"{{{ATOM}}}link"):
        if node.get("rel") == "self":
            channel.remove(node)
    ET.SubElement(channel, f"{{{ATOM}}}link", href=args.base_url + "feed.xml",
                  rel="self", type="application/rss+xml")

    args.output.mkdir(parents=True, exist_ok=True)
    assets = Path(__file__).resolve().parents[1] / "img"
    shutil.copyfile(assets / "Taking Stock Logo 144.png", args.output / "logo.png")
    (args.output / "style.css").write_text(
        "html{font:1.1rem/1.55 system-ui;background:#171528;color:#f5f2ff}"
        "body{max-width:52rem;margin:auto;padding:1rem}a{color:#d5c7ff}"
        "header{display:flex;align-items:center;gap:1rem}li{margin:.8rem 0}"
        "audio{width:100%;max-width:32rem}\n",
        encoding="utf-8",
    )
    feed.write(args.output / "feed.xml", encoding="utf-8", xml_declaration=True)
    listing = []
    for guid, title, published, description, url in episodes:
        filename = f"episode-{sha256(guid.encode()).hexdigest()[:24]}.html"
        listing.append(f'<li><a href="{filename}">{escape(title)}</a> <small>{escape(published)}</small></li>')
        body = f'<h1>{escape(title)}</h1><p>{escape(published)}</p>'
        body += f'<p>{escape(description)}</p><audio controls preload="none" src="{escape(url)}"></audio>'
        body += f'<p><a href="{escape(url)}">Open recording</a></p>'
        (args.output / filename).write_text(page(title, body, "./"), encoding="utf-8")
    body = ("<h1>Taking Stock</h1><p>A WhyDRS podcast about self-custody and financial markets.</p>"
            "<h2>Episodes</h2><ol>" + "".join(listing) + "</ol>")
    (args.output / "index.html").write_text(page("Taking Stock", body, "./"), encoding="utf-8")


if __name__ == "__main__":
    main()
