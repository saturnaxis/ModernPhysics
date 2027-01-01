import unittest
import chapter_inventory as inv

class ChapterInventoryTests(unittest.TestCase):
    def test_inventory(self):
        paths = [c+"/page.ipynb" for c in inv.CHAPTERS]+["_static/shared.js"]
        refs = {c: [] for c in inv.CHAPTERS}
        refs["Chapter_4"] = ["Chapter_3"]
        result = inv.inventory(paths, inv.SUITES, refs)
        self.assertIn("Chapter_3/page.ipynb", result["Chapter_4"]["dependencies"])
        self.assertIn("_static/shared.js", result["Chapter_12"]["dependencies"])
        self.assertIn(inv.SUITES[0], result["Chapter_4"]["browser"])
        for p,s,r in ((paths[:-2],inv.SUITES,refs),(paths+[paths[0]],inv.SUITES,refs),(paths+["Chapter_13/a"],inv.SUITES,refs),(paths,inv.SUITES[:-1],refs),(paths,inv.SUITES,{})):
            with self.assertRaises(ValueError):
                inv.inventory(p,s,r)
        refs["Chapter_4"] = ["unknown"]
        with self.assertRaises(ValueError):
            inv.inventory(paths,inv.SUITES,refs)
