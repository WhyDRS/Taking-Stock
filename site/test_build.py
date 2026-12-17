import unittest
from build import parse, render, excerpt, playable

AUDIO = "https://static.wixstatic.com/mp3/sample.mp3"
ITEM = f"""<item><title>Taking Stock Ep 1 - A &amp; B</title>
 <pubDate>Wed, 13 Nov 2024 21:00:00 GMT</pubDate>
 <enclosure url="{AUDIO}" type="audio/mpeg"/>
 <description><![CDATA[<p>Good &amp; clear.</p><script>bad()</script><p>Links and Resources:</p><p>Noise.</p>]]></description></item>"""


def feed(items):
    return f"<rss><channel>{items}</channel></rss>".encode()


class EpisodeTests(unittest.TestCase):
    def test_escape_and_clip(self):
        out = render(parse(feed(ITEM)))
        self.assertIn("A &amp; B", out["@@ARCHIVE@@"])
        self.assertIn("Good &amp; clear.", out["@@ARCHIVE@@"])
        self.assertNotIn("bad()", out["@@ARCHIVE@@"])
        self.assertNotIn("Noise.", out["@@ARCHIVE@@"])
        self.assertEqual(out["@@COUNT@@"], "1")

    def test_unsafe_and_empty(self):
        self.assertFalse(playable("https://static.wixstatic.com@evil.invalid/mp3/sample.mp3"))
        self.assertFalse(playable("javascript:alert(1)"))
        self.assertFalse(playable("https://static.wixstatic.com:not-a-port/mp3/sample.mp3"))
        self.assertRaises(ValueError, parse, b"<!DOCTYPE rss><rss/>")
        self.assertRaises(ValueError, render, {})

    def test_duplicate_rejected(self):
        self.assertRaises(ValueError, parse, feed(ITEM + ITEM))

    def test_untitled_markup_not_rendered(self):
        self.assertEqual(excerpt("<p>Plain.</p><style>hello</style>"), "Plain.")


if __name__ == "__main__":
    unittest.main()
