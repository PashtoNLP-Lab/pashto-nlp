# Pashto NLP Toolkit · د پښتو ژبې د متن شننې وسایل

A dependency-free Python toolkit from Pashto AI Lab (F-PAIDI), founded by Fida Mohammad Safi, Kabul. It provides reversible text processing, source offsets, character inspection and auditable corpus preparation.

## Installation

Python 3.10+:

```sh
python -m pip install .
pashto-nlp check
pashto-nlp inspect "زه پښتو لیکم."
pashto-nlp analyze "زده‌کوونکی، ۳.۵"
python -m unittest discover -v
```

```python
from pashto_nlp import Pashto
nlp = Pashto()
text = "زه پښتو لیکم."
print(nlp.token_spans(text))
print(nlp.sentence_spans(text))
print(nlp.script_annotations("يیېۍئ"))
assert nlp.restore(nlp.preview(text)) == text
```

Offsets are zero-based Unicode code-point positions, with exclusive ends. The legacy token and sentence APIs retain their original boundaries. Decimal separators split legacy tokens; use the annotations to inspect digits and punctuation. Five yeh forms are preserved; the toolkit never silently equates them. Its script clues and five-item inflection lookup are not a validated language detector or full morphology engine.

See [Quick start](QUICKSTART.md) and [Corpus review](CORPUS_REVIEW.md). The corpus pipeline requires a rights-reviewed manifest, verified hashes, explicit Common Voice exclusion and source-grouped splits. Approval fields are reviewer attestations, not automatic proof of license or consent. Keep source text, normalization records and private review material outside this repository.

## پښتو

دا وسایل د پښتو متن د کلمو او جملو د بېلولو، د تورو د پېژندلو او د سرچینو د کتنې لپاره کارېږي. د متن اصلي بڼه ساتي. د «ی» پنځه بېلابېلې بڼې نه سره ګډوي. د ژبې په اړه اټکل قطعي نه دی.

[F-PAIDI](https://fidamuhammadkhan.github.io/f-paidi/) · [Hugging Face](https://huggingface.co/PashtoNLP-Lab) · [GitHub](https://github.com/PashtoNLP-Lab)
