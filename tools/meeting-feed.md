# Public meeting recording RSS

This local tool groups approved public meeting recordings in a separate RSS feed. It does not start Craig, join Discord, pin content, upload recordings, or change the Taking Stock podcast feed.

After confirming the participants’ recording and publication permissions, prepare an offline JSON array. For each approved recording supply `public: true`, a stable lowercase `id`, `title`, an ISO 8601 `published_at` including its offset, the public HTTPS `audio` enclosure URL, its exact byte length as `bytes`, and its MIME `type` (`audio/mpeg`, `audio/mp4`, or `audio/ogg`). Keep private and pending recordings out of the manifest; entries without explicit public approval are ignored. Do not pass expiring signed URLs or commit the local manifest with private notes.

Run `python3 tools/meeting-feed.py my-public-manifest.json --page PUBLIC_MEETINGS_PAGE_URL --output meetings.xml`. The output must be a new file. Preview it in an RSS reader and independently confirm each audio link is publicly accessible before publishing the feed in a separate, approved step. Keep a recording’s ID unchanged when moving audio to a different host.
