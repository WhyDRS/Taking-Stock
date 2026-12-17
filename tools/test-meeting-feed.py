import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET


class FeedTest(unittest.TestCase):
    def test_cli_private_records_sorting_and_non_overwrite(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source, output = root / "input.json", root / "feed.xml"
            public = dict(public=True, title="A & B", id="meeting-1", audio="https://example.invalid/a",
                          published_at="2025-04-08T15:00:00+00:00", bytes=1, type="audio/mpeg")
            source.write_text(json.dumps([public, {"public": False, "title": "secret"},
                {**public, "id": "meeting-2", "published_at": "2025-04-09T15:00:00+00:00"}]))
            command = [sys.executable, str(Path(__file__).with_name("meeting-feed.py")), str(source),
                       "--page", "https://example.invalid/meetings", "--output", str(output)]
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
            items = ET.parse(output).findall("channel/item")
            self.assertEqual([i.findtext("guid") for i in items],
                             ["whydrs-meeting:meeting-2", "whydrs-meeting:meeting-1"])
            self.assertEqual(items[0].findtext("title"), "A & B")
            self.assertEqual(items[0].find("enclosure").attrib["length"], "1")
            before = output.read_bytes()
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(before, output.read_bytes())
            output.unlink()
            source.write_text(json.dumps([{**public, "audio": "https://name:secret@example.invalid/a"}]))
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
