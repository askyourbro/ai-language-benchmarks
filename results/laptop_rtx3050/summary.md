# Benchmark results

Machine: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel (12 logical CPUs), Windows-11-10.0.26300-SP0

Toolchains: python: 3.14.6, python_free_threaded: 3.15.3

## Speed: collatz

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Python | 23.1638 | 1.0x |

## Speed: wordfreq

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Python (Counter, C-accelerated) | 0.4305 | 1.0x |
| Python (plain loop) | 0.4975 | 0.9x |

## Speed: matmul

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Python + NumPy (BLAS) | 0.0059 | 1640.1x |
| Python (pure loops) | 9.6943 | 1.0x |

## Memory: 10 million integers

| implementation | MB | bytes per number |
|---|---|---|
| Python list | 382.7 | 40.1 |
| Python array('q') | 76.8 | 8.0 |
| Python + NumPy | 76.3 | 8.0 |

## Startup (hello world)

| implementation | ms | binary MB |
|---|---|---|
| Python | 96.4 | (interpreter) |

## Concurrency: count primes

| implementation | mode | seconds |
|---|---|---|
| Python 3.15t, GIL on | seq | 8.319 |
| Python 3.15t, GIL on | threads | 8.115 |
| Python 3.15t, GIL on | processes | 2.932 |
| Python 3.15t, GIL off | seq | 7.992 |
| Python 3.15t, GIL off | threads | 1.395 |
| Python 3.15t, GIL off | processes | 2.946 |

## gpu

- {"bench": "gpu_info", "gpu": "NVIDIA GeForce RTX 3050 6GB Laptop GPU", "torch": "2.14.1+cu130"}
- {"bench": "gpu_matmul", "impl": "numpy CPU (BLAS)", "n": 4096, "seconds": 0.47535619999689516, "tflops": 0.2891283493786295}
- {"bench": "gpu_matmul", "impl": "pytorch GPU fp32 (cuBLAS)", "n": 4096, "seconds": 0.045453819999966075, "tflops": 3.0237052347218025}
- {"bench": "gpu_matmul", "impl": "pytorch GPU fp16 (cuBLAS)", "n": 4096, "seconds": 0.00865348500010441, "tflops": 15.88249745279985}
- {"bench": "gpu_launch", "impl": "1 number per op", "elements": 1, "seconds_per_op": 2.5910750002367422e-05, "ns_per_element": 25910.750002367422}
- {"bench": "gpu_launch", "impl": "16M numbers per op", "elements": 16000000, "seconds_per_op": 0.001038420499971835, "ns_per_element": 0.06490128124823968}
- {"bench": "gpu_fusion", "impl": "eager PyTorch (5 kernels)", "n": 16000000, "seconds": 0.005718164000136312, "gb_per_s": 22.38480743066283}
- {"bench": "gpu_fusion", "impl": "triton", "skipped": "triton not installed"}

## Safety demos

### Python: out_of_bounds
exit code 1
```
before: is_admin = 0
Traceback (most recent call last):
  File ".\bench\safety\python\out_of_bounds.py", line 12, in <module>
    name[i] = byte  # i = 8 -> IndexError
    ~~~~^^^
IndexError: bytearray index out of range
```

### Python: use_after_free
exit code 0
```
references to the session object: 2
old reference still sees: guest is_admin = False
-> the object was never freed, because a reference still existed
```

### Python: race_condition
exit code 0
```
{"bench": "race", "lang": "python", "gil": true, "counter": 1600000, "expected": 1600000, "lost_updates": 0}
```

### Python free-threaded: race_condition
exit code 0
```
{"bench": "race", "lang": "python", "gil": false, "counter": 285442, "expected": 1600000, "lost_updates": 1314558}
```

### Python free-threaded + PYTHON_GIL=1: race_condition
exit code 0
```
{"bench": "race", "lang": "python", "gil": true, "counter": 1600000, "expected": 1600000, "lost_updates": 0}
```

## Errors

- tokenizer: `Traceback (most recent call last):
  File ".\bench\ai\tokenizer_bench.py", line 16, in <module>
    import regex  # installed with tiktoken (needed for \p{L} in the GPT-2 pattern)
    ^^^^^^^^^^^^
  File "<home>\AppData\Local\Python\py`
