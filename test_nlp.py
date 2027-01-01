import unittest,tempfile,json,hashlib
from pathlib import Path
from pashto_nlp import Pashto,prepare,check

class TestLab(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.p=Path(d.name)
        self.m=self.p/"manifest.json"
        self.out=self.p/"out"
        self.a=self.source("train",["دا زما د پښتو ژبې لومړی کتاب دی"])
    def source(self,split,rows):
        f=self.p/(split+".jsonl")
        f.write_text("".join(json.dumps({"text":s})+"\n" for s in rows))
        return dict(source=split,url="https://example.org",revision="v1",license="fixture",
            review="test",lineage="original",date="2027-01-01",group=split,file=f.name,
            sha256=hashlib.sha256(f.read_bytes()).hexdigest(),domain="test",approved=True,
            common_voice_free=True,split=split)
    def build(self,*items):
        self.m.write_text(json.dumps(items))
        return prepare(self.m,self.out)
    def test_exclusions(self):
        for k,v in [("approved",False),("common_voice_free",False),("source","Common Voice"),
                    ("lineage","cv-corpus"),("sha256","bad"),("license",""),("file","../bad")]:
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.build(dict(self.a,**{k:v}))
            self.assertFalse(self.out.exists())
    def test_priority(self):
        b=self.source("test",["دا زما د پښتو ژبې لومړی کتاب دی"])
        a=self.source("train",["دا زما د پښتو ژبې لومړی کتاب دی","پښتو","زما test@example.org"])
        r=self.build(a,b)
        self.assertEqual(r["excluded"],{"exact":1,"contact":1})
        self.assertEqual(r["splits"]["train"]["words"],1)
        with self.assertRaises(FileExistsError): self.build(a)
    def test_group(self):
        b=self.source("test",["کتاب"])
        with self.assertRaises(ValueError): self.build(self.a,dict(b,group="train"))
    def test_near(self):
        s="دا زما د پښتو ژبې لومړی کتاب دی او زه یې په کور کې لولم"
        r=self.build(self.source("train",[s,s+" نن"]))
        self.assertEqual(r["excluded"]["near"],1)
    def test_api(self):
        check()
        n=Pashto()
        self.assertEqual(n.detect_language("سلام"),"und")
        self.assertEqual(n.detect_language("پښتو"),"ps-candidate")
        self.assertEqual(n.lookup("کتابونه"),"کتاب")
        self.assertEqual(n.normalize("زه   یم"),"زه یم")
