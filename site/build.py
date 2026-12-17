"""Rebuild a static episode index from the official Taking Stock RSS sources."""
import argparse
import html
from html.parser import HTMLParser
from email.utils import parsedate_to_datetime
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import urlopen
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FEED = "https://taking-stock.github.io/RSSfeed/Taking-Stock-RSS-Feed.xml"
LIMIT = 1_000_000
EPISODE = re.compile(r"^Taking Stock\s*(?:Episode|Ep\.?)?\s*(\d+)\s*[-–:]?\s*(.+)$", re.I)


class Description(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip += 1
        if tag in {"p", "br", "li", "div"} and not self.skip:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def excerpt(value):
    parser = Description()
    parser.feed(value or "")
    parts = []
    for line in "".join(parser.parts).splitlines():
        line = " ".join(line.split())
        if re.match(r"(?:Twitter/X Link|Join the Community|Links and Resources|https?://)", line, re.I):
            break
        if line and line != "-":
            parts.append(line)
    text = " ".join(parts)
    return text if len(text) <= 310 else text[:307].rsplit(" ", 1)[0] + "…"


def playable(url):
    parsed = urlsplit(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or parsed.netloc != host:
        return False
    return ((host == "static.wixstatic.com" and parsed.path.startswith("/mp3/") and parsed.path.endswith(".mp3"))
            or bool(re.fullmatch(r"bafy[a-z2-7]+\.ipfs\.dweb\.link", host)))


def parse(xml):
    if len(xml) > LIMIT or re.search(br"<!\s*(?:DOCTYPE|ENTITY)", xml, re.I):
        raise ValueError("Unexpected RSS size or markup")
    episodes = {}
    for item in ET.fromstring(xml).findall("./channel/item"):
        title = EPISODE.match(item.findtext("title", "").strip())
        enclosure = item.find("enclosure")
        if not title or enclosure is None:
            continue
        url = enclosure.get("url", "")
        if enclosure.get("type") != "audio/mpeg" or not playable(url):
            continue
        number = int(title[1])
        if number in episodes:
            raise ValueError(f"Duplicate episode {number} in a source")
        when = parsedate_to_datetime(item.findtext("pubDate", "")).date()
        episodes[number] = (title[2].strip(), when, excerpt(item.findtext("description")), url)
    return episodes


def render(records):
    if not records:
        raise ValueError("No valid records; leaving the last built website unchanged")
    h = lambda value: html.escape(str(value), quote=True)
    rows = []
    for n, (title, day, summary, url) in sorted(records.items(), reverse=True):
        rows.append(f'<article class="episode" data-year="{day.year}"><p class="eyebrow">EP {n:02} <span aria-hidden="true">/</span> <time datetime="{day}">{day:%b} {day.day}, {day.year}</time></p><h3>{h(title)}</h3><p>{h(summary or "Description not included in the source feed.")}</p><a class="listen" href="{h(url)}" data-title="{h(title)}" data-episode="{n}">Listen <span aria-hidden="true">↗</span><span class="sr-only"> to episode {n}</span></a></article>')
    featured = max((n for n, v in records.items() if urlsplit(v[3]).hostname == "static.wixstatic.com"), default=max(records))
    title, day, summary, url = records[featured]
    return {
        "@@ARCHIVE@@": "\n".join(rows),
        "@@YEARS@@": "".join(f'<option value="{y}">{y}</option>' for y in sorted({row[1].year for row in records.values()}, reverse=True)),
        "@@COUNT@@": str(len(records)),
        "@@TITLE@@": h(title),
        "@@EP@@": str(featured),
        "@@MERGED_DATE@@": f"{day:%b} {day.day}, {day.year}",
        "@@DESC@@": h(summary),
        "@@AUDIO@@": h(url),
    }


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("--refresh-official", action="store_true", help="Use the public feed instead of the repository's older local copy")
    options = arg.parse_args()
    archive = parse((ROOT / "taking stock/rss.xml").read_bytes())
    if options.refresh_official:
        with urlopen(FEED, timeout=15) as response:
            if response.geturl() != FEED:
                raise ValueError("Unexpected RSS redirect")
            official = parse(response.read(LIMIT + 1))
        if not official:
            raise ValueError("Official RSS has no playable episodes")
    else:
        official = parse((ROOT / "Taking-Stock-RSS-Feed.xml").read_bytes())
    page = (HERE / "template.html").read_text()
    for token, value in render(archive | official).items():
        page = page.replace(token, value)
    (HERE / "index.html").write_text(page)


if __name__ == "__main__":
    main()
