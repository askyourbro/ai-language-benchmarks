// DEMO: a Cloudflare-style crash (18 Nov 2025 outage, simplified).
//
// A config file of "features" has a hard limit. A database change made the query
// return every row twice, so the file doubled past the limit. The loader returned
// an error correctly, but the caller used `.unwrap()`, which turns an error into a
// crash (a "panic"). Rust is memory-safe; it does not protect you from this.

const MAX_FEATURES: usize = 200;

fn load_features(rows: &[String]) -> Result<Vec<String>, String> {
    if rows.len() > MAX_FEATURES {
        return Err(format!("{} features exceeds the limit of {}", rows.len(), MAX_FEATURES));
    }
    Ok(rows.to_vec())
}

fn main() {
    let normal: Vec<String> = (0..150).map(|i| format!("feature_{i}")).collect();
    let mut doubled = normal.clone();
    doubled.extend(normal.clone()); // duplicated rows -> 300 features

    // Good: handle the error, keep running with the last good config
    match load_features(&doubled) {
        Ok(f) => println!("loaded {} features", f.len()),
        Err(e) => println!("graceful: rejected new file ({e}); keeping the last good config"),
    }

    // Bad: what one line of production code did
    println!("unwrap: loading the same file with .unwrap() ...");
    let features = load_features(&doubled).unwrap(); // panics -> process dies
    println!("never printed: {}", features.len());
}
