CC ?= cc
CFLAGS ?= -std=c11 -Wall -Wextra -Werror -O2

samsh: samsh.c
	$(CC) $(CFLAGS) -o $@ $<

test: samsh
	sh test.sh

clean:
	rm -f samsh

.PHONY: test clean
