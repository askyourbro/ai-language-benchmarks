// DEMO: a data race in Go. It compiles fine and silently loses updates.
// Go's answer is a runtime tool: `go run -race race.go` reports "WARNING: DATA RACE".
// Compare with Rust's data_race.rs, which refuses to compile.
package main

import (
	"fmt"
	"sync"
)

func main() {
	counter := 0
	var wg sync.WaitGroup
	for t := 0; t < 4; t++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := 0; i < 100_000; i++ {
				counter++ // unsynchronized read-modify-write
			}
		}()
	}
	wg.Wait()
	fmt.Printf("counter = %d (expected 400000)\n", counter)
}
