#!/usr/bin/env python3
"""Inspect a local podcast RSS file and extract IPFS enclosure locations."""

import argparse
import collections
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree

CID = re.compile(r"(?:Qm[1-9A-HJ-NP-Za-km-z]{44}|b[a-z2-7]{30,})\Z")


def gateway_object(url):
    path = url.path.lstrip("/")
    hostname = url.hostname or ""
    if ".ipfs." in hostname:
        cid = hostname.split(".ipfs.", 1)[0]
        suffix = path
    elif path.startswith("ipfs/"):
        cid, _, suffix = path[5:].partition("/")
    else:
        return None
    if not CID.fullmatch(cid):
        raise ValueError("unexpected IPFS CID spelling")
    return f"/ipfs/{cid}" + (f"/{suffix}" if suffix else "")


def inspect(path):
    root = ElementTree.parse(path).getroot()
    channel = root.find("channel")
    if root.tag != "rss" or channel is None:
        raise ValueError("expected an RSS channel")
    items = channel.findall("item")
    if not items:
        raise ValueError("no RSS items found")

    seen = set()
    hosts = collections.Counter()
    ipfs = []
    problems = []
    for index, item in enumerate(items, start=1):
        title = item.findtext("title", "").strip() or f"Item {index}"
        guid = item.findtext("guid", "").strip()
        if not guid or guid in seen:
            problems.append(f"{title}: missing or duplicate GUID")
        seen.add(guid)
        enclosures = item.findall("enclosure")
        if len(enclosures) != 1:
            problems.append(f"{title}: expected exactly one enclosure")
            continue
        enclosure = enclosures[0]
        mime = enclosure.get("type", "")
        length = enclosure.get("length", "")
        if not mime.startswith("audio/") or not re.fullmatch(r"[1-9][0-9]*", length):
            problems.append(f"{title}: expected audio MIME type and positive byte length")
        value = enclosure.get("url", "")
        try:
            url = urlsplit(value)
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError("expected a public HTTPS enclosure URL")
            hosts[url.hostname.split(".ipfs.", 1)[-1]] += 1
            obj = gateway_object(url)
            if obj:
                ipfs.append({"title": title, "path": obj, "enclosure": value})
        except ValueError as error:
            problems.append(f"{title}: {error}")
    return {"feed": str(path), "episodes": len(items), "hosts": dict(sorted(hosts.items())),
            "ipfs": ipfs, "problems": problems}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feed", type=Path, help="local RSS XML, not a URL")
    args = parser.parse_args()
    try:
        report = inspect(args.feed)
    except (OSError, ValueError, ElementTree.ParseError) as error:
        parser.exit(2, f"Unable to inspect feed: {error}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(report["problems"]))


if __name__ == "__main__":
    raise SystemExit(main())
