# samsh

A small Unix shell written in C11 to practise the core of systems programming: processes, file descriptors and signals.

## Features
- Pipelines of any practical length: `ls | sort | head`
- Redirection: `<`, `>`, `>>`
- Single quotes, double quotes, backslash escapes and `#` comments
- Built-ins: `cd`, `status`, `exit`
- Background jobs with `&`, and Ctrl+C that stops the command but not the shell
- One-shot mode: `samsh -c "echo hi"`

## Build and test (Linux or macOS)
```bash
make test
./samsh
```

## How it works
A line is tokenized, grouped into pipeline stages, then each stage is `fork`ed. The parent wires stages together with `pipe` and `dup2`, closes unused descriptors and `waitpid`s for the results.

## Not supported
Variable expansion, globbing, `&&` / `||` / `;` and job control.
