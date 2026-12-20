// DEMO (does NOT compile, on purpose): a data race.
//
// Four threads add to the same counter with no lock. In C, C++ or Go this compiles
// and silently loses updates. Rust refuses to build it: error[E0499],
// "cannot borrow `counter` as mutable more than once at a time".
// See data_race_fixed.rs for the version that compiles.
use std::thread;

fn main() {
    let mut counter = 0u64;
    thread::scope(|s| {
        for _ in 0..4 {
            s.spawn(|| {
                for _ in 0..100_000 {
                    counter += 1;
                }
            });
        }
    });
    println!("counter = {counter}");
}
