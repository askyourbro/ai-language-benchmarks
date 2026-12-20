"""Turn results/results.json into video-ready charts (1920x1080 PNG, dark theme).

usage: python make_charts.py [results_dir]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
OUT = os.path.join(RES, "charts")
COLORS = {"python": "#4B8BBE", "numpy": "#8E7CC3", "rust": "#DE6B48", "go": "#29BEB0",
          "c": "#A8B9CC", "mojo": "#FF7F2A", "triton": "#76B900", "other": "#9AA0A6"}

plt.rcParams.update({"figure.facecolor": "#0f1115", "axes.facecolor": "#0f1115", "axes.edgecolor": "#444",
                     "text.color": "#e8e8e8", "axes.labelcolor": "#e8e8e8", "xtick.color": "#cfcfcf",
                     "ytick.color": "#cfcfcf", "font.size": 20, "axes.titlesize": 30, "axes.titleweight": "bold"})


def color_for(label):
    low = label.lower()
    for key in ("numpy", "triton", "torch.compile", "mojo", "rust", "go", "python", "c "):
        if key in low or low == key.strip():
            return COLORS.get(key.strip().replace("torch.compile", "triton"), COLORS["other"])
    return COLORS["c"] if low.startswith("c") else COLORS["other"]


def barh(labels, values, title, xlabel, fname, log=False, fmt="{:.3g}"):
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    y = range(len(labels))
    ax.barh(list(y), values, color=[color_for(l) for l in labels], height=0.62)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    if log:
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_title(title, pad=24)
    ax.set_xlabel(xlabel)
    for i, v in enumerate(values):
        ax.text(v * (1.08 if log else 1.01) if v > 0 else 0, i, " " + fmt.format(v), va="center", fontsize=18)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, fname))
    plt.close(fig)
    print("wrote", fname)


def main():
    with open(os.path.join(RES, "results.json"), encoding="utf-8") as f:
        r = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    titles = {"collatz": "Pure CPU loop (Collatz, N = 1M): seconds, lower is better",
              "wordfreq": "Word count, 5M words: seconds, lower is better",
              "matmul": "Matrix multiply 400x400: seconds, lower is better"}
    for bench, title in titles.items():
        rows = sorted([x for x in r["speed"] if x["bench"] == bench], key=lambda x: -x["seconds"])
        if rows:
            barh([x["impl"] for x in rows], [x["seconds"] for x in rows], title, "seconds (log scale)",
                 f"speed_{bench}.png", log=True)
    if r["memory"]:
        rows = r["memory"]
        barh([x["impl"] for x in rows], [x["mb"] for x in rows], "RAM for 10 million integers (MB)", "MB",
             "memory.png", fmt="{:.0f} MB")
    if r["startup"]:
        rows = r["startup"]
        barh([x["impl"] for x in rows], [x["ms"] for x in rows], "Hello world: start-up time (ms)", "milliseconds",
             "startup.png", fmt="{:.1f} ms")
    if r["concurrency"]:
        rows = r["concurrency"]
        barh([f"{x['group']} - {x['mode']}" for x in rows], [x["seconds"] for x in rows],
             "Count primes below 2M: seconds, lower is better", "seconds (log scale)", "concurrency.png", log=True)
    if r["tokenizer"]:
        rows = r["tokenizer"]
        barh([x["impl"] for x in rows], [x["mb_per_s"] for x in rows], "Tokenizing a novel: MB per second",
             "MB/s (log scale)", "tokenizer.png", log=True, fmt="{:.2f} MB/s")
    if r["pyo3"]:
        rows = [x for x in r["pyo3"] if x["bench"] == "pyo3_collatz"]
        barh([x["impl"] for x in rows], [x["seconds"] for x in rows], "Same Python program, hot loop moved to Rust",
             "seconds (log scale)", "pyo3.png", log=True)
    fusion = [x for x in r["gpu"] if x.get("bench") == "gpu_fusion" and "seconds" in x]
    if fusion:
        barh([x["impl"] for x in fusion], [x["seconds"] * 1000 for x in fusion],
             "GPU: y = relu(sin(2x+1)*x) on 16M numbers (ms)", "milliseconds", "gpu_fusion.png", fmt="{:.2f} ms")
    mm = [x for x in r["gpu"] if x.get("bench") == "gpu_matmul"]
    if mm:
        barh([x["impl"] for x in mm], [x["tflops"] for x in mm], "Matrix multiply 4096x4096: TFLOPS, higher is better",
             "TFLOPS", "gpu_matmul.png", fmt="{:.2f}")


if __name__ == "__main__":
    main()
