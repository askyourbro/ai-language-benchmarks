// How much RAM do 10 million 64-bit integers take in a Rust Vec<i64>? (Linux: reads /proc)
fn rss_kb() -> Option<u64> {
    let status = std::fs::read_to_string("/proc/self/status").ok()?;
    let line = status.lines().find(|l| l.starts_with("VmRSS:"))?;
    line.split_whitespace().nth(1)?.parse().ok()
}

fn main() {
    let n: i64 = std::env::args()
        .nth(1)
        .map(|s| s.parse().expect("N must be a number"))
        .unwrap_or(10_000_000);
    let before = rss_kb().unwrap_or(0);
    let data: Vec<i64> = (0..n).collect();
    let after = rss_kb().unwrap_or(0);
    std::hint::black_box(&data);
    let used = (after - before) as f64 * 1024.0;
    println!(
        "{{\"bench\": \"memory\", \"lang\": \"rust\", \"variant\": \"vec\", \"n\": {n}, \"mb\": {:.2}, \"bytes_per_item\": {:.2}, \"answer\": \"{}\"}}",
        used / 1048576.0,
        used / n as f64,
        data.len()
    );
}
