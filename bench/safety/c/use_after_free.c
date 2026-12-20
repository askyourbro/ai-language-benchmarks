/* DEMO: use-after-free in C.
 *
 * A guest session is freed, but an old pointer to it is kept by mistake.
 * The memory allocator hands the same memory to the next request: an attacker's
 * message. Reading through the old pointer now returns the attacker's data.
 * No crash. This is why use-after-free bugs are exploitable, not just crashy.
 *
 * Run it a second time built with -fsanitize=address: the sanitizer catches it
 * at runtime (but sanitizers are a testing tool, usually not used in production).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char name[16];
    int is_admin;
} Session;

int main(void) {
    Session *session = malloc(sizeof(Session));
    strcpy(session->name, "guest");
    session->is_admin = 0;
    printf("session: user=%s is_admin=%d\n", session->name, session->is_admin);

    free(session); /* session ends... but the pointer `session` is still around (BUG) */

    /* the next allocation of the same size: data controlled by an attacker */
    Session *message = malloc(sizeof(Session));
    strcpy(message->name, "hacker");
    message->is_admin = 1;

    printf("same memory reused: %s\n", (void *)message == (void *)session ? "yes" : "no");
    printf("old pointer now says: user=%s is_admin=%d -> %s\n", session->name, session->is_admin,
           session->is_admin ? "ACCESS GRANTED" : "access denied");
    free(message);
    return 0;
}
