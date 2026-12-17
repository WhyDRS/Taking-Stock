# Troubleshoot IPFS podcast enclosures

Start with the XML currently being served to podcast clients. This repository contains two feed files; its root feed and `taking stock/rss.xml` have different self links and should not be assumed to be interchangeable. Download the exact published XML yourself or test the specific local copy you plan to publish.

```sh
python3 scripts/check-rss-enclosures.py "taking stock/rss.xml"
```

The report does not fetch files. It lists enclosure hosts, flags malformed enclosure metadata or duplicate GUIDs, and extracts the original `/ipfs/CID[/path]` from both gateway URL styles. A successful report validates only the XML, not playback.

For an episode showing a 504, give the extracted path to the Kubo node that is supposed to serve it. Run `ipfs pin ls --type=recursive` there to check that the CID or its containing directory is pinned. Then try playing the exact enclosure URL from a separate network. If the node has the bytes but an off-network request fails, check node connectivity, provider announcements, replication, and gateway support. A local pin is not a guarantee that a public gateway can discover the provider.

Before changing the feed, verify off-network playback, byte ranges and duration for an early and a recent episode. If an approved HTTPS mirror replaces an enclosure, use that mirror's actual byte length and MIME type, and keep the existing GUID unchanged so podcast readers don't create a duplicate episode. Do not upload or pin recordings that have not been cleared for publication.
