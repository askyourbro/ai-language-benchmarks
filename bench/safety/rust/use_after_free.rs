// DEMO (does NOT compile, on purpose): the same use-after-free, written in Rust.
//
// `drop(session)` frees the session while `r` still points into it.
// The borrow checker refuses to build the program: error[E0505].
// The bug never reaches a user.

struct Session {
    name: String,
    is_admin: bool,
}

fn main() {
    let session = Session { name: String::from("guest"), is_admin: false };
    let r = &session; // keep a reference to the session

    drop(session); // free the session...

    println!("user={} is_admin={}", r.name, r.is_admin); // ...then use it: rejected at compile time
}
