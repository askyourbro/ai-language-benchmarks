// Longest Collatz chain below N: same algorithm as collatz.py.
use std::time::Instant;

fn longest_collatz(limit: u64) -> (u64, u64) {
    let (mut best_start, mut best_steps) = (1u64, 0u64);
    for start in 1..limit {
        let (mut x, mut steps) = (start, 0u64);
        while x != 1 {
            if x % 2 == 0 {
                x /= 2;
            } else {
                x = 3 * x + 1;
            }
            steps += 1;
        }
        if steps > best_steps {
            best_start = start;
            best_steps = steps;
        }
    }
    (best_start, best_steps)
}

fn main() {
    let n: u64 = std::env::args()
        .nth(1)
        .map(|s| s.parse().expect("N must be a number"))
        .unwrap_or(1_000_000);
    let t0 = Instant::now();
    let (start, steps) = longest_collatz(n);
    let dt = t0.elapsed().as_secs_f64();
    println!(
        "{{\"bench\": \"collatz\", \"lang\": \"rust\", \"n\": {n}, \"answer\": \"{start}:{steps}\", \"seconds\": {dt:.6}}}"
    );
}
