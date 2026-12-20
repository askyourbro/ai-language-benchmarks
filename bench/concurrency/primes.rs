// Count primes below N by trial division, split across W threads (same chunks as primes.py).
// usage: primes N WORKERS
use std::sync::atomic::{AtomicUsize, Ordering};
use std::thread;
use std::time::Instant;

const CHUNKS: u64 = 64;

fn count_primes(lo: u64, hi: u64) -> u64 {
    let mut count = 0;
    for n in lo.max(2)..hi {
        if n < 4 {
            count += 1;
            continue;
        }
        if n % 2 == 0 {
            continue;
        }
        let (mut d, mut prime) = (3u64, true);
        while d * d <= n {
            if n % d == 0 {
                prime = false;
                break;
            }
            d += 2;
        }
        if prime {
            count += 1;
        }
    }
    count
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let n: u64 = args.get(1).map(|s| s.parse().unwrap()).unwrap_or(3_000_000);
    let default_workers = thread::available_parallelism().map(|p| p.get()).unwrap_or(1);
    let workers: usize = args.get(2).map(|s| s.parse().unwrap()).unwrap_or(default_workers);
    let step = (n + CHUNKS - 1) / CHUNKS;
    let chunks: Vec<(u64, u64)> = (0..n).step_by(step as usize).map(|i| (i, (i + step).min(n))).collect();

    let t0 = Instant::now();
    let next = AtomicUsize::new(0); // threads grab the next chunk, like a pool
    let total: u64 = thread::scope(|s| {
        let handles: Vec<_> = (0..workers)
            .map(|_| {
                s.spawn(|| {
                    let mut sum = 0;
                    loop {
                        let i = next.fetch_add(1, Ordering::Relaxed);
                        if i >= chunks.len() {
                            break sum;
                        }
                        sum += count_primes(chunks[i].0, chunks[i].1);
                    }
                })
            })
            .collect();
        handles.into_iter().map(|h| h.join().unwrap()).sum()
    });
    let dt = t0.elapsed().as_secs_f64();
    println!(
        "{{\"bench\": \"primes\", \"lang\": \"rust\", \"mode\": \"threads\", \"workers\": {workers}, \"n\": {n}, \"answer\": \"{total}\", \"seconds\": {dt:.6}}}"
    );
}
