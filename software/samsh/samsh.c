/* samsh: a small Unix shell with pipes, redirection, quoting and built-ins. */
#define _POSIX_C_SOURCE 200809L
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

#define MAX_TOKENS 256
#define MAX_STAGES 32

typedef enum { WORD, PIPE, IN, OUT, APPEND, BACKGROUND } Kind;
typedef struct { Kind kind; char *text; } Token;
typedef struct {
    char *argv[MAX_TOKENS + 1];
    int argc;
    const char *in, *out;
    int append;
} Stage;

static int last_status = 0;

static void die(const char *msg) { perror(msg); exit(1); }

/* Split a line into tokens. Quotes group characters; operators need no spaces.
 * Token text is written into buf, which must hold 2 * strlen(line) + 2 bytes. */
static int tokenize(const char *line, char *buf, Token *tokens) {
    int n = 0;
    const char *p = line;
    while (*p) {
        if (strchr(" \t\n", *p)) { p++; continue; }
        if (*p == '#') break;
        if (n == MAX_TOKENS) { fputs("samsh: too many tokens\n", stderr); return -1; }
        if (strchr("|<>&", *p)) {
            Kind k = *p == '|' ? PIPE : *p == '<' ? IN : *p == '&' ? BACKGROUND : OUT;
            if (p[0] == '>' && p[1] == '>') { k = APPEND; p++; }
            p++;
            tokens[n++] = (Token){k, NULL};
            continue;
        }
        tokens[n] = (Token){WORD, buf};
        while (*p && !strchr(" \t\n|<>&", *p)) {
            if (*p == '\'' || *p == '"') {
                char quote = *p++;
                while (*p && *p != quote) *buf++ = *p++;
                if (!*p) { fputs("samsh: unterminated quote\n", stderr); return -1; }
                p++;
            } else {
                if (*p == '\\' && p[1]) p++;
                *buf++ = *p++;
            }
        }
        *buf++ = '\0';
        n++;
    }
    return n;
}

/* Group tokens into pipeline stages. Returns the stage count or -1. */
static int parse(const Token *t, int n, Stage *stages, int *background) {
    int s = 0;
    memset(&stages[0], 0, sizeof stages[0]);
    *background = 0;
    for (int i = 0; i < n; i++) {
        Stage *st = &stages[s];
        switch (t[i].kind) {
        case WORD:
            st->argv[st->argc++] = t[i].text;
            break;
        case PIPE:
            if (!st->argc || s + 1 == MAX_STAGES) goto bad;
            memset(&stages[++s], 0, sizeof stages[0]);
            break;
        case BACKGROUND:
            if (i != n - 1) goto bad;
            *background = 1;
            break;
        default:
            if (i + 1 >= n || t[i + 1].kind != WORD) goto bad;
            if (t[i].kind == IN) st->in = t[++i].text;
            else { st->append = t[i].kind == APPEND; st->out = t[++i].text; }
        }
    }
    if (!stages[s].argc) goto bad;
    return s + 1;
bad:
    fputs("samsh: syntax error\n", stderr);
    return -1;
}

/* Built-ins that must run in the shell process itself. Returns 1 if handled. */
static int builtin(Stage *st) {
    const char *cmd = st->argv[0];
    if (!strcmp(cmd, "exit"))
        exit(st->argc > 1 ? atoi(st->argv[1]) : last_status);
    if (!strcmp(cmd, "cd")) {
        const char *dir = st->argc > 1 ? st->argv[1] : getenv("HOME");
        last_status = 0;
        if (!dir || chdir(dir) != 0) { perror("samsh: cd"); last_status = 1; }
        return 1;
    }
    if (!strcmp(cmd, "status")) {
        printf("%d\n", last_status);
        fflush(stdout);
        last_status = 0;
        return 1;
    }
    return 0;
}

static void redirect(const char *path, int flags, int target) {
    int fd = open(path, flags, 0644);
    if (fd < 0) die(path);
    if (dup2(fd, target) < 0) die("dup2");
    close(fd);
}

static void run(Stage *stages, int count, int background) {
    pid_t pids[MAX_STAGES];
    int prev = -1, started = 0;
    for (int i = 0; i < count; i++) {
        int fds[2] = {-1, -1};
        if (i + 1 < count && pipe(fds) < 0) { perror("samsh: pipe"); break; }
        pid_t pid = fork();
        if (pid < 0) {
            perror("samsh: fork");
            if (fds[0] >= 0) { close(fds[0]); close(fds[1]); }
            break;
        }
        if (pid == 0) {
            signal(SIGINT, background ? SIG_IGN : SIG_DFL);
            if (prev >= 0) { dup2(prev, STDIN_FILENO); close(prev); }
            if (fds[1] >= 0) { dup2(fds[1], STDOUT_FILENO); close(fds[0]); close(fds[1]); }
            Stage *st = &stages[i];
            if (st->in) redirect(st->in, O_RDONLY, STDIN_FILENO);
            if (st->out)
                redirect(st->out, O_WRONLY | O_CREAT | (st->append ? O_APPEND : O_TRUNC), STDOUT_FILENO);
            execvp(st->argv[0], st->argv);
            fprintf(stderr, "samsh: %s: %s\n", st->argv[0], strerror(errno));
            _exit(errno == ENOENT ? 127 : 126);
        }
        pids[started++] = pid;
        if (prev >= 0) close(prev);
        if (fds[1] >= 0) close(fds[1]);
        prev = fds[0];
    }
    if (prev >= 0) close(prev);
    if (background) {
        if (started) fprintf(stderr, "[bg] %d\n", (int)pids[started - 1]);
        last_status = 0;
        return;
    }
    for (int i = 0; i < started; i++) {
        int status;
        while (waitpid(pids[i], &status, 0) < 0 && errno == EINTR) {}
        if (i == count - 1)
            last_status = WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
    }
    if (started < count) last_status = 1;
}

static void execute(const char *line) {
    Token tokens[MAX_TOKENS];
    static Stage stages[MAX_STAGES];
    char *buf = malloc(2 * strlen(line) + 2);
    if (!buf) die("malloc");
    int background = 0, n = tokenize(line, buf, tokens);
    if (n > 0) {
        int count = parse(tokens, n, stages, &background);
        if (count < 0) last_status = 2;
        else if (count > 1 || background || !builtin(&stages[0])) run(stages, count, background);
    } else if (n < 0) {
        last_status = 2;
    }
    free(buf);
}

int main(int argc, char **argv) {
    signal(SIGINT, SIG_IGN);
    if (argc == 3 && !strcmp(argv[1], "-c")) { execute(argv[2]); return last_status; }

    int interactive = isatty(STDIN_FILENO);
    char *line = NULL;
    size_t cap = 0;
    for (;;) {
        while (waitpid(-1, NULL, WNOHANG) > 0) {} /* reap background jobs */
        if (interactive) { fputs("samsh$ ", stdout); fflush(stdout); }
        if (getline(&line, &cap, stdin) < 0) break;
        execute(line);
    }
    free(line);
    return last_status;
}
