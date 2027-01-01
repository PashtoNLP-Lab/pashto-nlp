import unittest
from pashto_nlp import Pashto, tokens, sentences, token_spans, sentence_spans, script_annotations, normalize, restore

class SpanTests(unittest.TestCase):
    def check_spans(self, text, parts, legacy):
        self.assertEqual([p["text"] for p in parts], legacy)
        previous=0
        for span in parts:
            self.assertEqual(text[span["start"]:span["end"]],span["text"])
            self.assertGreaterEqual(span["start"],previous)
            previous=span["end"]
    def test_token_offsets(self):
        for text in ["  زه پَښتو لیکم.  ", "۳.۵ + 2.4 AI ګډ متن", "زده‌کوونکی او ک‍ل", "😀له کابل څخه", "", "ي ی ې ۍ ئ", "A_B"]:
            with self.subTest(text=text):
                self.check_spans(text,token_spans(text),tokens(text))
    def test_sentence_offsets(self):
        for text in ["  زه ښه یم؟ دا کتاب دی. \n  بیا راشه! ", "؟!…\n", "۳.۵ AF. دا دی۔هو", "", "سلام؟وعلیکم سلام"]:
            with self.subTest(text=text):
                self.check_spans(text,sentence_spans(text),sentences(text))
    def test_yeh_and_joiners(self):
        raw="يیېۍئ\u200c\u200d\u200f"
        a=script_annotations(raw)
        self.assertEqual([x["kind"] for x in a],["yeh"]*5+["joiner"]*2+["format"])
        self.assertEqual(len({x["codepoint"] for x in a}),8)
        self.assertEqual("".join(x["text"] for x in a),raw)
    def test_reversible(self):
        raw="  ا\u0654\tيیېۍئ\r\n"
        self.assertEqual(restore(normalize(raw)),raw)
        self.assertEqual(Pashto().analyze(raw)["normalization"]["raw"],raw)
    def test_annotation_digits_and_punctuation(self):
        a=script_annotations("۳.۵، AI")
        self.assertEqual([x["kind"] for x in a],["decimal-digit","punctuation","decimal-digit","punctuation","Latin-script","Latin-script"])
if __name__=="__main__": unittest.main()
