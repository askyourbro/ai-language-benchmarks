# Naive matrix multiplication: same triple loop and same data as matmul.py (Mojo 1.x).
from std.time import perf_counter_ns
from std.sys import argv


def main() raises:
    var n = 400
    var args = argv()
    if len(args) > 1:
        n = atol(args[1])
    var a = List[Float64](capacity=n * n)
    var b = List[Float64](capacity=n * n)
    for i in range(n):
        for j in range(n):
            a.append(Float64((i + j) % 10) / 10.0)
            b.append(Float64((3 * i + j) % 10) / 10.0)
    var t0 = perf_counter_ns()
    var c = List[Float64](capacity=n * n)
    for i in range(n):
        for j in range(n):
            var s: Float64 = 0.0
            for k in range(n):
                s += a[i * n + k] * b[k * n + j]
            c.append(s)
    var dt = Float64(perf_counter_ns() - t0) / 1e9
    var total: Float64 = 0.0
    for i in range(n):
        var row_sum: Float64 = 0.0
        for j in range(n):
            row_sum += c[i * n + j]
        total += row_sum
    var gflops = 2.0 * Float64(n) * Float64(n) * Float64(n) / dt / 1e9
    # print the checksum with 4 decimals, like the other languages
    var scaled = Int(total * 10000.0 + 0.5)
    var frac = String(scaled % 10000)
    while frac.byte_length() < 4:
        frac = "0" + frac
    print('{"bench": "matmul", "lang": "mojo", "variant": "naive", "n": ', n,
          ', "answer": "', scaled // 10000, ".", frac, '", "seconds": ', dt,
          ', "gflops": ', gflops, "}", sep="")
