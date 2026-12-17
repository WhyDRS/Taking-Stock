from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

spec = spec_from_file_location("episode_storage", Path(__file__).with_name("episode-storage.py"))
storage = module_from_spec(spec)
spec.loader.exec_module(storage)


class EpisodeStorageTests(unittest.TestCase):
    def feed(self, *items):
        item_xml = [
            f'<item><guid isPermaLink="false">{guid}</guid><enclosure url="{url}" length="{size}" type="audio/mpeg"/></item>'
            for guid, url, size in items
        ]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "feed.xml"
            path.write_text(f"<rss><channel>{''.join(item_xml)}</channel></rss>")
            return storage.read_feed(path)

    def test_host_inventory_deduplicates_objects(self):
        data = self.feed(("one", "https://audio.example/a", 100), ("two", "https://audio.example/a", 100))
        self.assertEqual(storage.inventory(data), {"audio.example": (1, 100)})

    def test_migration_keeps_episode_identity(self):
        old = self.feed(("one", "https://audio.example/a", 100))
        moved = self.feed(("one", "https://new.example/a", 100))
        self.assertEqual(storage.verify_migration(old, moved), 1)
        with self.assertRaises(ValueError):
            storage.verify_migration(old, self.feed(("other", "https://new.example/a", 100)))
        with self.assertRaises(ValueError):
            storage.verify_migration(old, self.feed(("one", "https://new.example/a", 101)))

    def test_invalid_feed_is_rejected(self):
        with self.assertRaises(ValueError):
            self.feed(("one", "http://audio.example/a", 100))
        with self.assertRaises(ValueError):
            self.feed(("one", "https://audio.example/a", 0))
        with self.assertRaises(ValueError):
            self.feed(("one", "https://audio.example/a", 100), ("one", "https://audio.example/b", 100))
