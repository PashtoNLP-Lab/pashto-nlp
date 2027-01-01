"""Run python -m unittest discover -v from the project root."""
import unittest
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from review_corpus import Index, review

class Screening(unittest.TestCase):
    def test_containment(self):
        a = "دا د پښتو ژبې د زده کړې لپاره یوه ساده او لنډه جمله ده"
        ix = Index()
        ix.add(a,True)
        self.assertEqual(ix.add(a+" نن سهار زه د ښوونځي د کتابتون مخې ته ولاړ وم"),"containment")
        self.assertEqual(ix.add(a+" هم"),"near")
        self.assertEqual(ix.add("  "+a+" [23]"),"exact")

    def test_holdout_and_contacts(self):
        with TemporaryDirectory() as d:
            base=Path(d)
            folder=base/"sources"
            folder.mkdir()
            t="پښتو د دې سیمې یوه پخوانۍ ژبه ده او د دې ژبې د زده کړې لپاره په ښوونځي کې ډېر کتابونه او درسي مواد شته."
            for split in ["train","dev","test"]:
                (base/(split+".jsonl")).write_text(json.dumps({"text":t if split=="test" else split}))
            item=dict(title="fixture",license="https://creativecommons.org/licenses/by-sa/4.0/",
                      url="https://ps.wikipedia.org/w/index.php?oldid=1",rows=[t,t+" test@example.org"])
            f=folder/"a.json"
            f.write_text(json.dumps(item))
            result=review(base,folder)
            self.assertEqual(result["words"],0)
            self.assertEqual(result["sources"][0]["counts"],{"exact":1,"contact_review":1})
            for key in ["license","url"]:
                f.write_text(json.dumps({**item,key:"https://example.org"}))
                with self.assertRaises(ValueError):
                    review(base,folder)
