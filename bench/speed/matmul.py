"""Matrix multiplication C = A x B (N x N, 64-bit floats).

The naive triple loop is written identically in every language.
variants:
  pure   the triple loop in plain Python
  numpy  one call: A @ B (NumPy hands it to an optimized BLAS library written in C/assembly)

Answer = checksum (sum of all entries of C), so every language can be compared.
"""
import json
import sys
import time


def make(n):
    a = [[((i + j) % 10) / 10.0 for j in range(n)] for i in range(n)]
    b = [[((3 * i + j) % 10) / 10.0 for j in range(n)] for i in range(n)]
    return a, b


def matmul(a, b, n):
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        ai, ci = a[i], c[i]
        for j in range(n):
            s = 0.0
            for k in range(n):
                s += ai[k] * b[k][j]
            ci[j] = s
    return c


def checksum(c):
    total = 0.0
    for row in c:
        row_sum = 0.0
        for v in row:
            row_sum += v
        total += row_sum
    return total


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    variant = sys.argv[2] if len(sys.argv) > 2 else "pure"
    a, b = make(n)
    if variant == "numpy":
        import numpy as np
        A, B = np.array(a), np.array(b)
        t0 = time.perf_counter()
        C = A @ B
        dt = time.perf_counter() - t0
        total = checksum(C.tolist())
    else:
        t0 = time.perf_counter()
        C = matmul(a, b, n)
        dt = time.perf_counter() - t0
        total = checksum(C)
    gflops = 2 * n ** 3 / dt / 1e9
    print(json.dumps({"bench": "matmul", "lang": "python", "variant": variant, "n": n,
                      "answer": f"{total:.4f}", "seconds": dt, "gflops": gflops}))
