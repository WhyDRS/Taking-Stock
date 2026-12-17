# Taking Stock website

This directory is a complete static website. Serve it from a subdirectory or
as the document root on any static host; keep the contents of this folder
together. No build is required for the checked-in snapshot.

    python -m http.server 8000 --directory site
    # Visit http://localhost:8000/

Rebuild the index from the repository's two existing feeds with
`python site/build.py`. Use `python site/build.py --refresh-official` to
refresh the snapshot from the public subscription feed plus the repository's
72-episode archive. No feeds or audio are copied to the site: episode players
reference original enclosure URLs. The official feed had 55 Wix episodes
when this snapshot was prepared; the remaining archive entries point to the
project's IPFS gateway URLs. The featured episode is the newest entry with a
Wix enclosure, not the newest IPFS archive entry, because gateways may
throttle or be temporarily unavailable. If online refresh fails, the last
built page remains available. Episodes and direct audio links work without
JavaScript; JS adds the single player and search/year filters.

The podcast metadata and cover artwork come from [Taking Stock](https://github.com/WhyDRS/Taking-Stock)
and retain their [CC BY-SA 4.0 terms](https://creativecommons.org/licenses/by-sa/4.0/).
Descriptions are short, plain-text excerpts from the feed. The original
podcast artwork in this repository is used at its existing low resolution.
The geometric hero is CSS, not third-party artwork. No visitor-tracking code,
third-party embeds, or fonts are added; playback requests audio directly from
the publisher or archive gateway.

Run generator checks from the repository root: `python -m unittest discover -s site`.
