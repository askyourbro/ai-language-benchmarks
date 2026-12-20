"""Tokenization: the CPU step that turns text into model inputs.

tiktoken (OpenAI's tokenizer) has its core written in Rust. Here it is compared with
a pure-Python implementation of the exact same GPT-2 byte-pair-encoding algorithm,
using the same vocabulary and the same regex. We check the token IDs are identical,
then compare speed. Text: "Pride and Prejudice" (public domain, Project Gutenberg).

usage: python tokenizer_bench.py [text_path]
"""
import json
import os
import sys
import time
import urllib.request

import regex  # installed with tiktoken (needed for \p{L} in the GPT-2 pattern)
import tiktoken

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK_URL = "https://www.gutenberg.org/cache/epub/1342/pg1342.txt"


def load_text(path=None):
    path = path or os.path.join(HERE, "pride_and_prejudice.txt")
    if not os.path.exists(path):
        urllib.request.urlretrieve(BOOK_URL, path)
    with open(path, encoding="utf-8") as f:
        return f.read()


class PurePythonBPE:
    """GPT-2 BPE in plain Python: same algorithm as tiktoken's Rust core."""

    def __init__(self, enc):
        self.ranks = enc._mergeable_ranks  # bytes -> token id
        self.pattern = regex.compile(enc._pat_str)

    def _bpe(self, piece):
        if piece in self.ranks:
            return [self.ranks[piece]]
        parts = [bytes([b]) for b in piece]
        while len(parts) > 1:
            best_i, best_rank = -1, None
            for i in range(len(parts) - 1):
                rank = self.ranks.get(parts[i] + parts[i + 1])
                if rank is not None and (best_rank is None or rank < best_rank):
                    best_i, best_rank = i, rank
            if best_i < 0:
                break
            parts[best_i:best_i + 2] = [parts[best_i] + parts[best_i + 1]]
        return [self.ranks[p] for p in parts]

    def encode(self, text):
        out = []
        for word in self.pattern.findall(text):
            out.extend(self._bpe(word.encode("utf-8")))
        return out


def main():
    text = load_text(sys.argv[1] if len(sys.argv) > 1 else None)
    enc = tiktoken.get_encoding("gpt2")
    py_bpe = PurePythonBPE(enc)
    mb = len(text.encode("utf-8")) / 2**20

    enc.encode_ordinary("warm up")
    t0 = time.perf_counter()
    rust_tokens = enc.encode_ordinary(text)
    rust_s = time.perf_counter() - t0

    t0 = time.perf_counter()
    py_tokens = py_bpe.encode(text)
    py_s = time.perf_counter() - t0

    same = rust_tokens == py_tokens
    for impl, s in (("pure python BPE", py_s), ("tiktoken (Rust core)", rust_s)):
        print(json.dumps({"bench": "tokenizer", "impl": impl, "mb": round(mb, 3),
                          "tokens": len(rust_tokens), "identical_output": same,
                          "seconds": s, "mb_per_s": mb / s}))


if __name__ == "__main__":
    main()
