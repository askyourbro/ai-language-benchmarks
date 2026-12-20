// DEMO (MYTH BUSTER): 100% safe Rust can still leak memory.
//
// Memory safety means: no use-after-free, no double free, no out-of-bounds writes,
// no data races. It does NOT mean "no memory leaks". This program compiles with
// zero errors and zero warnings, and still leaks.
use std::cell::RefCell;
use std::rc::Rc;

struct Node {
    name: &'static str,
    next: RefCell<Option<Rc<Node>>>,
}

impl Drop for Node {
    fn drop(&mut self) {
        println!("  freed {}", self.name);
    }
}

fn main() {
    println!("1) normal case: C goes out of scope");
    {
        let _c = Rc::new(Node { name: "C", next: RefCell::new(None) });
    } // prints "freed C"

    println!("2) a reference cycle: A -> B -> A");
    {
        let a = Rc::new(Node { name: "A", next: RefCell::new(None) });
        let b = Rc::new(Node { name: "B", next: RefCell::new(Some(Rc::clone(&a))) });
        *a.next.borrow_mut() = Some(Rc::clone(&b)); // close the cycle
        println!("  A has {} owners, B has {} owners", Rc::strong_count(&a), Rc::strong_count(&b));
    } // a and b go out of scope... but each still owns the other
    println!("  -> nothing was freed: A and B are leaked, in safe Rust");

    println!("3) leaking on purpose is even a standard-library function:");
    let leaked: &'static mut Vec<u8> = Box::leak(Box::new(vec![0u8; 10_000_000]));
    println!("  Box::leak -> {} MB will never be freed", leaked.len() / 1_000_000);
}
