// DEMO: the same buffer overflow, written in Rust.
//
// MYTH CHECK: Rust does NOT catch this at compile time. The index is only known
// while the program runs. Instead, every array access is bounds-checked at runtime:
// the program stops with a clear panic instead of silently corrupting memory.

fn main() {
    let mut name = [0u8; 8]; // 8-byte buffer
    let mut is_admin = 0;
    let attacker_input: Vec<u8> = vec![b'A', b'A', b'A', b'A', b'A', b'A', b'A', b'A', 1]; // 9 bytes

    println!("before: is_admin = {is_admin}");
    for i in 0..attacker_input.len() {
        name[i] = attacker_input[i]; // i = 8 -> panic: index out of bounds
    }
    is_admin += 0; // never reached
    println!("after:  is_admin = {is_admin} {name:?}");
}
