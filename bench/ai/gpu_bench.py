"""Where does AI time actually go? (needs an NVIDIA GPU + PyTorch; Triton optional)

1. matmul      the core of every neural network: pure-Python speed vs NumPy (CPU BLAS)
               vs PyTorch on the GPU (cuBLAS). The language that *calls* it barely matters.
2. launch      many tiny GPU operations: the fixed cost of launching each kernel
               (overhead), vs one big operation.
3. fusion      y = relu(sin(2x + 1) * x) on 16M numbers:
                 eager PyTorch  -> 5 separate kernels, 5 trips through GPU memory
                 torch.compile  -> PyTorch writes ONE fused Triton kernel for you
                 Triton by hand -> ONE fused kernel, written in Python syntax
"""
import json
import time

import numpy as np
import torch


def emit(**row):
    print(json.dumps(row))


def gpu_time(fn, iters=50, warmup=5):
    for _ in range(warmup):
        fn()
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(iters):
        fn()
    torch.cuda.synchronize()
    return (time.perf_counter() - t0) / iters


def matmul_bench(n=4096):
    a = np.random.rand(n, n).astype(np.float32)
    b = np.random.rand(n, n).astype(np.float32)
    a[:512, :512] @ b[:512, :512]  # warm up the BLAS thread pool
    t0 = time.perf_counter()
    a @ b
    cpu_s = time.perf_counter() - t0
    emit(bench="gpu_matmul", impl="numpy CPU (BLAS)", n=n, seconds=cpu_s, tflops=2 * n**3 / cpu_s / 1e12)
    for dtype, name in ((torch.float32, "fp32"), (torch.float16, "fp16")):
        A = torch.from_numpy(a).to("cuda", dtype)
        B = torch.from_numpy(b).to("cuda", dtype)
        s = gpu_time(lambda: A @ B, iters=20)
        emit(bench="gpu_matmul", impl=f"pytorch GPU {name} (cuBLAS)", n=n, seconds=s, tflops=2 * n**3 / s / 1e12)


def launch_overhead_bench():
    tiny = torch.ones(1, device="cuda")
    big = torch.ones(16_000_000, device="cuda")
    t_tiny = gpu_time(lambda: tiny.add_(1), iters=2000, warmup=50)
    t_big = gpu_time(lambda: big.add_(1), iters=200, warmup=10)
    emit(bench="gpu_launch", impl="1 number per op", elements=1, seconds_per_op=t_tiny,
         ns_per_element=t_tiny * 1e9)
    emit(bench="gpu_launch", impl="16M numbers per op", elements=16_000_000, seconds_per_op=t_big,
         ns_per_element=t_big * 1e9 / 16_000_000)


def f(x):
    return torch.relu(torch.sin(x * 2 + 1) * x)


def fusion_bench(n=16_000_000):
    x = torch.randn(n, device="cuda")
    ref = f(x)
    gb = n * 4 * 2 / 1e9  # ideal traffic: read x once, write y once
    s = gpu_time(lambda: f(x))
    emit(bench="gpu_fusion", impl="eager PyTorch (5 kernels)", n=n, seconds=s, gb_per_s=gb / s)

    try:
        import triton
        import triton.language as tl
    except ImportError:
        emit(bench="gpu_fusion", impl="triton", skipped="triton not installed")
        return

    try:
        fc = torch.compile(f)
        fc(x)
        assert torch.allclose(fc(x), ref, atol=1e-5)
        s = gpu_time(lambda: fc(x))
        emit(bench="gpu_fusion", impl="torch.compile (1 fused Triton kernel)", n=n, seconds=s, gb_per_s=gb / s)
    except Exception as e:  # noqa: BLE001
        emit(bench="gpu_fusion", impl="torch.compile", skipped=repr(e)[:200])

    @triton.jit
    def fused_kernel(x_ptr, y_ptr, n_elements, BLOCK: tl.constexpr):
        pid = tl.program_id(axis=0)
        offsets = pid * BLOCK + tl.arange(0, BLOCK)
        mask = offsets < n_elements
        v = tl.load(x_ptr + offsets, mask=mask)
        y = tl.sin(v * 2.0 + 1.0) * v
        y = tl.maximum(y, 0.0)
        tl.store(y_ptr + offsets, y, mask=mask)

    y = torch.empty_like(x)
    grid = (triton.cdiv(n, 1024),)

    def run_triton():
        fused_kernel[grid](x, y, n, BLOCK=1024)

    run_triton()
    assert torch.allclose(y, ref, atol=1e-5)
    s = gpu_time(run_triton)
    emit(bench="gpu_fusion", impl="hand-written Triton kernel (Python syntax)", n=n, seconds=s, gb_per_s=gb / s)


if __name__ == "__main__":
    if not torch.cuda.is_available():
        emit(bench="gpu", skipped="no CUDA GPU")
    else:
        emit(bench="gpu_info", gpu=torch.cuda.get_device_name(0), torch=torch.__version__)
        matmul_bench()
        launch_overhead_bench()
        fusion_bench()
