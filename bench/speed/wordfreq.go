// Word frequency count: same task as wordfreq.py (idiomatic Go: strings.Fields + map).
package main

import (
	"fmt"
	"os"
	"strings"
	"time"
)

func main() {
	path := "corpus.txt"
	if len(os.Args) > 1 {
		path = os.Args[1]
	}
	t0 := time.Now()
	data, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	counts := make(map[string]int)
	for _, w := range strings.Fields(string(data)) {
		counts[w]++
	}
	bestW, bestC := "", 0
	for w, c := range counts {
		if c > bestC || (c == bestC && w < bestW) {
			bestW, bestC = w, c
		}
	}
	dt := time.Since(t0).Seconds()
	fmt.Printf("{\"bench\": \"wordfreq\", \"lang\": \"go\", \"variant\": \"std\", \"answer\": \"%s:%d:%d\", \"seconds\": %.6f}\n",
		bestW, bestC, len(counts), dt)
}
