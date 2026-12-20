// DEMO (MYTH BUSTER): Rust compiles a deadlock without a single warning.
//
// Thread 1 locks A then waits for B. Thread 2 locks B then waits for A.
// Both wait forever. Rust prevents data races, not deadlocks (or logic bugs).
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Duration;

fn main() {
    let a = Arc::new(Mutex::new(0));
    let b = Arc::new(Mutex::new(0));

    let (a1, b1) = (Arc::clone(&a), Arc::clone(&b));
    thread::spawn(move || {
        let _ga = a1.lock().unwrap();
        thread::sleep(Duration::from_millis(100));
        let _gb = b1.lock().unwrap(); // waits for thread 2 forever
        println!("thread 1 finished");
    });

    let (a2, b2) = (Arc::clone(&a), Arc::clone(&b));
    thread::spawn(move || {
        let _gb = b2.lock().unwrap();
        thread::sleep(Duration::from_millis(100));
        let _ga = a2.lock().unwrap(); // waits for thread 1 forever
        println!("thread 2 finished");
    });

    thread::sleep(Duration::from_secs(3));
    println!("3 seconds later: both threads are still stuck -> DEADLOCK (and it compiled cleanly)");
    std::process::exit(2);
}
