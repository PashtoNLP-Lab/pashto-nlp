"""Offline Pashto text toolkit. Python 3.10+, no external packages.
Run python pashto_nlp.py check or python pashto_nlp.py inspect "ستړی مه شې!"
پروګرام اصلي متن نه بدلوي. د ژبې اټکل قطعي نه دی.
"""
import argparse
from collections import Counter
import hashlib
import json
import re
import unicodedata as ud
from pathlib import Path

ALPHABET = "ابتټثجځچڅحخدډذرړزږژسشښصضطظعغفقکګلمنڼوهءيیېۍئ"
MARKERS = set("ټځڅډړږښڼېۍ")
PIN = "32034e183de59cee2e897f93a816e49931cb3bc3d60380a28ef9aaf2659bd993"


def normalize(text):
    # Explicit preview only. Keep this record private for reversal.
    nfc = ud.normalize("NFC", text)
    clean = re.sub(r"[ \t]+", " ", nfc.replace("\r\n", "\n"))
    return {"raw": text, "preview": clean, "changed": text != clean}


def restore(record):
    if normalize(record["raw"]) != record:
        raise ValueError("Record mismatch")
    return record["raw"]


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[؟!?۔…])\s*|(?<=\.)\s+|\n+", text)
            if s.strip()]


def tokens(text):
    return re.findall(r"[^\W_]+(?:[\u064b-\u065f\u200c\u200d]+[^\W_]*)*", text)


# Offsets are Python Unicode code-point indices, end exclusive. Original text
# is returned without normalization so a caller can map spans to source.
_TOKEN_RE = re.compile(r"[^\W_]+(?:[\u064b-\u065f\u200c\u200d]+[^\W_]*)*")
_SENTENCE_BREAK = re.compile(r"(?<=[؟!?۔…])\s*|(?<=\.)\s+|\n+")
YEH_FORMS = frozenset("يیېۍئ")


def _span(text, start, end):
    return {"text": text[start:end], "start": start, "end": end}


def token_spans(text):
    """Spans using the existing tokenizer's exact token boundaries."""
    return [_span(text, m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]


def sentence_spans(text):
    """Sentence heuristic with original offsets; punctuation is preserved."""
    spans = []
    last = 0
    for sep in list(_SENTENCE_BREAK.finditer(text)) + [None]:
        end = sep.start() if sep is not None else len(text)
        raw = text[last:end]
        if raw.strip():
            start = last + len(raw) - len(raw.lstrip())
            stop = last + len(raw.rstrip())
            spans.append(_span(text, start, stop))
        if sep is not None:
            last = sep.end()
    return spans


def script_annotations(text):
    """Report script and special-character cues without inferring language."""
    result = []
    for i, ch in enumerate(text):
        name = ud.name(ch, "UNNAMED")
        category = ud.category(ch)
        if ch in YEH_FORMS:
            kind = "yeh"
        elif ch in "\u200c\u200d":
            kind = "joiner"
        elif category == "Cf":
            kind = "format"
        elif ch in "كگـ":
            kind = "orthographic-review"
        elif category.startswith("M"):
            kind = "combining-mark"
        elif ch.isdecimal():
            kind = "decimal-digit"
        elif category.startswith("P"):
            kind = "punctuation"
        elif "ARABIC" in name and ch.isalpha():
            kind = "Arabic-script"
        elif "LATIN" in name and ch.isalpha():
            kind = "Latin-script"
        else:
            continue
        result.append({**_span(text, i, i + 1), "kind": kind,
                       "codepoint": f"U+{ord(ch):04X}", "name": name})
    return result


def analyze(text):
    """Additive API, leaving legacy inspect/tokenize results unchanged."""
    return {"token_spans": token_spans(text),
            "sentence_spans": sentence_spans(text),
            "annotations": script_annotations(text),
            "normalization": normalize(text)}


def inspect(text):
    latin = bool(re.search("[A-Za-z]", text))
    arabic = any("ARABIC" in ud.name(c, "") and c.isalpha() for c in text)
    return dict(sentences=sentences(text), tokens=tokens(text),
                script="mixed" if latin and arabic else "Arabic" if arabic else
                "Latin" if latin else "other",
                pashto_markers=sorted(set(text) & MARKERS),
                review=[(i, f"U+{ord(c):04X}") for i,c in enumerate(text)
                        if c in "كگـ" or ud.category(c)=="Cf"])


def corpus(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Unapproved snapshot. Only the pinned Wikipedia file is accepted.")
    rows = [json.loads(s) for s in raw.decode("utf8").splitlines()]
    spans = []
    seen = set()
    for row in rows:
        t = normalize(row["text"])["preview"].strip()
        if not t or t in seen or re.search(r"@|https?://|(?:\d[ .()-]*){9}", t):
            raise ValueError("Review duplicate, blank or contact pattern")
        seen.add(t)
        w = t.split()
        spans.append(set(zip(w,w[1:],w[2:],w[3:],w[4:])))
    near = [(i,j) for i,a in enumerate(spans) for j,b in enumerate(spans[:i])
            if a and b and len(a&b)/len(a|b) >= .8]
    return dict(sha256=PIN, paragraphs=len(rows), articles=dict(Counter(
        r["title"] for r in rows)), words=sum(len(t.split()) for t in seen),
        unique_whitespace_forms=len(set(w for t in seen for w in t.split())),
        characters=sum(map(len,seen)), near_duplicates=near)


def check():
    assert restore(normalize("ا\u0654  پښتو\r\n")) == "ا\u0654  پښتو\r\n"
    assert normalize("ك ک ی ي ې ۍ ئ")["preview"] == "ك ک ی ي ې ۍ ئ"
    assert sentences("دا څه دي؟ دا کتاب دی.") == ["دا څه دي؟","دا کتاب دی."]
    assert tokens("کتاب، پَښتو ۳.۵") == ["کتاب","پَښتو","۳","۵"]
    assert inspect("پښتو AI")["script"] == "mixed"
    assert inspect("سلام")["pashto_markers"] == []
    assert inspect("ک\u200cل")["review"] == [(1,"U+200C")]
    assert inspect("كتاب")["review"] == [(0,"U+0643")]
    print("8 checks passed")


class Pashto:
    """Conservative script cues. 'und' means insufficient evidence."""
    tokenize = staticmethod(tokens)
    sentences = staticmethod(sentences)
    inspect = staticmethod(inspect)
    token_spans = staticmethod(token_spans)
    sentence_spans = staticmethod(sentence_spans)
    analyze = staticmethod(analyze)
    script_annotations = staticmethod(script_annotations)
    preview = staticmethod(normalize)
    restore = staticmethod(restore)

    def normalize(self, text):
        return normalize(text)["preview"]

    def detect_language(self, text):
        info = inspect(text)
        if info["pashto_markers"]:
            return "possible-ps-mixed" if info["script"]=="mixed" else "ps-candidate"
        return "und"

    def lookup(self, word):
        return {"کتابونه":"کتاب","کورونه":"کور","ژبې":"ژبه",
                "کلمې":"کلمه","زده‌کوونکي":"زده‌کوونکی"}.get(word)


def prepare(manifest, target):
    """Build a fresh local snapshot from reviewed sources. Never append."""
    from collections import defaultdict
    from datetime import date
    from tempfile import TemporaryDirectory
    manifest=Path(manifest).resolve()
    target=Path(target).resolve()
    if target.exists():
        raise FileExistsError(target)
    entries=json.loads(manifest.read_text(encoding="utf8"))
    if not entries:
        raise ValueError("No sources")
    seen=set()
    index=defaultdict(list)
    grams=[]
    counts=Counter()
    stats=defaultdict(Counter)
    vocab=set()
    sources={}
    priority={"test":0,"dev":1,"train":2}
    with TemporaryDirectory(dir=target.parent) as temp:
        root=Path(temp)
        for e in sorted(entries,key=lambda a:priority[a["split"]]):
            split=e["split"]
            for key in ("source","url","revision","license","review","lineage",
                        "date","group","file","sha256","domain"):
                if not isinstance(e.get(key),str) or not e[key].strip():
                    raise ValueError("Missing "+key)
            date.fromisoformat(e["date"])
            compact=re.sub("[^a-z0-9]","",json.dumps({k:v for k,v in e.items() if k!="common_voice_free"}).lower())
            if ("commonvoice" in compact or "cvcorpus" in compact or
                e.get("approved") is not True or e.get("common_voice_free") is not True):
                raise ValueError("Unapproved or excluded source")
            if sources.setdefault(e["group"],split)!=split:
                raise ValueError("Source group crosses splits")
            path=(manifest.parent/e["file"]).resolve()
            if not path.is_relative_to(manifest.parent):
                raise ValueError("Input outside manifest folder")
            with path.open("rb") as f, (root/(split+".jsonl")).open("a",encoding="utf8") as out:
                digest=hashlib.sha256()
                for n,line in enumerate(f,1):
                    digest.update(line)
                    row=json.loads(line.decode("utf8"))
                    if e.get("title") and row["title"]!=e["title"]:
                        continue
                    t=normalize(row["text"])["preview"].strip()
                    if not t or not any("ARABIC" in ud.name(c,"") and c.isalpha() for c in t):
                        counts["empty_or_script"]+=1
                        continue
                    if re.search(r"@|https?://|(?:\d[ .()-]*){9}",t,re.I):
                        counts["contact"]+=1
                        continue
                    w=t.split()
                    key=hashlib.sha256(" ".join(w).encode()).hexdigest()
                    if key in seen:
                        counts["exact"]+=1
                        continue
                    g=set(zip(w,w[1:],w[2:],w[3:],w[4:]))
                    matches=Counter(i for k in g for i in index.get(k,()))
                    if any(5*m>=4*(len(g)+grams[i]-m) for i,m in matches.items()):
                        counts["near"]+=1
                        continue
                    for k in g:
                        index[k].append(len(grams))
                    grams.append(len(g))
                    seen.add(key)
                    vocab.update(w)
                    stats[split].update(rows=1,words=len(w),characters=len(t))
                    out.write(json.dumps(dict(text=t,source=e["source"],line=n,
                        sha256=key,group=e["group"],dialect=e.get("dialect","unknown"),
                        domain=e["domain"]),ensure_ascii=False)+"\n")
                if digest.hexdigest()!=e["sha256"]:
                    raise ValueError("Source hash mismatch")
        if not stats["train"]["rows"]:
            raise ValueError("No training examples survived")
        report=dict(splits=stats,excluded=counts,unique_whitespace_forms=len(vocab),
                    pipeline="0.3.0",unicode=ud.unidata_version)
        for name,obj in (("report",report),("sources",entries)):
            (root/(name+".json")).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")
        root.rename(target)
        return report


def main():
    import sys
    if len(sys.argv)==4 and sys.argv[1]=="prepare":
        print(json.dumps(prepare(*sys.argv[2:]),indent=2))
    elif sys.argv[1:]==["check"]:
        check()
    elif len(sys.argv)==3 and sys.argv[1]=="inspect":
        print(json.dumps(inspect(sys.argv[2]),ensure_ascii=False))
    elif len(sys.argv)==3 and sys.argv[1]=="analyze":
        print(json.dumps(analyze(sys.argv[2]),ensure_ascii=False))
    else:
        raise SystemExit("Use check | inspect TEXT | analyze TEXT | prepare MANIFEST NEW_FOLDER")


if __name__=="__main__":
    main()
