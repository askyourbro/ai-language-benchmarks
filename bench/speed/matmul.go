// Naive matrix multiplication: same triple loop and same data as matmul.py.
package main

import (
	"fmt"
	"os"
	"strconv"
	"time"
)

func main() {
	n := 400
	if len(os.Args) > 1 {
		v, err := strconv.Atoi(os.Args[1])
		if err != nil {
			panic(err)
		}
		n = v
	}
	a := make([]float64, n*n)
	b := make([]float64, n*n)
	for i := 0; i < n; i++ {
		for j := 0; j < n; j++ {
			a[i*n+j] = float64((i+j)%10) / 10.0
			b[i*n+j] = float64((3*i+j)%10) / 10.0
		}
	}
	t0 := time.Now()
	c := make([]float64, n*n)
	for i := 0; i < n; i++ {
		for j := 0; j < n; j++ {
			s := 0.0
			for k := 0; k < n; k++ {
				s += a[i*n+k] * b[k*n+j]
			}
			c[i*n+j] = s
		}
	}
	dt := time.Since(t0).Seconds()
	total := 0.0
	for i := 0; i < n; i++ {
		rowSum := 0.0
		for j := 0; j < n; j++ {
			rowSum += c[i*n+j]
		}
		total += rowSum
	}
	gflops := 2 * float64(n) * float64(n) * float64(n) / dt / 1e9
	fmt.Printf("{\"bench\": \"matmul\", \"lang\": \"go\", \"variant\": \"naive\", \"n\": %d, \"answer\": \"%.4f\", \"seconds\": %.6f, \"gflops\": %.4f}\n",
		n, total, dt, gflops)
}
