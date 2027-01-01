# Pashto NLP toolkit 0.3.0
[Lab on Hugging Face](https://huggingface.co/PashtoNLP-Lab) · [F-PAIDI](https://fidamuhammadkhan.github.io/f-paidi/)

Python 3.10 or newer. Run in the repository root.

```shell
python -m pip install .
python -m unittest discover -v
pashto-nlp check
pashto-nlp inspect "زه پښتو لیکم."
```

The installed package uses the Python standard library. Building it requires setuptools 68 or newer. For a quick check without installing, run `python pashto_nlp.py check`.

```python
from pashto_nlp import Pashto
nlp = Pashto()
print(nlp.tokenize("زه پښتو لیکم."))  # ['زه', 'پښتو', 'لیکم']
record = nlp.preview("زه   پښتو لیکم.")
print(record["preview"])
assert nlp.restore(record) == "زه   پښتو لیکم."
```

Use `nlp.token_spans(text)`, `nlp.sentence_spans(text)` and `nlp.script_annotations(text)` for original code-point offsets, or `pashto-nlp analyze TEXT` for JSON. The existing tokenization behavior is preserved.

The preview retains raw text. Keep it private. A script cue cannot identify all Pashto or distinguish all Dari text. An und result means insufficient evidence. The five-form lookup illustrates the interface. Human evaluation is pending.

## Prepare a private corpus

Use UTF-8 JSONL with a text field per line. Keep all source files under a local directory outside the repository. In that directory save a JSON array of source records as manifest.json. See test_nlp.py for working synthetic fixtures.

Each record requires source, url, revision, license, review, lineage, date (YYYY-MM-DD), group, file (relative), sha256, domain and split (train, dev or test). The optional title filters rows. Use approved and common_voice_free booleans only after checking rights, privacy and source history. Never approve Common Voice derivatives. Use the same group for related documents and keep each group in one split.

Run `pashto-nlp prepare manifest.json new_snapshot` with a fresh destination. Inspect report.json and compare the output to the source manifest. Test rows have priority over dev, then train. Exact matches ignore whitespace differences. Near matches use word five-gram overlap with Jaccard similarity of at least 0.8. Independently review short passages, partial overlap, contact details and permissions. Run small batches first as the index grows in memory.

## پښتو لارښوونې

د ازموینې لپاره لومړی پورته قوماندې وچلوئ. د کلمو د بېلولو او د ژبې د پېژندلو پایلې لومړنۍ دي. اصلي متن خوندي وساتئ. د هرې سرچینې د کارولو اجازه او د شخصي معلوماتو خوندیتوب وڅېړئ. د ازموینې متن د روزنې په ډله کې مه اچوئ.
