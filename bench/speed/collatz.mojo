# Longest Collatz chain below N: same algorithm as collatz.py.
# Written for Mojo 1.x (`def` only; standard library imports start with `std.`).
from std.time import perf_counter_ns
from std.sys import argv


def longest_collatz(limit: Int) -> Tuple[Int, Int]:
    var best_start = 1
    var best_steps = 0
    for start in range(1, limit):
        var x = start
        var steps = 0
        while x != 1:
            if x % 2 == 0:
                x //= 2
            else:
                x = 3 * x + 1
            steps += 1
        if steps > best_steps:
            best_start = start
            best_steps = steps
    return (best_start, best_steps)


def main() raises:
    var n = 1_000_000
    var args = argv()
    if len(args) > 1:
        n = atol(args[1])
    var t0 = perf_counter_ns()
    var r = longest_collatz(n)
    var dt = Float64(perf_counter_ns() - t0) / 1e9
    print('{"bench": "collatz", "lang": "mojo", "n": ', n,
          ', "answer": "', r[0], ":", r[1], '", "seconds": ', dt, "}", sep="")
