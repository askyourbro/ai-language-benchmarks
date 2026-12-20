// Count primes below N by trial division, split across W goroutines (same chunks as primes.py).
// usage: primes N WORKERS
package main

import (
	"fmt"
	"os"
	"runtime"
	"strconv"
	"sync"
	"sync/atomic"
	"time"
)

const chunks = 64

func countPrimes(lo, hi uint64) uint64 {
	var count uint64
	if lo < 2 {
		lo = 2
	}
	for n := lo; n < hi; n++ {
		if n < 4 {
			count++
			continue
		}
		if n%2 == 0 {
			continue
		}
		prime := true
		for d := uint64(3); d*d <= n; d += 2 {
			if n%d == 0 {
				prime = false
				break
			}
		}
		if prime {
			count++
		}
	}
	return count
}

func main() {
	n := uint64(3_000_000)
	workers := runtime.NumCPU()
	if len(os.Args) > 1 {
		n, _ = strconv.ParseUint(os.Args[1], 10, 64)
	}
	if len(os.Args) > 2 {
		workers, _ = strconv.Atoi(os.Args[2])
	}
	step := (n + chunks - 1) / chunks
	type span struct{ lo, hi uint64 }
	var spans []span
	for i := uint64(0); i < n; i += step {
		spans = append(spans, span{i, min(i+step, n)})
	}

	t0 := time.Now()
	var next int64 = -1
	var total uint64
	var wg sync.WaitGroup
	for w := 0; w < workers; w++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for {
				i := atomic.AddInt64(&next, 1)
				if int(i) >= len(spans) {
					return
				}
				atomic.AddUint64(&total, countPrimes(spans[i].lo, spans[i].hi))
			}
		}()
	}
	wg.Wait()
	dt := time.Since(t0).Seconds()
	fmt.Printf("{\"bench\": \"primes\", \"lang\": \"go\", \"mode\": \"threads\", \"workers\": %d, \"n\": %d, \"answer\": \"%d\", \"seconds\": %.6f}\n",
		workers, n, total, dt)
}
