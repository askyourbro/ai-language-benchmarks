"""Longest Collatz chain below N.

A pure CPU loop: integer math, branches, no memory allocation, no libraries.
The exact same algorithm is written in Python, Rust, Go, C and Mojo.
"""
import json
import sys
import time


def longest_collatz(limit):
    best_start, best_steps = 1, 0
    for start in range(1, limit):
        x, steps = start, 0
        while x != 1:
            if x % 2 == 0:
                x //= 2
            else:
                x = 3 * x + 1
            steps += 1
        if steps > best_steps:
            best_start, best_steps = start, steps
    return best_start, best_steps


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
    t0 = time.perf_counter()
    start, steps = longest_collatz(n)
    dt = time.perf_counter() - t0
    print(json.dumps({"bench": "collatz", "lang": "python", "n": n,
                      "answer": f"{start}:{steps}", "seconds": dt}))
