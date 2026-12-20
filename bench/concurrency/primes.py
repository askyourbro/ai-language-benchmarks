"""Count primes below N by trial division: CPU-bound work split into chunks.

modes:
  seq        one thread
  threads    a thread pool (blocked by the GIL on normal Python; truly parallel
             on free-threaded Python 3.13t/3.14t/3.15t)
  processes  a process pool (the classic workaround: separate interpreters,
             separate GILs, but data must be copied between processes)

usage: python primes.py N MODE WORKERS
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

CHUNKS = 64


def count_primes(lo, hi):
    count = 0
    for n in range(max(lo, 2), hi):
        if n < 4:
            count += 1
            continue
        if n % 2 == 0:
            continue
        d, prime = 3, True
        while d * d <= n:
            if n % d == 0:
                prime = False
                break
            d += 2
        if prime:
            count += 1
    return count


def count_chunk(bounds):
    return count_primes(*bounds)


def chunks(n):
    step = (n + CHUNKS - 1) // CHUNKS
    return [(i, min(i + step, n)) for i in range(0, n, step)]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3_000_000
    mode = sys.argv[2] if len(sys.argv) > 2 else "seq"
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else (os.cpu_count() or 1)
    t0 = time.perf_counter()
    if mode == "seq":
        workers = 1
        total = sum(count_chunk(c) for c in chunks(n))
    else:
        pool_cls = ThreadPoolExecutor if mode == "threads" else ProcessPoolExecutor
        with pool_cls(max_workers=workers) as pool:
            total = sum(pool.map(count_chunk, chunks(n)))
    dt = time.perf_counter() - t0
    gil = sys._is_gil_enabled() if hasattr(sys, "_is_gil_enabled") else True
    print(json.dumps({"bench": "primes", "lang": "python", "mode": mode, "workers": workers,
                      "gil": gil, "n": n, "answer": str(total), "seconds": dt}))
