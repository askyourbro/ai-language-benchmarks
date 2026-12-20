"""Build and run every benchmark and demo; save results/results.json + results/summary.md.

Made for Linux (Google Colab), where Rust, Go, C, Mojo and Triton can all run.
On Windows it runs only the parts it can (Python, PyTorch) and skips the rest.

usage:
  python3 run_all.py --py PYTHON [--pyft FREE_THREADED_PYTHON] [--gpu-py PYTHON] [--quick]
"""
import argparse
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(ROOT, "bench")
BUILD = os.path.join(ROOT, "build")
RESULTS = os.path.join(ROOT, "results")
EXE = ".exe" if os.name == "nt" else ""
ANSI = re.compile(r"\x1b\[[0-9;]*m")
IS_LINUX = sys.platform.startswith("linux")


def run(cmd, timeout=900, env=None, cwd=None):
    """Run a command; return (exit_code, stdout, stderr, wall_seconds)."""
    full_env = dict(os.environ, **(env or {}))
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=full_env,
                           cwd=cwd, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout, ANSI.sub("", p.stderr), time.perf_counter() - t0
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        return -999, out, "TIMEOUT", time.perf_counter() - t0
    except FileNotFoundError as e:
        return -998, "", str(e), 0.0


def json_lines(text):
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return rows


def first_line(cmd):
    code, out, err, _ = run(cmd, timeout=60)
    text = (out or err).strip().splitlines()
    return text[0] if code == 0 and text else None


class Suite:
    def __init__(self, args):
        self.args = args
        self.repeats = 1 if args.quick else args.repeats
        self.res = {"machine": {}, "toolchains": {}, "compile_seconds": [], "speed": [],
                    "memory": [], "startup": [], "safety": [], "concurrency": [], "pyo3": [],
                    "tokenizer": [], "gpu": [], "errors": []}
        self.bins = {}  # (program, lang) -> path
        os.makedirs(BUILD, exist_ok=True)
        os.makedirs(RESULTS, exist_ok=True)

    def log(self, msg):
        print(msg, flush=True)

    # ---------------------------------------------------------------- setup
    def machine_info(self):
        cpu = platform.processor() or platform.machine()
        if IS_LINUX:
            try:
                with open("/proc/cpuinfo") as f:
                    for line in f:
                        if line.startswith("model name"):
                            cpu = line.split(":", 1)[1].strip()
                            break
            except OSError:
                pass
        self.res["machine"] = {"os": platform.platform(), "cpu": cpu, "logical_cpus": os.cpu_count()}
        py = self.args.py
        tc = {
            "python": first_line([py, "-c", "import sys; print(sys.version.split()[0])"]),
            "python_free_threaded": first_line([self.args.pyft, "-c", "import sys; print(sys.version.split()[0])"])
            if self.args.pyft else None,
            "rustc": first_line(["rustc", "--version"]) if shutil.which("rustc") else None,
            "go": first_line(["go", "version"]) if shutil.which("go") else None,
            "gcc": first_line(["gcc", "--version"]) if shutil.which("gcc") else None,
            "mojo": first_line(["mojo", "--version"]) if shutil.which("mojo") else None,
        }
        self.res["toolchains"] = tc
        self.log(json.dumps(self.res["machine"], indent=1))
        self.log(json.dumps(tc, indent=1))

    def build(self):
        tc = self.res["toolchains"]
        jobs = []
        progs = {
            "speed": ["collatz", "wordfreq", "matmul"],
            "memory": ["mem"],
            "startup": ["hello"],
            "concurrency": ["primes"],
        }
        for folder, names in progs.items():
            for name in names:
                base = os.path.join(BENCH, folder, name)
                if tc["rustc"] and os.path.exists(base + ".rs"):
                    jobs.append((name, "rust", ["rustc", "-C", "opt-level=3", "-o", None, base + ".rs"]))
                if tc["go"] and os.path.exists(base + ".go"):
                    jobs.append((name, "go", ["go", "build", "-o", None, base + ".go"]))
                if tc["gcc"] and os.path.exists(base + ".c"):
                    jobs.append((name, "c", ["gcc", "-O3", "-o", None, base + ".c"]))
                if tc["mojo"] and os.path.exists(base + ".mojo"):
                    jobs.append((name, "mojo", ["mojo", "build", base + ".mojo", "-o", None]))
        for name, lang, cmd in jobs:
            out = os.path.join(BUILD, f"{name}_{lang}{EXE}")
            cmd = [out if c is None else c for c in cmd]
            code, _, err, secs = run(cmd, timeout=600)
            if code == 0:
                self.bins[(name, lang)] = out
                self.res["compile_seconds"].append({"program": name, "lang": lang, "seconds": secs,
                                                    "binary_bytes": os.path.getsize(out)})
                self.log(f"  built {name} [{lang}] in {secs:.1f}s")
            else:
                self.res["errors"].append({"step": f"build {name} [{lang}]", "stderr": err[-3000:]})
                self.log(f"  BUILD FAILED {name} [{lang}]:\n{err[-1500:]}")

    # ---------------------------------------------------------------- helpers
    def timed_runs(self, label, cmd, env=None, repeats=None, key="seconds"):
        """Run a benchmark program several times; keep the median of its own timing."""
        rows = []
        for _ in range(repeats or self.repeats):
            code, out, err, _ = run(cmd, env=env)
            got = json_lines(out)
            if code != 0 or not got:
                self.res["errors"].append({"step": label, "code": code, "stderr": err[-2000:]})
                self.log(f"  FAILED {label}: {err[-500:]}")
                return None
            rows.append(got[-1])
        row = dict(rows[0])
        row[key] = statistics.median(r[key] for r in rows)
        row["impl"] = label
        row["runs"] = [r[key] for r in rows]
        self.log(f"  {label:<38} {row[key]:>10.4f} s   answer={row.get('answer')}")
        return row

    def py_impls(self):
        impls = [("Python " + (self.res["toolchains"]["python"] or ""), self.args.py, {})]
        return impls

    # ---------------------------------------------------------------- speed
    def speed(self):
        a = self.args
        sp = os.path.join(BENCH, "speed")
        corpus = self.corpus = os.path.join(BUILD, f"corpus_{a.words}.txt")
        if not os.path.exists(corpus):
            run([a.py, os.path.join(sp, "gen_corpus.py"), corpus, str(a.words)])
        n_collatz, n_matmul = a.collatz_n, a.matmul_n

        groups = {
            "collatz": [("Python", [a.py, os.path.join(sp, "collatz.py"), str(n_collatz)])],
            "wordfreq": [("Python (Counter, C-accelerated)", [a.py, os.path.join(sp, "wordfreq.py"), corpus, "counter"]),
                         ("Python (plain loop)", [a.py, os.path.join(sp, "wordfreq.py"), corpus, "loop"])],
            "matmul": [("Python (pure loops)", [a.py, os.path.join(sp, "matmul.py"), str(n_matmul), "pure"]),
                       ("Python + NumPy (BLAS)", [a.py, os.path.join(sp, "matmul.py"), str(n_matmul), "numpy"])],
        }
        names = {"rust": "Rust", "go": "Go", "c": "C", "mojo": "Mojo"}
        for lang, pretty in names.items():
            if ("collatz", lang) in self.bins:
                groups["collatz"].append((pretty, [self.bins[("collatz", lang)], str(n_collatz)]))
            if ("wordfreq", lang) in self.bins:
                if lang == "rust":
                    groups["wordfreq"].append(("Rust (default SipHash)", [self.bins[("wordfreq", lang)], corpus, "std"]))
                    groups["wordfreq"].append(("Rust (FxHash)", [self.bins[("wordfreq", lang)], corpus, "fx"]))
                else:
                    groups["wordfreq"].append((pretty, [self.bins[("wordfreq", lang)], corpus]))
            if ("matmul", lang) in self.bins:
                groups["matmul"].append((pretty + " (naive loops)", [self.bins[("matmul", lang)], str(n_matmul)]))

        for bench, impls in groups.items():
            self.log(f"\n[speed] {bench}")
            rows = [r for r in (self.timed_runs(label, cmd) for label, cmd in impls) if r]
            answers = {r["answer"] for r in rows}
            if bench == "matmul":  # BLAS sums in a different order: compare rounded
                answers = {f"{float(x):.1f}" for x in answers}
            base = next((r["seconds"] for r in rows if r["impl"].startswith("Python")), None)
            for r in rows:
                r["bench"] = bench
                r["speedup_vs_python"] = base / r["seconds"] if base else None
                r["answers_agree"] = len(answers) == 1
            if len(answers) != 1:
                self.log(f"  WARNING: answers differ: {answers}")
            self.res["speed"].extend(rows)

    # ---------------------------------------------------------------- memory
    def memory(self):
        self.log("\n[memory] 10 million 64-bit integers")
        mp = os.path.join(BENCH, "memory", "mem.py")
        cmds = [(f"Python list", [self.args.py, mp, "10000000", "list"]),
                (f"Python array('q')", [self.args.py, mp, "10000000", "array"]),
                (f"Python + NumPy", [self.args.py, mp, "10000000", "numpy"])]
        if IS_LINUX:
            for lang, pretty in (("rust", "Rust Vec<i64>"), ("go", "Go []int64"), ("c", "C array")):
                if ("mem", lang) in self.bins:
                    cmds.append((pretty, [self.bins[("mem", lang)], "10000000"]))
        for label, cmd in cmds:
            code, out, err, _ = run(cmd)
            got = json_lines(out)
            if code == 0 and got:
                row = got[-1]
                row["impl"] = label
                self.res["memory"].append(row)
                self.log(f"  {label:<22} {row['mb']:>8.1f} MB  ({row['bytes_per_item']:.1f} bytes/number)")
            else:
                self.res["errors"].append({"step": f"memory {label}", "stderr": err[-1500:]})

    # ---------------------------------------------------------------- startup
    def startup(self):
        self.log("\n[startup] hello world, median of 20 runs")
        cmds = [("Python", [self.args.py, os.path.join(BENCH, "startup", "hello.py")])]
        for lang, pretty in (("rust", "Rust"), ("go", "Go"), ("c", "C"), ("mojo", "Mojo")):
            if ("hello", lang) in self.bins:
                cmds.append((pretty, [self.bins[("hello", lang)]]))
        for label, cmd in cmds:
            times = []
            for _ in range(20):
                code, _, err, secs = run(cmd)
                if code != 0:
                    break
                times.append(secs)
            if times:
                size = os.path.getsize(cmd[0]) if label != "Python" else None
                self.res["startup"].append({"impl": label, "ms": statistics.median(times) * 1000,
                                            "binary_bytes": size})
                self.log(f"  {label:<8} {statistics.median(times) * 1000:8.1f} ms"
                         + (f"   binary {size / 1e6:.2f} MB" if size else ""))

    # ---------------------------------------------------------------- safety
    def safety_case(self, label, cmd, env=None, compile_cmd=None):
        rec = {"demo": label}
        if compile_cmd:
            code, out, err, _ = run(compile_cmd, timeout=300)
            rec["compiled"] = code == 0
            if code != 0:
                rec["compiler_output"] = err.strip()[-2500:]
                self.res["safety"].append(rec)
                self.log(f"  {label:<44} DID NOT COMPILE: "
                         + (re.search(r"error\[E\d+\][^\n]*", err) or re.search(r"error[^\n]*", err) or [err[:80]])[0])
                return
        code, out, err, secs = run(cmd, env=env, timeout=60)
        rec.update({"exit_code": code, "stdout": out.strip()[-2500:], "stderr": err.strip()[-2500:]})
        self.res["safety"].append(rec)
        last = (out.strip().splitlines() or [""])[-1]
        errline = next((l for l in err.splitlines() if re.search(r"panic|Error|ERROR|WARNING|error", l)), "")
        self.log(f"  {label:<44} exit={code}  {last[:90]}  {errline[:110]}")

    def safety(self):
        self.log("\n[safety] the same bugs in different languages")
        sd = os.path.join(BENCH, "safety")
        tc = self.res["toolchains"]
        if tc["gcc"] and IS_LINUX:
            for name in ("overflow", "use_after_free"):
                out = os.path.join(BUILD, f"safety_{name}_c")
                self.safety_case(f"C: {name} (-O0)", [out],
                                 compile_cmd=["gcc", "-O0", "-o", out, os.path.join(sd, "c", name + ".c")])
            out = os.path.join(BUILD, "safety_uaf_asan_c")
            self.safety_case("C: use_after_free + AddressSanitizer", [out],
                             compile_cmd=["gcc", "-O0", "-g", "-fsanitize=address", "-o", out,
                                          os.path.join(sd, "c", "use_after_free.c")])
        if tc["rustc"]:
            for name in ("use_after_free", "out_of_bounds", "data_race", "data_race_fixed", "leak",
                         "unwrap_panic", "deadlock"):
                out = os.path.join(BUILD, f"safety_{name}_rs{EXE}")
                self.safety_case(f"Rust: {name}", [out],
                                 compile_cmd=["rustc", "-C", "opt-level=3", "-o", out,
                                              os.path.join(sd, "rust", name + ".rs")])
        if tc["go"]:
            for name in ("out_of_bounds", "race"):
                out = os.path.join(BUILD, f"safety_{name}_go{EXE}")
                self.safety_case(f"Go: {name}", [out],
                                 compile_cmd=["go", "build", "-o", out, os.path.join(sd, "go", name + ".go")])
            if IS_LINUX:
                out = os.path.join(BUILD, "safety_race_detect_go")
                self.safety_case("Go: race with -race detector", [out],
                                 compile_cmd=["go", "build", "-race", "-o", out, os.path.join(sd, "go", "race.go")])
        py = self.args.py
        for name in ("out_of_bounds", "use_after_free", "race_condition"):
            self.safety_case(f"Python: {name}", [py, os.path.join(sd, "python", name + ".py")])
        if self.args.pyft:
            rc = os.path.join(sd, "python", "race_condition.py")
            self.safety_case("Python free-threaded: race_condition", [self.args.pyft, rc])
            self.safety_case("Python free-threaded + PYTHON_GIL=1: race_condition", [self.args.pyft, rc],
                             env={"PYTHON_GIL": "1"})

    # ---------------------------------------------------------------- concurrency
    def concurrency(self):
        n = str(self.args.primes_n)
        w = str(os.cpu_count() or 1)
        self.log(f"\n[concurrency] count primes below {n} on {w} logical CPUs")
        pp = os.path.join(BENCH, "concurrency", "primes.py")
        if self.args.pyft:
            # Same free-threaded interpreter, GIL switched on vs off: a like-for-like comparison.
            pys = [("Python 3.15t, GIL on", self.args.pyft, {"PYTHON_GIL": "1"}),
                   ("Python 3.15t, GIL off", self.args.pyft, {"PYTHON_GIL": "0"})]
        else:
            pys = [("Python (GIL)", self.args.py, {})]
        for label, py, env in pys:
            for mode in ("seq", "threads", "processes"):
                r = self.timed_runs(f"{label} {mode}", [py, pp, n, mode, w], env=env)
                if r:
                    r.update({"group": label, "mode": mode})
                    self.res["concurrency"].append(r)
        for lang, pretty in (("rust", "Rust"), ("go", "Go")):
            if ("primes", lang) in self.bins:
                for workers, mode in (("1", "seq"), (w, "threads")):
                    r = self.timed_runs(f"{pretty} {mode}", [self.bins[("primes", lang)], n, workers])
                    if r:
                        r.update({"group": pretty, "mode": mode})
                        self.res["concurrency"].append(r)

    # ---------------------------------------------------------------- AI-adjacent
    def pyo3(self):
        code, _, _, _ = run([self.args.py, "-c", "import fastcore"])
        if code != 0:
            self.log("\n[pyo3] skipped: fastcore (Rust extension) is not installed for --py")
            return
        self.log("\n[pyo3] pure Python vs Rust function called from Python")
        corpus = os.path.join(BUILD, f"corpus_{self.args.words}.txt")
        if not os.path.exists(corpus):
            run([self.args.py, os.path.join(BENCH, "speed", "gen_corpus.py"), corpus, str(self.args.words)])
        code, out, err, _ = run([self.args.py, os.path.join(BENCH, "python_plus_rust", "bench_pyo3.py"),
                                 str(self.args.collatz_n), corpus])
        rows = json_lines(out)
        self.res["pyo3"].extend(rows)
        for r in rows:
            self.log(f"  {r['bench']:<15} {r['impl']:<24} {r['seconds']:.4f} s")
        if code != 0:
            self.res["errors"].append({"step": "pyo3", "stderr": err[-2000:]})

    def tokenizer(self):
        self.log("\n[tokenizer] tiktoken (Rust core) vs pure-Python BPE")
        code, out, err, _ = run([self.args.py, os.path.join(BENCH, "ai", "tokenizer_bench.py")])
        rows = json_lines(out)
        self.res["tokenizer"].extend(rows)
        for r in rows:
            self.log(f"  {r['impl']:<24} {r['seconds']:.3f} s  {r['mb_per_s']:.2f} MB/s  identical={r['identical_output']}")
        if code != 0:
            self.res["errors"].append({"step": "tokenizer", "stderr": err[-2000:]})

    def gpu(self):
        self.log("\n[gpu] where AI time goes")
        code, out, err, _ = run([self.args.gpu_py, os.path.join(BENCH, "ai", "gpu_bench.py")], timeout=1800)
        rows = json_lines(out)
        self.res["gpu"].extend(rows)
        for r in rows:
            self.log("  " + json.dumps(r))
        if code != 0:
            self.res["errors"].append({"step": "gpu", "stderr": err[-2000:]})

    # ---------------------------------------------------------------- report
    def save(self):
        path = os.path.join(RESULTS, "results.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.res, f, indent=1)
        lines = ["# Benchmark results", "",
                 f"Machine: {self.res['machine'].get('cpu')} ({self.res['machine'].get('logical_cpus')} logical CPUs), "
                 f"{self.res['machine'].get('os')}", "",
                 "Toolchains: " + ", ".join(f"{k}: {v}" for k, v in self.res["toolchains"].items() if v), ""]
        for bench in ("collatz", "wordfreq", "matmul"):
            rows = [r for r in self.res["speed"] if r["bench"] == bench]
            if rows:
                lines += [f"## Speed: {bench}", "", "| implementation | median seconds | x faster than first Python row |",
                          "|---|---|---|"]
                for r in sorted(rows, key=lambda r: r["seconds"]):
                    sp = r.get("speedup_vs_python")
                    lines.append(f"| {r['impl']} | {r['seconds']:.4f} | {sp:.1f}x |" if sp else
                                 f"| {r['impl']} | {r['seconds']:.4f} | |")
                lines.append("")
        if self.res["memory"]:
            lines += ["## Memory: 10 million integers", "", "| implementation | MB | bytes per number |", "|---|---|---|"]
            lines += [f"| {r['impl']} | {r['mb']:.1f} | {r['bytes_per_item']:.1f} |" for r in self.res["memory"]]
            lines.append("")
        if self.res["startup"]:
            lines += ["## Startup (hello world)", "", "| implementation | ms | binary MB |", "|---|---|---|"]
            lines += [f"| {r['impl']} | {r['ms']:.1f} | {r['binary_bytes'] / 1e6:.2f} |" if r["binary_bytes"]
                      else f"| {r['impl']} | {r['ms']:.1f} | (interpreter) |" for r in self.res["startup"]]
            lines.append("")
        if self.res["compile_seconds"]:
            lines += ["## Compile time", "", "| program | language | seconds |", "|---|---|---|"]
            lines += [f"| {r['program']} | {r['lang']} | {r['seconds']:.2f} |" for r in self.res["compile_seconds"]]
            lines.append("")
        if self.res["concurrency"]:
            lines += ["## Concurrency: count primes", "", "| implementation | mode | seconds |", "|---|---|---|"]
            lines += [f"| {r['group']} | {r['mode']} | {r['seconds']:.3f} |" for r in self.res["concurrency"]]
            lines.append("")
        for key in ("pyo3", "tokenizer", "gpu"):
            if self.res[key]:
                lines += [f"## {key}", ""] + ["- " + json.dumps(r) for r in self.res[key]] + [""]
        if self.res["safety"]:
            lines += ["## Safety demos", ""]
            for r in self.res["safety"]:
                lines.append(f"### {r['demo']}")
                if r.get("compiled") is False:
                    lines += ["Did not compile:", "```", r["compiler_output"][:1500], "```"]
                else:
                    lines += [f"exit code {r['exit_code']}", "```", (r["stdout"] + "\n" + r["stderr"]).strip()[:1500], "```"]
                lines.append("")
        if self.res["errors"]:
            lines += ["## Errors", ""] + [f"- {e['step']}: `{str(e.get('stderr', ''))[:300]}`" for e in self.res["errors"]]
        with open(os.path.join(RESULTS, "summary.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        self.log(f"\nsaved {path} and results/summary.md")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--py", default=sys.executable, help="Python (normal, GIL build) for the Python benchmarks")
    p.add_argument("--pyft", default=None, help="free-threaded Python (e.g. python3.15t)")
    p.add_argument("--gpu-py", default=sys.executable, help="Python with torch (+ triton) for the GPU benchmark")
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--quick", action="store_true", help="1 run each, smaller sizes")
    p.add_argument("--only", default="speed,memory,startup,safety,concurrency,pyo3,tokenizer,gpu")
    p.add_argument("--results-dir", default=RESULTS)
    args = p.parse_args()
    globals()["RESULTS"] = os.path.abspath(args.results_dir)
    args.collatz_n = 300_000 if args.quick else 1_000_000
    args.matmul_n = 200 if args.quick else 400
    args.words = 1_000_000 if args.quick else 5_000_000
    args.primes_n = 500_000 if args.quick else 2_000_000

    s = Suite(args)
    s.machine_info()
    s.log("\n[build]")
    s.build()
    for step in args.only.split(","):
        try:
            getattr(s, step.strip())()
        except Exception as e:  # keep going: one broken step must not lose the rest
            s.res["errors"].append({"step": step, "stderr": repr(e)})
            s.log(f"  STEP {step} crashed: {e!r}")
        s.save()


if __name__ == "__main__":
    main()
