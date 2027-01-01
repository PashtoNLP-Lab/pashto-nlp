# Pashto AI Lab · Candidate screening 01
1 January 2027 · Private review · 0 words admitted to training

The existing three articles total 29,433 whitespace words across all splits. The training partition contains 28,080. The following five articles are new candidates. Counts are measured after removing numeric reference markers and normalizing whitespace and NFC. One paragraph is flagged for language or length. No overlap or contact flags fired in this batch. Those checks cannot establish originality, permission, language or anonymity.

|Source and revision|Screened|Queued|Candidate words|
|---|---:|---:|---:|
|[پښتو](https://ps.wikipedia.org/w/index.php?title=%D9%BE%DA%9A%D8%AA%D9%88&oldid=371650)|69|68|3595|
|[کابل](https://ps.wikipedia.org/w/index.php?title=%DA%A9%D8%A7%D8%A8%D9%84&oldid=371447)|12|12|1836|
|[اوبه](https://ps.wikipedia.org/w/index.php?title=%D8%A7%D9%88%D8%A8%D9%87&oldid=369505)|11|11|704|
|[د کمپیوټر ځانګړتیاوي](https://ps.wikipedia.org/w/index.php?title=%D8%AF_%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%BC%D8%B1_%DA%81%D8%A7%D9%86%DA%AB%DA%93%D8%AA%DB%8C%D8%A7%D9%88%D9%8A&oldid=299470)|3|3|165|
|[ځمکه](https://ps.wikipedia.org/w/index.php?title=%DA%81%D9%85%DA%A9%D9%87&oldid=366364)|15|15|1637|
|Total|110|109|7,937|

Text attribution belongs to Pashto Wikipedia contributors. Follow each revision link to its page history for contributor credit. The source pages displayed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Review embedded third-party material and attribution separately before reuse.

## Reproduce the screen

Keep private JSON exports outside Git. Store one file per article as 0.json through 4.json in table order. Use title, url (permanent revision link), license (the page license URL), and rows (a list of visible paragraph strings). Use the article body selector in review_corpus.py. Skip table, aside and nav descendants. Trim inner text and keep paragraphs of at least 100 characters. The source hashes below are for the captured JSON bytes. Changes in rendering or JSON serialization may change hashes. Existing baseline files must be train.jsonl, dev.jsonl and test.jsonl from the pilot.

    python -m unittest discover -v
    python review_corpus.py /path/to/pilot /path/to/candidates new-report.json

The report contains one-based source row numbers and normalized paragraph digests. Exact matching ignores spacing. Five-token sets flag Jaccard overlap of at least 80 percent or containment of at least 80 percent of the shorter set with at least eight shared shingles. Screening is order-dependent. Review quotes, lists and copied passages separately.

## Before training

Two readers should independently flag non-Pashto content, personal details, citations and dialect-sensitive spelling. Resolve conflicts before approval. Reserve independent sources for new tests and keep the current evaluation splits frozen. Retain raw forms. Do not treat low marker counts as evidence that a paragraph is not Pashto.

دا متنونه لا د روزنې لپاره نه دي منل شوي. د هرې فقرې ژبه، سرچینه او د کارولو اجازه جلا وڅېړئ.

## Capture summary and fingerprints

```json
{
  "status": "review only",
  "baseline": {
    "test": "07b28ffa9946f30d9dddc7fe0f8b6338851f03f35392dd99e204afcefe76617b",
    "dev": "79d817d849f3358241f1ae90a09e6417071a1b112f4ba625a76f0786ad6943de",
    "train": "7b304b7277fe06fb29bc0cca6de68ce0a2d2100971eeba8eca956114ef262fde"
  },
  "sources": [
    {
      "title": "پښتو - ويکيپېډيا",
      "url": "https://ps.wikipedia.org/w/index.php?title=%D9%BE%DA%9A%D8%AA%D9%88&oldid=371650",
      "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.ps",
      "sha256": "d0dd268253c0c7037c58dfb537e44faf202df6caefef18d0122bf6bf1d8db9c1",
      "counts": {
        "indexed": 68,
        "language_or_length_review": 1
      },
      "words": 3595
    },
    {
      "title": "کابل - ويکيپېډيا",
      "url": "https://ps.wikipedia.org/w/index.php?title=%DA%A9%D8%A7%D8%A8%D9%84&oldid=371447",
      "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.ps",
      "sha256": "82ac06b125cb69f8d01ee3471f5c13ed97b800ecfa36e12425a9217b0ae9979e",
      "counts": {
        "indexed": 12
      },
      "words": 1836
    },
    {
      "title": "اوبه - ويکيپېډيا",
      "url": "https://ps.wikipedia.org/w/index.php?title=%D8%A7%D9%88%D8%A8%D9%87&oldid=369505",
      "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.ps",
      "sha256": "2f7df8f01011d60645c9382deabf23f3c6134e6fa706438501f1591a57293ba2",
      "counts": {
        "indexed": 11
      },
      "words": 704
    },
    {
      "title": "د کمپیوټر ځانګړتیاوي - ويکيپېډيا",
      "url": "https://ps.wikipedia.org/w/index.php?title=%D8%AF_%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%BC%D8%B1_%DA%81%D8%A7%D9%86%DA%AB%DA%93%D8%AA%DB%8C%D8%A7%D9%88%D9%8A&oldid=299470",
      "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.ps",
      "sha256": "984a601cc0bffbaac747dd2d3020971779e1a6a9d0c5054ce0873c26e4a90997",
      "counts": {
        "indexed": 3
      },
      "words": 165
    },
    {
      "title": "ځمکه - ويکيپېډيا",
      "url": "https://ps.wikipedia.org/w/index.php?title=%DA%81%D9%85%DA%A9%D9%87&oldid=366364",
      "license": "https://creativecommons.org/licenses/by-sa/4.0/deed.ps",
      "sha256": "80733a666cc6fe3ec40d6d97496d7fb7a634df9a76cc4611451f0c4fe1d57abc",
      "counts": {
        "indexed": 15
      },
      "words": 1637
    }
  ],
  "words": 7937
}
```
