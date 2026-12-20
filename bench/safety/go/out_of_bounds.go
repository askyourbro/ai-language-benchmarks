// DEMO: the same buffer overflow in Go. Go is memory-safe too: every slice
// access is bounds-checked at runtime, so the program panics instead of
// corrupting memory (like Rust and Python).
package main

import "fmt"

func main() {
	var name [8]byte
	isAdmin := 0
	attackerInput := []byte{'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 1}
	fmt.Println("before: is_admin =", isAdmin)
	for i := range attackerInput {
		name[i] = attackerInput[i] // i = 8 -> panic: index out of range
	}
	fmt.Println("after: is_admin =", isAdmin, name)
}
