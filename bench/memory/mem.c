/* How much RAM do 10 million 64-bit integers take in a C array? (Linux: reads /proc) */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long rss_kb(void) {
    FILE *f = fopen("/proc/self/status", "r");
    char line[256];
    long kb = 0;
    if (!f) return 0;
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "VmRSS:", 6) == 0) {
            kb = strtol(line + 6, NULL, 10);
            break;
        }
    fclose(f);
    return kb;
}

int main(int argc, char **argv) {
    long n = argc > 1 ? atol(argv[1]) : 10000000L;
    long before = rss_kb();
    int64_t *data = malloc(sizeof(int64_t) * n);
    for (long i = 0; i < n; i++) data[i] = i;
    long after = rss_kb();
    double used = (after - before) * 1024.0;
    printf("{\"bench\": \"memory\", \"lang\": \"c\", \"variant\": \"array\", \"n\": %ld, \"mb\": %.2f, \"bytes_per_item\": %.2f, \"answer\": \"%ld\"}\n",
           n, used / 1048576.0, used / n, (long)data[n - 1] + 1);
    free(data);
    return 0;
}
