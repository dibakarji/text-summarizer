#!/usr/bin/env python3
"""Extractive summarizer: score sentences by word frequency, keep the best."""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "is", "are", "was", "were", "be", "been", "it", "this",
    "that", "as", "from", "i", "you", "he", "she", "we", "they", "his", "her",
    "its", "their", "our", "my", "your", "not", "no", "so", "if", "then",
    "than", "too", "very", "can", "will", "just", "about", "into", "over",
    "after", "under", "has", "have", "had", "do", "does", "did", "would",
    "could", "should", "there", "here", "when", "which", "who", "whom",
}


def normalize(word: str) -> str:
    """Lightweight normalization: lowercase + strip plural 's'."""
    w = re.sub(r"[^a-z0-9]", "", word.lower())
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", text)
    return [p.strip() for p in parts if p.strip()]


def score_sentences(sentences: list[str]) -> list[tuple[int, float]]:
    words_per_sentence = [[normalize(w) for w in s.split()] for s in sentences]
    flat = [w for ws in words_per_sentence for w in ws if w and w not in STOP_WORDS]
    freq = Counter(flat)
    max_freq = max(freq.values(), default=1)

    scores = []
    for idx, words in enumerate(words_per_sentence):
        meaningful = [w for w in words if w and w not in STOP_WORDS]
        if not meaningful:
            scores.append((idx, 0.0))
            continue
        base = sum(freq[w] / max_freq for w in meaningful) / len(meaningful)
        position_boost = 1.15 if idx < 2 else 1.0  # lead sentences matter most
        scores.append((idx, base * position_boost))
    return scores


def summarize(text: str, keep: int) -> tuple[list[str], int]:
    sentences = split_sentences(text)
    if not sentences:
        return [], 0
    keep = min(keep, len(sentences))
    ranked = sorted(score_sentences(sentences), key=lambda p: -p[1])
    chosen = sorted(idx for idx, _ in ranked[:keep])
    return [sentences[i] for i in chosen], len(sentences)


def main():
    parser = argparse.ArgumentParser(description="Extractive text summarizer")
    parser.add_argument("file", nargs="?", type=Path,
                        help="Text file to summarize (blank = stdin)")
    parser.add_argument("--ratio", type=float, default=0.3,
                        help="Fraction of sentences to keep (default: 0.3)")
    parser.add_argument("--sentences", type=int,
                        help="Keep exactly this many sentences")
    args = parser.parse_args()

    if args.file:
        if not args.file.is_file():
            sys.exit(f"File not found: {args.file}")
        text = args.file.read_text(encoding="utf-8", errors="replace")
        source = args.file.name
    else:
        text = sys.stdin.read()
        source = "stdin"

    total_words = len(text.split())
    n_sentences = len(split_sentences(text))
    if n_sentences == 0:
        sys.exit("No readable sentences found.")

    keep = args.sentences or max(1, round(n_sentences * args.ratio))
    summary, _ = summarize(text, keep)
    summary_words = sum(len(s.split()) for s in summary)

    print(f"Source   : {source}")
    print(f"Original : {n_sentences} sentences, {total_words:,} words")
    print(f"Summary  : {len(summary)} sentences, "
          f"{summary_words} words ({summary_words / max(total_words, 1) * 100:.1f}%)\n")
    print("-" * 60)
    print(" ".join(summary))
    print("-" * 60)


if __name__ == "__main__":
    main()
