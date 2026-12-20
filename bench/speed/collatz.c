/* Longest Collatz chain below N: same algorithm as collatz.py. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}

int main(int argc, char **argv) {
    uint64_t limit = argc > 1 ? strtoull(argv[1], NULL, 10) : 1000000ULL;
    double t0 = now();
    uint64_t best_start = 1, best_steps = 0;
    for (uint64_t start = 1; start < limit; start++) {
        uint64_t x = start, steps = 0;
        while (x != 1) {
            if (x % 2 == 0)
                x /= 2;
            else
                x = 3 * x + 1;
            steps++;
        }
        if (steps > best_steps) {
            best_start = start;
            best_steps = steps;
        }
    }
    double dt = now() - t0;
    printf("{\"bench\": \"collatz\", \"lang\": \"c\", \"n\": %llu, \"answer\": \"%llu:%llu\", \"seconds\": %.6f}\n",
           (unsigned long long)limit, (unsigned long long)best_start,
           (unsigned long long)best_steps, dt);
    return 0;
}
