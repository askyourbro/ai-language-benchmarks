"""Make a deterministic text corpus for the word-frequency benchmark.

Words follow a Zipf-like distribution, like real language: a few words are
very common, most are rare. Same seed -> identical file on every machine.

usage: python gen_corpus.py [out_path] [n_words]
"""
import random
import sys

out = sys.argv[1] if len(sys.argv) > 1 else "corpus.txt"
n_words = int(sys.argv[2]) if len(sys.argv) > 2 else 5_000_000

rng = random.Random(42)
letters = "abcdefghijklmnopqrstuvwxyz"
vocab, seen = [], set()
while len(vocab) < 50_000:
    w = "".join(rng.choice(letters) for _ in range(rng.randint(2, 10)))
    if w not in seen:
        seen.add(w)
        vocab.append(w)

cum, total = [], 0.0
for rank in range(1, len(vocab) + 1):
    total += 1.0 / rank ** 1.1
    cum.append(total)

words = rng.choices(vocab, cum_weights=cum, k=n_words)
with open(out, "w", encoding="ascii", newline="\n") as f:
    for i in range(0, n_words, 15):
        f.write(" ".join(words[i:i + 15]))
        f.write("\n")
print(f"wrote {out}: {n_words:,} words")
