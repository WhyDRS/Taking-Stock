# Build the Taking Stock site

The static site uses a local RSS file as its source. It creates a branded episode list, an individual episode page with the feed description and audio playback, and a copy of the RSS feed with the site's self URL. It does not fetch audio, deploy anything, or change the checked-in feed.

Choose the feed approved for the site; the repository currently contains both Wix and IPFS copies. From the repository root with Python 3.9 or newer:

```sh
python3 scripts/build-podcast-site.py --feed "taking stock/rss.xml" \
  --base-url "https://example.org/podcast/" --output /tmp/taking-stock-preview
python3 -m http.server 8000 --directory /tmp/taking-stock-preview
```

Open `http://localhost:8000/` for a local preview. Use the actual production URL in place of the example before deploying. Test recording playback and verify the generated feed before switching listeners over. Preserve original enclosure GUIDs when changing media hosts.

For a new episode, add its title, publication date, description, permanent GUID, and HTTPS audio enclosure with the real MIME type and byte count to the approved source feed. Rebuild into a fresh directory, check the new listing, then deploy the rebuilt files through the site's approved host. No host or production DNS is configured by these files.

Episode page addresses are derived from the episode GUID and stay the same when episodes are reordered or added. Guest browsing requires explicit, reviewed guest metadata; the site does not infer guests from titles.
