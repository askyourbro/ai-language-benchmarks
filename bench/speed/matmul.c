/* Naive matrix multiplication: same triple loop and same data as matmul.py. */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 400;
    double *a = malloc(sizeof(double) * n * n);
    double *b = malloc(sizeof(double) * n * n);
    double *c = malloc(sizeof(double) * n * n);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            a[i * n + j] = ((i + j) % 10) / 10.0;
            b[i * n + j] = ((3 * i + j) % 10) / 10.0;
        }
    double t0 = now();
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++)
                s += a[i * n + k] * b[k * n + j];
            c[i * n + j] = s;
        }
    double dt = now() - t0;
    double total = 0.0;
    for (int i = 0; i < n; i++) {
        double row_sum = 0.0;
        for (int j = 0; j < n; j++)
            row_sum += c[i * n + j];
        total += row_sum;
    }
    double gflops = 2.0 * n * (double)n * n / dt / 1e9;
    printf("{\"bench\": \"matmul\", \"lang\": \"c\", \"variant\": \"naive\", \"n\": %d, \"answer\": \"%.4f\", \"seconds\": %.6f, \"gflops\": %.4f}\n",
           n, total, dt, gflops);
    free(a);
    free(b);
    free(c);
    return 0;
}
