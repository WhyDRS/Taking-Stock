"""Inspect enclosure storage or verify a proposed RSS host migration offline."""
import argparse
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


def read_feed(path):
    channel = ET.parse(path).getroot().find("channel")
    if channel is None:
        raise ValueError("Expected an RSS channel")
    episodes = {}
    for position, item in enumerate(channel.findall("item"), 1):
        guid_tag = item.find("guid")
        guid = "" if guid_tag is None else (guid_tag.text or "").strip()
        files = item.findall("enclosure")
        if not guid or guid in episodes or len(files) != 1:
            raise ValueError(f"Item {position}: missing/duplicate GUID or not exactly one enclosure")
        enclosure = files[0]
        url = enclosure.get("url", "")
        parts = urlsplit(url)
        length = enclosure.get("length", "")
        media_type = enclosure.get("type", "")
        if (parts.scheme != "https" or not parts.hostname or parts.username is not None
                or parts.password is not None or parts.fragment
                or not length.isascii() or not length.isdecimal() or int(length) <= 0
                or not media_type.startswith("audio/")):
            raise ValueError(f"Item {position}: invalid HTTPS audio enclosure, MIME type or byte length")
        episodes[guid] = (url, int(length), media_type, guid_tag.get("isPermaLink", "true"))
    return episodes


def inventory(episodes):
    hosts = defaultdict(dict)
    for url, size, _type, _permalink in episodes.values():
        objects = hosts[urlsplit(url).hostname]
        if url in objects and objects[url] != size:
            raise ValueError("The same enclosure URL declares inconsistent byte lengths")
        objects[url] = size
    return {host: (len(objects), sum(objects.values())) for host, objects in sorted(hosts.items())}


def verify_migration(old, candidate):
    if set(old) != set(candidate):
        raise ValueError("GUIDs differ: keep all published episodes and their original GUIDs")
    changed = 0
    for guid, before in old.items():
        after = candidate[guid]
        if before[1:] != after[1:]:
            raise ValueError("An enclosure's bytes, MIME type or GUID permalink setting changed")
        changed += before[0] != after[0]
    return changed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rss", type=Path)
    parser.add_argument("--candidate", type=Path, help="Verify a replacement RSS file without writing either file")
    args = parser.parse_args()
    try:
        episodes = read_feed(args.rss)
        print(f"{len(episodes)} episodes; distinct enclosure URLs by host:")
        for host, (count, size) in inventory(episodes).items():
            print(f"{host}: {count} files, {size:,} declared bytes ({size / 2**30:.2f} GiB)")
        if args.candidate:
            changed = verify_migration(episodes, read_feed(args.candidate))
            print(f"Verified all episode identities and media metadata; {changed} enclosure URL(s) changed")
    except (OSError, ET.ParseError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
