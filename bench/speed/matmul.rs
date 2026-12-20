// Naive matrix multiplication: same triple loop and same data as matmul.py.
use std::time::Instant;

fn main() {
    let n: usize = std::env::args()
        .nth(1)
        .map(|s| s.parse().expect("N must be a number"))
        .unwrap_or(400);
    let mut a = vec![0.0f64; n * n];
    let mut b = vec![0.0f64; n * n];
    for i in 0..n {
        for j in 0..n {
            a[i * n + j] = ((i + j) % 10) as f64 / 10.0;
            b[i * n + j] = ((3 * i + j) % 10) as f64 / 10.0;
        }
    }
    let t0 = Instant::now();
    let mut c = vec![0.0f64; n * n];
    for i in 0..n {
        for j in 0..n {
            let mut s = 0.0;
            for k in 0..n {
                s += a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = s;
        }
    }
    let dt = t0.elapsed().as_secs_f64();
    let mut total = 0.0;
    for i in 0..n {
        let mut row_sum = 0.0;
        for j in 0..n {
            row_sum += c[i * n + j];
        }
        total += row_sum;
    }
    let gflops = 2.0 * (n as f64).powi(3) / dt / 1e9;
    println!(
        "{{\"bench\": \"matmul\", \"lang\": \"rust\", \"variant\": \"naive\", \"n\": {n}, \"answer\": \"{total:.4}\", \"seconds\": {dt:.6}, \"gflops\": {gflops:.4}}}"
    );
}
