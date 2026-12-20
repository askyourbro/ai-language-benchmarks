// A Python module written in Rust with PyO3.
// Python code calls `fastcore.longest_collatz(...)` like any normal function;
// the loop runs as compiled Rust. This is how Polars, Pydantic v2, tokenizers,
// tiktoken, orjson and safetensors work.
use pyo3::prelude::*;
use std::collections::HashMap;

/// Longest Collatz chain below `limit` -> (start, steps). Same algorithm as collatz.py.
#[pyfunction]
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

/// Word frequencies -> (most common word, its count, number of unique words).
#[pyfunction]
fn word_freq(text: &str) -> (String, usize, usize) {
    let mut counts: HashMap<&str, usize> = HashMap::new();
    for word in text.split_ascii_whitespace() {
        *counts.entry(word).or_insert(0) += 1;
    }
    let mut best: (&str, usize) = ("", 0);
    for (&w, &c) in &counts {
        if c > best.1 || (c == best.1 && w < best.0) {
            best = (w, c);
        }
    }
    (best.0.to_string(), best.1, counts.len())
}

#[pymodule]
fn fastcore(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(longest_collatz, m)?)?;
    m.add_function(wrap_pyfunction!(word_freq, m)?)?;
    Ok(())
}
