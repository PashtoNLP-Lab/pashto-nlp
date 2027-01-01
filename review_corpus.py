"""Screen private candidate exports against all existing splits, without admission.

python review_corpus.py pilot candidates review.json
Candidate JSON files contain title, permanent url, license and rows (paragraph strings).
Extract visible article paragraphs from .mw-parser-output p outside tables, asides
and navigation. Retain at least 100 characters. Keep source exports private.
پایلې د کتنې لپاره دي. متن په خپله د روزنې ټولګې ته نه زیاتېږي.
"""
import json
import re
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from pashto_nlp import normalize, tokens, MARKERS


def clean(t):
    return " ".join(re.sub(r"\[\d+\]", "", normalize(t)["preview"]).split())


def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()


class Index:
    def __init__(self):
        self.exact = set()
        self.index = defaultdict(list)
        self.lengths = []

    def add(self, text, baseline=False):
        text = clean(text)
        words = tokens(text)
        key = digest(text)
        if key in self.exact:
            return "exact"
        spans = set(zip(*(words[i:] for i in range(5))))
        overlap = Counter(j for g in spans for j in self.index.get(g, ()))
        if not baseline:
            if any(5 * n >= 4 * (len(spans) + self.lengths[j] - n)
                   for j, n in overlap.items()):
                return "near"
            if any(n >= 8 and 5*n >= 4*min(len(spans),self.lengths[j])
                   for j,n in overlap.items()):
                return "containment"
        for g in spans:
            self.index[g].append(len(self.lengths))
        self.lengths.append(len(spans))
        self.exact.add(key)
        return "indexed"


def review(base, folder):
    ix = Index()
    result = {"status":"review only", "baseline":{}, "sources":[], "words":0}
    for split in ("test", "dev", "train"):
        data = (base / (split + ".jsonl")).read_bytes()
        result["baseline"][split] = hashlib.sha256(data).hexdigest()
        for line in data.splitlines():
            ix.add(json.loads(line)["text"], True)
    for path in sorted(folder.glob("*.json")):
        raw = path.read_bytes()
        item = json.loads(raw)
        u = urlsplit(item["url"])
        rev = parse_qs(u.query).get("oldid", [])
        if (u.scheme != "https" or u.netloc != "ps.wikipedia.org" or
            u.path != "/w/index.php" or len(rev)!=1 or not re.fullmatch("[0-9]+",rev[0])
            or item["license"] not in ("https://creativecommons.org/licenses/by-sa/4.0/",
                                      "https://creativecommons.org/licenses/by-sa/4.0/deed.ps")):
            raise ValueError("Check source or terms for "+path.name)
        counts = Counter()
        keep = []
        words = 0
        for i, text in enumerate(item["rows"],1):
            t = clean(text)
            if re.search(r"@|https?://|(?:\d[ ()+.-]*){9}",t,re.I):
                status = "contact_review"
            elif len(t)<100 or not MARKERS.intersection(t):
                status = "language_or_length_review"
            else:
                status = ix.add(t)
                if status == "indexed":
                    words += len(t.split())
                    keep.append({"row":i,"sha256":digest(t)})
            counts[status] += 1
        result["sources"].append(dict(title=item["title"],url=item["url"],
            license=item["license"],sha256=hashlib.sha256(raw).hexdigest(),
            counts=counts,words=words,review=keep))
        result["words"] += words
    if not result["sources"]:
        raise ValueError("No candidate files")
    return result


if __name__ == "__main__":
    base,folder,out = map(Path,sys.argv[1:])
    report = review(base,folder)
    with out.open("x",encoding="utf8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(report["words"], "candidate words. No training data changed.")
