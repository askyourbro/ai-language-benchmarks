// Longest Collatz chain below N: same algorithm as collatz.py.
package main

import (
	"fmt"
	"os"
	"strconv"
	"time"
)

func longestCollatz(limit uint64) (uint64, uint64) {
	bestStart, bestSteps := uint64(1), uint64(0)
	for start := uint64(1); start < limit; start++ {
		x, steps := start, uint64(0)
		for x != 1 {
			if x%2 == 0 {
				x /= 2
			} else {
				x = 3*x + 1
			}
			steps++
		}
		if steps > bestSteps {
			bestStart, bestSteps = start, steps
		}
	}
	return bestStart, bestSteps
}

func main() {
	n := uint64(1_000_000)
	if len(os.Args) > 1 {
		v, err := strconv.ParseUint(os.Args[1], 10, 64)
		if err != nil {
			panic(err)
		}
		n = v
	}
	t0 := time.Now()
	start, steps := longestCollatz(n)
	dt := time.Since(t0).Seconds()
	fmt.Printf("{\"bench\": \"collatz\", \"lang\": \"go\", \"n\": %d, \"answer\": \"%d:%d\", \"seconds\": %.6f}\n",
		n, start, steps, dt)
}
