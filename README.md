# Which language for AI? Python vs Rust vs C vs Go vs Mojo

The code behind my video **["Python vs Rust vs Rattle: Which Language Should You Learn for AI? (I Ran the Code)"](https://www.youtube.com/watch?v=dVR0OxKwxLA)**.

The same programs written in Python, Rust, C, Go and Mojo, run on the same machine, with every
language checked to give the **same answer** before its speed is compared.

![Collatz benchmark](results/colab_t4/charts/speed_collatz.png)

## Run it yourself (free, about 20 minutes)

1. Open [Google Colab](https://colab.research.google.com) and upload
   [`colab/rust_vs_python_benchmarks.ipynb`](colab/rust_vs_python_benchmarks.ipynb).
2. `Runtime > Change runtime type > T4 GPU`.
3. `Runtime > Run all`.

The notebook installs Rust, Go, Mojo and Python 3.15, builds everything, runs each test
3 times (median), and downloads `results.zip` with all the numbers and charts.

## What I found (Google Colab, T4 GPU)

### 1. Plain loops: compiled languages are much faster
Collatz, 1,000,000 numbers ([`bench/speed/collatz.*`](bench/speed))

| Language | Seconds | vs Python |
|---|---|---|
| Rust | 0.18 | 71x faster |
| Go | 0.26 | 50x faster |
| C | 0.28 | 46x faster |
| Mojo | 0.50 | 26x faster |
| Python | 12.84 | 1x |

### 2. With libraries, the gap gets much smaller
Matrix multiplication ([`bench/speed/matmul.*`](bench/speed)):

| Implementation | Seconds |
|---|---|
| Python + NumPy (BLAS) | **0.0034** |
| C, naive loops | 0.093 |
| Rust, naive loops | 0.098 |
| Python, pure loops | 4.76 |

NumPy beats even naive Rust and C, because `A @ B` runs in optimized C / Fortran / assembly (BLAS).

Counting 5 million words ([`bench/speed/wordfreq.*`](bench/speed)):
Python `Counter` (written in C) 1.16 s vs Rust 0.28 s. Rust still wins, but only ~4x, not 70x.

### 3. AI runs on the GPU
4096 x 4096 matrix multiply ([`bench/ai/gpu_bench.py`](bench/ai/gpu_bench.py)), all called from Python:

| | Colab T4 | My laptop (RTX 3050) |
|---|---|---|
| NumPy on CPU | 1.15 s | 0.48 s |
| PyTorch on GPU (fp16) | 0.005 s | 0.009 s (**~55x faster**) |

### 4. Keep Python, move only the slow part to Rust
[`bench/python_plus_rust`](bench/python_plus_rust): a small Rust function called from Python with
[PyO3](https://pyo3.rs). Collatz: pure Python 12.9 s, Python + Rust 0.15 s.

### 5. Memory safety
[`bench/safety`](bench/safety): small demos of what each language does with the same bug.
- **C** ([`overflow.c`](bench/safety/c/overflow.c)): writing 9 bytes into an 8-byte name box silently
  flips the next variable, `is_admin`, from 0 to 1. No crash, no error.
- **Rust**: use-after-free and data races do **not compile**; out-of-bounds stops the program
  with a clear error. Leaks, deadlocks and `.unwrap()` crashes still compile: Rust does not check your logic.
- **Python / Go**: memory-safe; Go's `-race` flag finds data races at runtime.

Full numbers: [`results/colab_t4/summary.md`](results/colab_t4/summary.md) ·
laptop (Windows, RTX 3050, Python and GPU parts only): [`results/laptop_rtx3050/summary.md`](results/laptop_rtx3050/summary.md)

## Folder guide

| Folder | What it tests |
|---|---|
| `bench/speed` | Collatz (pure loop), word counting (strings + hash maps), matrix multiply |
| `bench/memory` | 10 million integers: Python list ~382 MB vs ~76 MB for NumPy / Rust / Go / C |
| `bench/startup` | Hello world: start-up time and binary size |
| `bench/safety` | Memory-safety demos in C, Rust, Go and Python |
| `bench/concurrency` | Counting primes with threads; Python's GIL vs free-threaded Python 3.15t |
| `bench/python_plus_rust` | A PyO3 Rust extension used from Python |
| `bench/ai` | tiktoken (Rust core) vs a pure-Python tokenizer; GPU matmul, PyTorch, `torch.compile`, Triton |

## Run it on your own Linux / macOS machine

You need Python 3, Rust (`rustup`), Go and GCC; Mojo is optional.

```bash
pip install -r requirements.txt
python run_all.py            # all tests -> results/results.json + results/summary.md
python run_all.py --quick    # one run each, smaller sizes
python make_charts.py        # charts -> results/charts/
```

Useful flags: `--only speed,memory`, `--repeats 5`, `--pyft python3.15t` (free-threaded Python),
`--gpu-py <python with torch>`. If you edit anything in `bench/`, rebuild the notebook with
`python colab/build_notebook.py`.

## Fairness rules

- Same algorithm, same input data, same machine, and the same answer checked across languages.
- Normal, idiomatic code for each language (for example Python's `Counter`, Rust's `HashMap`), plus a
  second variant where it matters (Python plain loop, Rust FxHash).
- Timing is measured inside each program, so start-up time is not counted (except in the start-up test).
- Optimized builds: `rustc -C opt-level=3`, `gcc -O3`, `go build`, `mojo build`.
  The C safety demos use `-O0` so the raw behaviour is visible.

Numbers will differ on your machine; the overall picture should not.

## Not in the tests

TypeScript and Anthropic's [Rattle](https://github.com/anthropics/rattle) appear in the video but are not
benchmarked here. Rattle is a research preview, too new for a fair speed test.

## More from Ask Your Bro

Tech, explained the way a friend would.

- YouTube: [@askyourbro](https://www.youtube.com/@askyourbro)
- Instagram: [ask.yourbro](https://www.instagram.com/ask.yourbro/)
- Facebook: [askyourbro.tech](https://www.facebook.com/askyourbro.tech)

## License

MIT: see [LICENSE](LICENSE).
