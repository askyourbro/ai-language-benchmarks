// The fix the compiler pushes you towards: make the sharing explicit.
// An atomic counter (or a Mutex) -> always exactly 400000.
use std::sync::atomic::{AtomicU64, Ordering};
use std::thread;

fn main() {
    let counter = AtomicU64::new(0);
    thread::scope(|s| {
        for _ in 0..4 {
            s.spawn(|| {
                for _ in 0..100_000 {
                    counter.fetch_add(1, Ordering::Relaxed);
                }
            });
        }
    });
    println!("counter = {} (expected 400000)", counter.load(Ordering::Relaxed));
}
