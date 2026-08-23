# Text Summarizer 📝

Extractive text summarizer that scores sentences by keyword frequency - no ML models, no downloads, pure standard library.

## Features

- Frequency-based sentence scoring with position bias for leads
- Stop-word filtering and stemming-lite normalization (plural stripping)
- Choose summary ratio (`--ratio 0.3`) or fixed sentence count (`--sentences 5`)
- Preserves original sentence order for readable output
- Reads files or piped stdin

## Usage

```bash
python summarize.py article.txt
python summarize.py article.txt --sentences 3
cat long_report.txt | python summarize.py --ratio 0.25
```

## Example

```
$ python summarize.py news.txt --sentences 2
Original : 24 sentences, 612 words
Summary  : 2 sentences, 58 words (9.5% of original)

The central bank raised interest rates by 50 basis points on Friday.
Officials signaled further increases may follow if inflation stays elevated.
```

## How It Works

1. Split text into sentences
2. Score each sentence = sum of normalized word frequencies ÷ length
3. Leading sentences get a small boost (news-style inverted pyramid)
4. Pick the top N, then re-sort them into original order

---
Part of my **31 Python Projects** challenge - one small, genuine project at a time.
