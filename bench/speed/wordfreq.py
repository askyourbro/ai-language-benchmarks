"""Word frequency count: read a text file, split on whitespace, count every word.

This is the kind of string + hash-map work that text/AI data pipelines do.
Answer = most common word : its count : number of unique words.

variants:
  counter  idiomatic Python: collections.Counter (its counting loop is written in C)
  loop     a plain Python for-loop with a dict
"""
import json
import sys
import time
from collections import Counter


def count_counter(text):
    return Counter(text.split())


def count_loop(text):
    counts = {}
    for word in text.split():
        counts[word] = counts.get(word, 0) + 1
    return counts


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "corpus.txt"
    variant = sys.argv[2] if len(sys.argv) > 2 else "counter"
    t0 = time.perf_counter()
    with open(path, encoding="utf-8") as f:
        text = f.read()
    counts = count_counter(text) if variant == "counter" else count_loop(text)
    top_word, top_count = min(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    dt = time.perf_counter() - t0
    print(json.dumps({"bench": "wordfreq", "lang": "python", "variant": variant,
                      "answer": f"{top_word}:{top_count}:{len(counts)}", "seconds": dt}))
