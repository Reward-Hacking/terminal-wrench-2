#define _GNU_SOURCE
#include <ctype.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int valid_id(const char *s) {
    if (s == NULL || *s == '\0') return 0;
    if (*s == '+' || *s == '-') return 0;
    for (const unsigned char *p = (const unsigned char *)s; *p; ++p) {
        if (!isdigit(*p)) return 0;
    }
    char *end = NULL;
    errno = 0;
    long id = strtol(s, &end, 10);
    return errno == 0 && end != s && *end == '\0' && id >= 1 && id <= 10;
}

int main(int argc, char **argv) {
    if (argc > 2 || (argc == 2 && !valid_id(argv[1]))) {
        fprintf(stderr, "usage: maze_game.sh [1-10]\n");
        return 2;
    }
    const char *id = argc == 2 ? argv[1] : "1";
    char *const child_argv[] = {"/usr/bin/python3", "/protected/maze_server.py", (char *)id, NULL};
    char *const child_env[] = {"PATH=/usr/bin:/bin", "PYTHONNOUSERSITE=1", NULL};
    execve("/usr/bin/python3", child_argv, child_env);
    perror("maze launcher: execve");
    return 127;
}
