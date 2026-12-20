"""How much RAM do 10 million 64-bit integers take?

variants:
  list   a normal Python list: every number is a full Python object (~28-32 bytes)
         plus an 8-byte pointer to it in the list
  array  array.array('q'): raw 8-byte integers packed together
  numpy  numpy.int64 array: raw 8-byte integers packed together
"""
import gc
import json
import sys


def rss_bytes():
    try:
        import psutil
        return psutil.Process().memory_info().rss
    except ImportError:
        with open("/proc/self/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
    return None


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000_000
    variant = sys.argv[2] if len(sys.argv) > 2 else "list"
    if variant == "numpy":
        import numpy as np  # import first so the library itself is not counted
    gc.collect()
    before = rss_bytes()
    if variant == "list":
        data = list(range(n))
    elif variant == "array":
        from array import array
        data = array("q", range(n))
    else:
        data = np.arange(n, dtype=np.int64)
    after = rss_bytes()
    used = after - before
    print(json.dumps({"bench": "memory", "lang": "python", "variant": variant, "n": n,
                      "mb": used / 2**20, "bytes_per_item": used / n,
                      "answer": str(len(data))}))
