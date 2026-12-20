# Word frequency count: same task as wordfreq.py, written for Mojo 1.x.
from std.time import perf_counter_ns
from std.sys import argv
from std.collections import Dict


def main() raises:
    var path = String("corpus.txt")
    var args = argv()
    if len(args) > 1:
        path = String(args[1])
    var t0 = perf_counter_ns()
    var text: String
    with open(path, "r") as f:
        text = f.read()
    var counts = Dict[String, Int]()
    for w in text.split():
        var key = String(w)
        counts[key] = counts.get(key, 0) + 1
    var best_w = String("")
    var best_c = 0
    for item in counts.items():
        if item.value > best_c or (item.value == best_c and item.key < best_w):
            best_w = item.key
            best_c = item.value
    var dt = Float64(perf_counter_ns() - t0) / 1e9
    print('{"bench": "wordfreq", "lang": "mojo", "variant": "std", "answer": "', best_w,
          ":", best_c, ":", len(counts), '", "seconds": ', dt, "}", sep="")
