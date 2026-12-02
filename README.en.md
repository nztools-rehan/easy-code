# Easy Code (`ec`)

> A beginner-friendly programming language and all-in-one runtime — with a full **Indonesian** variant (`.ecid`).

[Versi Indonesia → README.md](README.md)

```ec
name = ask "What is your name?"
show "Hello,", name
```

## Features

- **Beginner-first**: no boilerplate, no semicolons, no braces. Blocks are indented.
- **Local language**: `.ecid` uses Indonesian keywords with logic identical to `.ec`.
- **One command**: `ec` runs Easy Code files *and* `.js`, `.jsx`, `.tsx`, `.py`, `.php`.
- **Command-Functions**: `fc name("show hi")` stores an instant command; run it from the terminal with `ec appear name`.

> **Status: v0.1 (prototype / reference implementation)** written in Python (transpiles to Python).

## Install

Requires Python 3.9+.

```bash
git clone https://github.com/nztools-rehan/easy-code.git
cd easy-code
pip install -e .
ec run examples/halo.ec
```

## Quick tour

```ec
fc add(a, b)
    give a + b

fc hello("show hello world")

set n = 0
while true
    n = n + 1
    if n > 3
        stop
    show "n =", n

show "2 + 3 =", add(2, 3)
```

```bash
ec run program.ec
ec list program.ec         # list fc in a file
ec appear hello            # run only that fc
ec appear add 10 5         # run a fc with arguments
ec run script.py           # multi-runtime
```

The full keyword table (`.ec` vs `.ecid`) is in [README.md](README.md#sintaks).

## License

MIT
