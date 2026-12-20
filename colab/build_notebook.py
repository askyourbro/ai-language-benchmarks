"""Pack the whole benchmark project into ONE self-contained Colab notebook.

usage: python colab/build_notebook.py   ->  colab/rust_vs_python_benchmarks.ipynb
Upload that .ipynb to https://colab.research.google.com, then Runtime > Run all.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "colab", "rust_vs_python_benchmarks.ipynb")
FILES = ["run_all.py", "make_charts.py"]
for folder, _, names in os.walk(os.path.join(ROOT, "bench")):
    for name in sorted(names):
        if name.endswith((".py", ".rs", ".go", ".c", ".mojo", ".toml")):
            FILES.append(os.path.relpath(os.path.join(folder, name), ROOT).replace(os.sep, "/"))


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip().splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip().splitlines(True)}


cells = [
    md("""
# Rust vs Python (+ Go, C, Mojo, Triton): reproducible benchmarks

**How to run:** `Runtime > Change runtime type > T4 GPU`, then `Runtime > Run all`.
Takes about 15-25 minutes. The last cell downloads `results.zip` with all numbers and charts.

Everything runs on this one Linux machine, so the comparison is fair. Every program
prints an answer, and the runner checks that all languages agree before comparing speed.
"""),
    code("""
!nvidia-smi --query-gpu=name,memory.total --format=csv || echo "no GPU (GPU part will be skipped)"
!lscpu | grep -E "Model name|^CPU\\(s\\)"
!cat /etc/os-release | grep PRETTY
"""),
    md("## 1. Install toolchains: Rust, Go (latest), Mojo, Python 3.15 + 3.15t (free-threaded)"),
    code("""
%%bash
set -e
# Rust (official installer)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal > /dev/null
# Go: latest official release
GOV=$(curl -s 'https://go.dev/dl/?mode=json' | python3 -c "import json,sys; print(json.load(sys.stdin)[0]['version'])")
curl -sSL "https://go.dev/dl/${GOV}.linux-amd64.tar.gz" | tar -C /usr/local -xz
# uv: fast Python installer -> Python 3.15 (normal) and 3.15t (free-threaded)
pip install -q uv
uv python install 3.15 3.15t
uv venv -q /content/py315 --python 3.15
uv venv -q /content/py315t --python 3.15t
uv pip install -q --python /content/py315/bin/python numpy psutil tiktoken maturin
uv pip install -q --python /content/py315t/bin/python psutil
# Mojo (Linux only; pip package)
pip install -q mojo || echo "mojo install failed: Mojo part will be skipped"
echo done
"""),
    code("""
import os
os.environ["PATH"] = os.path.expanduser("~/.cargo/bin") + ":/usr/local/go/bin:" + os.environ["PATH"]
!rustc --version; go version; gcc --version | head -1; mojo --version || true
!/content/py315/bin/python --version; /content/py315t/bin/python -c "import sys; print(sys.version, '| GIL enabled:', sys._is_gil_enabled())"
"""),
    md("## 2. Write the benchmark files (the same files as the project folder)"),
]
for rel in FILES:
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        src = f.read()
    assert "__EOF__" not in src, rel
    target = f"/content/bench_project/{rel}"
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                  "source": [f"%%bash\n# {rel}\nmkdir -p \"$(dirname '{target}')\"\ncat > '{target}' <<'__EOF__'\n",
                             *src.rstrip("\n").splitlines(True), "\n__EOF__\n"]})
cells += [
    md("## 3. Build the Rust extension for Python (PyO3 + maturin)"),
    code("""
%%bash
cd /content/bench_project/bench/python_plus_rust/fastcore
/content/py315/bin/maturin build --release -i /content/py315/bin/python -o dist 2>&1 | tail -5 \\
  && uv pip install -q --python /content/py315/bin/python dist/*.whl \\
  && /content/py315/bin/python -c "import fastcore; print('fastcore OK', fastcore.longest_collatz(10000))" \\
  || echo "PyO3 build failed: that part will be skipped"
"""),
    md("## 4. Run everything (about 10-20 minutes)"),
    code("""
%cd /content/bench_project
!python3 run_all.py --py /content/py315/bin/python --pyft /content/py315t/bin/python --gpu-py python3
"""),
    md("## 5. Charts + summary"),
    code("""
!python3 make_charts.py results
from IPython.display import Image, Markdown, display
import glob
display(Markdown(open("results/summary.md").read()))
for p in sorted(glob.glob("results/charts/*.png")):
    display(Image(p, width=900))
"""),
    md("## 6. Download the results (`results.zip`)"),
    code("""
!cd /content/bench_project && zip -qr /content/results.zip results
from google.colab import files
files.download("/content/results.zip")
"""),
]

nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"colab": {"provenance": [], "gpuType": "T4"}, "accelerator": "GPU",
                   "kernelspec": {"name": "python3", "display_name": "Python 3"},
                   "language_info": {"name": "python"}},
      "cells": cells}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)
print(f"wrote {OUT} with {len(FILES)} files")
