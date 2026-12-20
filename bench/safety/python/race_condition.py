"""DEMO: a race condition in Python threads.

`counter += 1` is a read, an add and a write: three steps. With the GIL, threads
switch rarely, so updates are usually (not guaranteed) kept. On free-threaded
Python (3.13t/3.14t) threads truly run at the same time and updates get lost.
Free-threading gives speed, and exposes the races that the GIL used to hide.
"""
import json
import sys
import threading

THREADS, ADDS = 8, 200_000
counter = 0


def work():
    global counter
    for _ in range(ADDS):
        counter += 1


threads = [threading.Thread(target=work) for _ in range(THREADS)]
for t in threads:
    t.start()
for t in threads:
    t.join()

gil = sys._is_gil_enabled() if hasattr(sys, "_is_gil_enabled") else True
expected = THREADS * ADDS
print(json.dumps({"bench": "race", "lang": "python", "gil": gil, "counter": counter,
                  "expected": expected, "lost_updates": expected - counter}))
