import tempfile
import unittest
from pathlib import Path
from datetime import date
from xml.etree import ElementTree as ET
from build import build, fixture
from public_data import eligible
import seasonal

class ProfileTests(unittest.TestCase):
    def test_public_only(self):
        repo={"visibility":"public","private":False,"fork":False,"owner":{"login":"Fugate-Labs"},"name":"test"}
        self.assertTrue(eligible(repo))
        for change in ({"visibility":"private"},{"private":True},{"fork":True},{"name":".github"},{"owner":{"login":"other"}}, {"visibility":None}):
            self.assertFalse(eligible(repo|change))

    def test_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            build(fixture(date(2026,12,26)),out)
            self.assertEqual(len(list((out/"assets").glob("*.svg"))),9)
            for path in (out/"assets").glob("*.svg"):
                ET.parse(path)
            self.assertIn("Public telemetry refreshed 2026-12-26 UTC",(out/"README.md").read_text())

    def test_seasons(self):
        self.assertEqual(seasonal.pick_theme(date(2026,12,26)),"winter")
        self.assertEqual(seasonal.pick_theme(date(2026,10,31)),"halloween")

    def test_escaped_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); d=fixture(date(2026,12,26))
            d["projects"][0]["description"]='<script>unsafe</script>'
            build(d,out)
            self.assertNotIn("<script>",(out/"README.md").read_text())
            self.assertIn("&lt;script&gt;",(out/"README.md").read_text())

if __name__=="__main__":
    unittest.main()
