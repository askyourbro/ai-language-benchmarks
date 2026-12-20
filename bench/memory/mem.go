// How much RAM do 10 million 64-bit integers take in a Go []int64? (Linux: reads /proc)
package main

import (
	"fmt"
	"os"
	"runtime"
	"strconv"
	"strings"
)

func rssKB() float64 {
	data, err := os.ReadFile("/proc/self/status")
	if err != nil {
		return 0
	}
	for _, line := range strings.Split(string(data), "\n") {
		if strings.HasPrefix(line, "VmRSS:") {
			v, _ := strconv.ParseFloat(strings.Fields(line)[1], 64)
			return v
		}
	}
	return 0
}

func main() {
	n := 10_000_000
	if len(os.Args) > 1 {
		n, _ = strconv.Atoi(os.Args[1])
	}
	runtime.GC()
	before := rssKB()
	data := make([]int64, n)
	for i := range data {
		data[i] = int64(i)
	}
	after := rssKB()
	used := (after - before) * 1024
	fmt.Printf("{\"bench\": \"memory\", \"lang\": \"go\", \"variant\": \"slice\", \"n\": %d, \"mb\": %.2f, \"bytes_per_item\": %.2f, \"answer\": \"%d\"}\n",
		n, used/1048576, used/float64(n), len(data))
	runtime.KeepAlive(data)
}
