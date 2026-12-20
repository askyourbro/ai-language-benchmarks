"""Pure Python vs the same function compiled from Rust (PyO3), called from Python.

This is the real-world pattern: keep the Python code, move only the hot loop to Rust.
Requires the `fastcore` wheel built from ./fastcore with maturin.

usage: python bench_pyo3.py COLLATZ_N CORPUS_PATH
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "speed"))
from collatz import longest_collatz  # noqa: E402  (the pure-Python version)
from wordfreq import count_counter  # noqa: E402

import fastcore  # noqa: E402  (the Rust version)


def timed(fn, *args):
    t0 = time.perf_counter()
    out = fn(*args)
    return out, time.perf_counter() - t0


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
    corpus = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "speed", "corpus.txt")

    (py_ans, py_s) = timed(longest_collatz, n)
    (rs_ans, rs_s) = timed(fastcore.longest_collatz, n)
    assert tuple(py_ans) == tuple(rs_ans), (py_ans, rs_ans)
    for impl, ans, s in (("pure python", py_ans, py_s), ("python + rust (pyo3)", rs_ans, rs_s)):
        print(json.dumps({"bench": "pyo3_collatz", "impl": impl, "n": n,
                          "answer": f"{ans[0]}:{ans[1]}", "seconds": s}))

    with open(corpus, encoding="utf-8") as f:
        text = f.read()

    def py_wordfreq(t):
        c = count_counter(t)
        w, k = min(c.items(), key=lambda kv: (-kv[1], kv[0]))
        return w, k, len(c)

    (py_ans, py_s) = timed(py_wordfreq, text)
    (rs_ans, rs_s) = timed(fastcore.word_freq, text)
    assert tuple(py_ans) == tuple(rs_ans), (py_ans, rs_ans)
    for impl, ans, s in (("python Counter", py_ans, py_s), ("python + rust (pyo3)", rs_ans, rs_s)):
        print(json.dumps({"bench": "pyo3_wordfreq", "impl": impl,
                          "answer": f"{ans[0]}:{ans[1]}:{ans[2]}", "seconds": s}))
