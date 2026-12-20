// Word frequency count: same task as wordfreq.py.
//
// variants:
//   std  idiomatic Rust: HashMap with the default hasher (SipHash, built to resist
//        hash-flooding attacks, so it is safe but not the fastest)
//   fx   same code with a tiny, fast non-cryptographic hasher (FxHash, used inside rustc)
use std::collections::HashMap;
use std::hash::{BuildHasher, BuildHasherDefault, Hasher};
use std::time::Instant;

#[derive(Default)]
struct FxHasher {
    hash: u64,
}

impl Hasher for FxHasher {
    fn write(&mut self, bytes: &[u8]) {
        for &b in bytes {
            self.hash = (self.hash.rotate_left(5) ^ b as u64).wrapping_mul(0x517c_c1b7_2722_0a95);
        }
    }
    fn finish(&self) -> u64 {
        self.hash
    }
}

fn count<S: BuildHasher + Default>(text: &str) -> HashMap<&str, usize, S> {
    let mut counts: HashMap<&str, usize, S> = HashMap::default();
    for word in text.split_ascii_whitespace() {
        *counts.entry(word).or_insert(0) += 1;
    }
    counts
}

fn top<S>(counts: &HashMap<&str, usize, S>) -> (String, usize, usize) {
    let mut best: (&str, usize) = ("", 0);
    for (&w, &c) in counts {
        if c > best.1 || (c == best.1 && w < best.0) {
            best = (w, c);
        }
    }
    (best.0.to_string(), best.1, counts.len())
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let path = args.get(1).map(String::as_str).unwrap_or("corpus.txt");
    let variant = args.get(2).map(String::as_str).unwrap_or("std");
    let t0 = Instant::now();
    let text = std::fs::read_to_string(path).expect("cannot read corpus");
    let (word, n, unique) = if variant == "fx" {
        top(&count::<BuildHasherDefault<FxHasher>>(&text))
    } else {
        top(&count::<std::collections::hash_map::RandomState>(&text))
    };
    let dt = t0.elapsed().as_secs_f64();
    println!(
        "{{\"bench\": \"wordfreq\", \"lang\": \"rust\", \"variant\": \"{variant}\", \"answer\": \"{word}:{n}:{unique}\", \"seconds\": {dt:.6}}}"
    );
}
