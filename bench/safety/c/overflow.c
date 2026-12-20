/* DEMO: buffer overflow in C.
 *
 * A login record has an 8-byte name and an is_admin flag right after it in memory.
 * The copy loop trusts the input length. A 9-byte "name" spills one byte into
 * is_admin. No crash, no error: the user silently becomes admin.
 *
 * Built with -O0 (no optimizations) so you see the raw machine behavior.
 */
#include <stdio.h>

struct User {
    char name[8];
    int is_admin;
};

static void copy_name(char *dst, const char *src, int len) {
    for (int i = 0; i < len; i++) /* BUG: never checks len against the 8-byte buffer */
        dst[i] = src[i];
}

int main(void) {
    struct User u = {"", 0};
    printf("before: is_admin = %d\n", u.is_admin);

    const char attacker_input[] = {'A', 'A', 'A', 'A', 'A', 'A', 'A', 'A', 1}; /* 9 bytes */
    copy_name(u.name, attacker_input, sizeof attacker_input);

    printf("after:  is_admin = %d -> %s\n", u.is_admin,
           u.is_admin ? "ACCESS GRANTED (memory was silently corrupted)" : "access denied");
    return 0;
}
