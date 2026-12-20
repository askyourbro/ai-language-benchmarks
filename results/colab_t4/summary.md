# Benchmark results

Machine: Intel(R) Xeon(R) CPU @ 2.00GHz (2 logical CPUs), Linux-6.6.159+-x86_64-with-glibc2.39

Toolchains: python: 3.15.3, python_free_threaded: 3.15.3, rustc: rustc 1.100.1 (20ddd0171 2026-11-25), go: go version go1.27.5 linux/amd64, gcc: gcc (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0, mojo: Mojo 1.2.0 (2016d0cd)

## Speed: collatz

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Rust | 0.1811 | 70.9x |
| Go | 0.2589 | 49.6x |
| C | 0.2819 | 45.5x |
| Mojo | 0.4982 | 25.8x |
| Python | 12.8350 | 1.0x |

## Speed: wordfreq

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Rust (FxHash) | 0.2843 | 4.1x |
| Rust (default SipHash) | 0.3785 | 3.1x |
| Go | 0.4816 | 2.4x |
| Mojo | 0.8854 | 1.3x |
| Python (Counter, C-accelerated) | 1.1551 | 1.0x |
| Python (plain loop) | 1.2945 | 0.9x |

## Speed: matmul

| implementation | median seconds | x faster than first Python row |
|---|---|---|
| Python + NumPy (BLAS) | 0.0034 | 1412.4x |
| C (naive loops) | 0.0925 | 51.4x |
| Rust (naive loops) | 0.0979 | 48.6x |
| Go (naive loops) | 0.1322 | 36.0x |
| Mojo (naive loops) | 0.3079 | 15.4x |
| Python (pure loops) | 4.7568 | 1.0x |

## Memory: 10 million integers

| implementation | MB | bytes per number |
|---|---|---|
| Python list | 382.1 | 40.1 |
| Python array('q') | 76.5 | 8.0 |
| Python + NumPy | 76.3 | 8.0 |
| Rust Vec<i64> | 76.3 | 8.0 |
| Go []int64 | 76.6 | 8.0 |
| C array | 76.3 | 8.0 |

## Startup (hello world)

| implementation | ms | binary MB |
|---|---|---|
| Python | 23.1 | (interpreter) |
| Rust | 1.0 | 4.49 |
| Go | 1.4 | 2.34 |
| C | 0.8 | 0.02 |
| Mojo | 7.3 | 0.02 |

## Compile time

| program | language | seconds |
|---|---|---|
| collatz | rust | 0.18 |
| collatz | go | 17.70 |
| collatz | c | 0.10 |
| collatz | mojo | 5.24 |
| wordfreq | rust | 0.40 |
| wordfreq | go | 0.41 |
| wordfreq | mojo | 8.53 |
| matmul | rust | 0.17 |
| matmul | go | 0.23 |
| matmul | c | 0.12 |
| matmul | mojo | 5.31 |
| mem | rust | 0.23 |
| mem | go | 0.24 |
| mem | c | 0.07 |
| hello | rust | 0.09 |
| hello | go | 0.24 |
| hello | c | 0.05 |
| hello | mojo | 5.10 |
| primes | rust | 0.51 |
| primes | go | 0.38 |

## Concurrency: count primes

| implementation | mode | seconds |
|---|---|---|
| Python 3.15t, GIL on | seq | 6.279 |
| Python 3.15t, GIL on | threads | 7.651 |
| Python 3.15t, GIL on | processes | 7.828 |
| Python 3.15t, GIL off | seq | 6.271 |
| Python 3.15t, GIL off | threads | 7.734 |
| Python 3.15t, GIL off | processes | 6.589 |
| Rust | seq | 0.344 |
| Rust | threads | 0.297 |
| Go | seq | 0.877 |
| Go | threads | 0.698 |

## pyo3

- {"bench": "pyo3_collatz", "impl": "pure python", "n": 1000000, "answer": "837799:524", "seconds": 12.90188617399997}
- {"bench": "pyo3_collatz", "impl": "python + rust (pyo3)", "n": 1000000, "answer": "837799:524", "seconds": 0.1521611740000708}
- {"bench": "pyo3_wordfreq", "impl": "python Counter", "answer": "axi:695279:49942", "seconds": 1.12973979100002}
- {"bench": "pyo3_wordfreq", "impl": "python + rust (pyo3)", "answer": "axi:695279:49942", "seconds": 0.2772720179999624}

## tokenizer

- {"bench": "tokenizer", "impl": "pure python BPE", "mb": 0.722, "tokens": 196243, "identical_output": true, "seconds": 0.2814770300000191, "mb_per_s": 2.5663928531664184}
- {"bench": "tokenizer", "impl": "tiktoken (Rust core)", "mb": 0.722, "tokens": 196243, "identical_output": true, "seconds": 0.0666556579999451, "mb_per_s": 10.837499168084928}

## gpu

- {"bench": "gpu_info", "gpu": "Tesla T4", "torch": "2.14.1+cu130"}
- {"bench": "gpu_matmul", "impl": "numpy CPU (BLAS)", "n": 4096, "seconds": 1.1455823780000856, "tflops": 0.11997299898409378}
- {"bench": "gpu_matmul", "impl": "pytorch GPU fp32 (cuBLAS)", "n": 4096, "seconds": 0.031045225100001517, "tflops": 4.42705611021623}
- {"bench": "gpu_matmul", "impl": "pytorch GPU fp16 (cuBLAS)", "n": 4096, "seconds": 0.005082781350000687, "tflops": 27.040107375852674}
- {"bench": "gpu_launch", "impl": "1 number per op", "elements": 1, "seconds_per_op": 8.090202999994744e-06, "ns_per_element": 8090.2029999947445}
- {"bench": "gpu_launch", "impl": "16M numbers per op", "elements": 16000000, "seconds_per_op": 0.000550876745000437, "ns_per_element": 0.034429796562527315}
- {"bench": "gpu_fusion", "impl": "eager PyTorch (5 kernels)", "n": 16000000, "seconds": 0.0030242418999978328, "gb_per_s": 42.3246566354668}
- {"bench": "gpu_fusion", "impl": "torch.compile (1 fused Triton kernel)", "n": 16000000, "seconds": 0.0005123627199986913, "gb_per_s": 249.82301600773556}
- {"bench": "gpu_fusion", "impl": "hand-written Triton kernel (Python syntax)", "n": 16000000, "seconds": 0.0005373343199994451, "gb_per_s": 238.21296209058855}

## Safety demos

### C: overflow (-O0)
exit code 0
```
before: is_admin = 0
after:  is_admin = 1 -> ACCESS GRANTED (memory was silently corrupted)
```

### C: use_after_free (-O0)
exit code 0
```
session: user=guest is_admin=0
same memory reused: yes
old pointer now says: user=hacker is_admin=1 -> ACCESS GRANTED
```

### C: use_after_free + AddressSanitizer
exit code 1
```
b/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 8cebda42d140fc2b09639f8b13a5d5f2e617ef09)
    #3 0x7fa45bf9b28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 8cebda42d140fc2b09639f8b13a5d5f2e617ef09)
    #4 0x5a9cf22db1a4 in _start (/content/bench_project/build/safety_uaf_asan_c+0x11a4) (BuildId: 88853a30e93e7bab3e20602b98aa5874995df12a)

previously allocated by thread T0 here:
    #0 0x7fa45c2819c7 in malloc ../../../../src/libsanitizer/asan/asan_malloc_linux.cpp:69
    #1 0x5a9cf22db27e in main /content/bench_project/bench/safety/c/use_after_free.c:21
    #2 0x7fa45bf9b1c9  (/lib/x86_64-linux-gnu/libc.so.6+0x2a1c9) (BuildId: 8cebda42d140fc2b09639f8b13a5d5f2e617ef09)
    #3 0x7fa45bf9b28a in __libc_start_main (/lib/x86_64-linux-gnu/libc.so.6+0x2a28a) (BuildId: 8cebda42d140fc2b09639f8b13a5d5f2e617ef09)
    #4 0x5a9cf22db1a4 in _start (/content/bench_project/build/safety_uaf_asan_c+0x11a4) (BuildId: 88853a30e93e7bab3e20602b98aa5874995df12a)

SUMMARY: AddressSanitizer: heap-use-after-free /content/bench_project/bench/safety/c/use_after_free.c:35 in main
Shadow bytes around the buggy address:
  0x502ffffffd80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x502ffffffe00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x502ffffffe80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x502fffffff00: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
  0x502fffffff80: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
=>0x503000000000: fa fa 00 00 00 fa 
```

### Rust: use_after_free
Did not compile:
```
error[E0505]: cannot move out of `session` because it is borrowed
  --> /content/bench_project/bench/safety/rust/use_after_free.rs:16:10
   |
13 |     let session = Session { name: String::from("guest"), is_admin: false };
   |         ------- binding `session` declared here
14 |     let r = &session; // keep a reference to the session
   |             -------- borrow of `session` occurs here
15 |
16 |     drop(session); // free the session...
   |          ^^^^^^^ move out of `session` occurs here
17 |
18 |     println!("user={} is_admin={}", r.name, r.is_admin); // ...then use it: rejected at compile time
   |                                     ------ borrow later used here
   |
note: if `Session` implemented `Clone`, you could clone the value
  --> /content/bench_project/bench/safety/rust/use_after_free.rs:7:1
   |
 7 | struct Session {
   | ^^^^^^^^^^^^^^ consider implementing `Clone` for this type
...
14 |     let r = &session; // keep a reference to the session
   |              ------- you could clone this value

error: aborting due to 1 previous error

For more information about this error, try `rustc --explain E0505`.
```

### Rust: out_of_bounds
exit code 101
```
before: is_admin = 0
thread 'main' (3559) panicked at /content/bench_project/bench/safety/rust/out_of_bounds.rs:14:9:
index out of bounds: the len is 8 but the index is 8
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

### Rust: data_race
Did not compile:
```
error[E0499]: cannot borrow `counter` as mutable more than once at a time
  --> /content/bench_project/bench/safety/rust/data_race.rs:13:21
   |
11 |       thread::scope(|s| {
   |                      - has type `&'1 Scope<'1, '_>`
12 |           for _ in 0..4 {
13 |               s.spawn(|| {
   |               -       ^^ `counter` was mutably borrowed here in the previous iteration of the loop
   |  _____________|
   | |
14 | |                 for _ in 0..100_000 {
15 | |                     counter += 1;
   | |                     ------- borrows occur due to use of `counter` in closure
16 | |                 }
17 | |             });
   | |______________- argument requires that `counter` is borrowed for `'1`
   |
note: requirement that the value outlives `'1` introduced here
  --> /rustc/20ddd01716a87c0fcf06ae4752d85a4abc15bcdf/library/std/src/thread/scoped.rs:203:34

error: aborting due to 1 previous error

For more information about this error, try `rustc --explain E0499`.
```

### Rust: data_race_fixed
exit code 0
```
counter = 400000 (expected 400000)
```

### Rust: leak
exit code 0
```
1) normal case: C goes out of scope
  freed C
2) a reference cycle: A -> B -> A
  A has 2 owners, B has 2 owners
  -> nothing was freed: A and B are leaked, in safe Rust
3) leaking on purpose is even a standard-library function:
  Box::leak -> 10 MB will never be freed
```

### Rust: unwrap_panic
exit code 101
```
graceful: rejected new file (300 features exceeds the limit of 200); keeping the last good config
unwrap: loading the same file with .unwrap() ...
thread 'main' (3620) panicked at /content/bench_project/bench/safety/rust/unwrap_panic.rs:30:44:
called `Result::unwrap()` on an `Err` value: "300 features exceeds the limit of 200"
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

### Rust: deadlock
exit code 2
```
3 seconds later: both threads are still stuck -> DEADLOCK (and it compiled cleanly)
```

### Go: out_of_bounds
exit code 2
```
before: is_admin = 0
panic: runtime error: index out of range [8] with length 8

goroutine 1 [running]:
main.main()
	/content/bench_project/bench/safety/go/out_of_bounds.go:14 +0x145
```

### Go: race
exit code 0
```
counter = 290102 (expected 400000)
```

### Go: race with -race detector
exit code 66
```
counter = 345750 (expected 400000)
==================
WARNING: DATA RACE
Read at 0x00c000018168 by goroutine 10:
  main.main.func1()
      /content/bench_project/bench/safety/go/race.go:19 +0x99

Previous write at 0x00c000018168 by goroutine 8:
  main.main.func1()
      /content/bench_project/bench/safety/go/race.go:19 +0xab

Goroutine 10 (running) created at:
  main.main()
      /content/bench_project/bench/safety/go/race.go:16 +0x78

Goroutine 8 (running) created at:
  main.main()
      /content/bench_project/bench/safety/go/race.go:16 +0x78
==================
==================
WARNING: DATA RACE
Write at 0x00c000018168 by goroutine 10:
  main.main.func1()
      /content/bench_project/bench/safety/go/race.go:19 +0xab

Previous write at 0x00c000018168 by goroutine 8:
  main.main.func1()
      /content/bench_project/bench/safety/go/race.go:19 +0xab

Goroutine 10 (running) created at:
  main.main()
      /content/bench_project/bench/safety/go/race.go:16 +0x78

Goroutine 8 (running) created at:
  main.main()
      /content/bench_project/bench/safety/go/race.go:16 +0x78
==================
Found 2 data race(s)
```

### Python: out_of_bounds
exit code 1
```
before: is_admin = 0
Traceback (most recent call last):
  File "/content/bench_project/bench/safety/python/out_of_bounds.py", line 12, in <module>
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
{"bench": "race", "lang": "python", "gil": false, "counter": 211799, "expected": 1600000, "lost_updates": 1388201}
```

### Python free-threaded + PYTHON_GIL=1: race_condition
exit code 0
```
{"bench": "race", "lang": "python", "gil": true, "counter": 1600000, "expected": 1600000, "lost_updates": 0}
```

