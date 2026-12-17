# Episode storage and migration

The checked-in Taking Stock RSS feed currently references 52 Wix audio files totaling 2,420,367,411 declared bytes (2.25 GiB). This measures enclosure metadata, not how much storage remains on the Wix plan or how much the whole site uses. Get the actual cap and usage from the site account before deciding when to switch.

## Measure and test a move

Run the inventory from the repository root:

```sh
python3 tools/episode-storage.py Taking-Stock-RSS-Feed.xml
```

1. Keep a copy of the published feed and audio before making changes. Start with one approved public episode on a candidate host. Verify an unauthenticated, stable HTTPS URL serves the expected audio MIME type and supports byte-range requests. Test playback and seeking in a podcast reader.
2. For a copy-only migration, verify the destination bytes against the original (SHA-256 and size). Then change only the enclosure URLs in a candidate feed. Keep each published GUID and its `isPermaLink` setting unchanged, even if the GUID contains the old media URL. Changing it can make subscribers see a duplicate episode.
3. Verify the candidate offline before publishing:

   ```sh
   python3 tools/episode-storage.py Taking-Stock-RSS-Feed.xml --candidate /path/to/candidate.xml
   ```

4. Keep the public feed URL unchanged and keep the old audio available until clients have updated and the replacement has been tested across the catalog. Roll back by restoring the old enclosure URLs if the new host fails. Do not remove the old files while older cached feeds still depend on them.

The script checks the feed metadata only. It does not download audio, access Wix, or check delivery from a candidate host.
