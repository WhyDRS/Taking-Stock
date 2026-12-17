#!/usr/bin/env python3
"""Build a separate RSS feed from explicitly approved public recordings."""
import argparse
from datetime import datetime
from email.utils import format_datetime
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


def https_url(value):
    if not isinstance(value, str) or any(c.isspace() for c in value):
        raise ValueError("URLs must be public HTTPS URLs")
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
        raise ValueError("URLs must be HTTPS without credentials or fragments")
    return value


def feed(page, records):
    if not isinstance(records, list):
        raise ValueError("The manifest must be a JSON list")
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "WhyDRS Public Meetings"
    ET.SubElement(channel, "link").text = https_url(page)
    ET.SubElement(channel, "description").text = "Approved public WhyDRS meeting recordings."
    seen = set()
    approved = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Each record must be an object")
        if record.get("public") is not True:
            continue
        ident, title = record["id"], record["title"]
        if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", ident) or ident in seen:
            raise ValueError("Public records need unique, stable lowercase IDs")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Public records need a title")
        seen.add(ident)
        date = datetime.fromisoformat(record["published_at"])
        if date.utcoffset() is None:
            raise ValueError("Publication dates require a timezone")
        length = record["bytes"]
        if type(length) is not int or length <= 0 or record["type"] not in ("audio/mpeg", "audio/mp4", "audio/ogg"):
            raise ValueError("Public audio needs a positive byte length and a supported media type")
        approved.append((date, ident, title, https_url(record["audio"]), length, record["type"]))
    for date, ident, title, audio, length, media_type in sorted(approved, reverse=True):
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = title
        ET.SubElement(item, "guid", isPermaLink="false").text = "whydrs-meeting:" + ident
        ET.SubElement(item, "pubDate").text = format_datetime(date)
        ET.SubElement(item, "enclosure", url=audio, length=str(length), type=media_type)
    return ET.tostring(rss, encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--page", required=True, help="Public meetings page URL")
    parser.add_argument("--output", required=True, type=Path, help="New file only; existing output is never replaced")
    args = parser.parse_args()
    try:
        data = feed(args.page, json.loads(args.manifest.read_text(encoding="utf-8")))
        with args.output.open("xb") as output:
            output.write(data)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
