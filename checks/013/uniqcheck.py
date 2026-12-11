#!/usr/bin/env python3
"""uniqcheck: does `sort | uniq -c`, run in this shell's locale, count these lines correctly?

usage: python3 uniqcheck.py FILE      (one key per line; '-' reads stdin)

It runs `sort | uniq -c` with the environment it was started in, counts the
same lines with byte equality, and compares the two tables: the total AND the
number of distinct keys. A merge keeps the total, so the total alone proves
nothing.

Before judging your file it judges six controls with the same code. If any
control comes out wrong, it refuses to judge (exit 2).

exit 0 = same table, 1 = tables differ, 2 = cannot judge (a control failed, or
the pipeline's output could not be read), 3 = usage error
"""
import collections
import os
import re
import subprocess
import sys

ROW = re.compile(rb"^ *(\d+) (.*)$")
PIPELINE = ["sh", "-c", "sort | uniq -c"]
C_PIPELINE = ["sh", "-c", "LC_ALL=C sort | LC_ALL=C uniq -c"]
MERGE_ALL = [sys.executable, "-c",
             "import sys; L=sys.stdin.buffer.read().splitlines(); "
             "sys.stdout.buffer.write(b'%7d %s\\n' % (len(L), L[0]))"]
DROP_ONE = [sys.executable, "-c",
            "import sys,collections; C=collections.Counter(sys.stdin.buffer.read().splitlines()); "
            "[sys.stdout.buffer.write(b'%7d %s\\n' % (n, k)) for k, n in sorted(C.items())[1:]]"]
SWAP_COUNTS = [sys.executable, "-c",
               "import sys,collections; C=sorted(collections.Counter(sys.stdin.buffer.read().splitlines()).items()); "
               "[sys.stdout.buffer.write(b'%7d %s\\n' % (n, k)) for (k, _), (_, n) in zip(C, C[::-1])]"]
UNGROUPED = [sys.executable, "-c",
             "import sys; [sys.stdout.buffer.write(b'%7d %s\\n' % (1, l)) for l in sys.stdin.buffer.read().splitlines()]"]


def run(cmd, lines):
    data = b"".join(l + b"\n" for l in lines)
    out = subprocess.run(cmd, input=data, capture_output=True, check=True).stdout
    rows = []
    for row in out.splitlines():
        m = ROW.match(row)
        if not m:
            raise ValueError(f"unparsed row: {row!r}")
        rows.append((m.group(2), int(m.group(1))))
    return rows


def compare(lines, cmd):
    exact = collections.Counter(lines)
    rows = run(cmd, lines)
    got = collections.Counter()
    for k, n in rows:
        got[k] += n
    same = (sum(got.values()) == sum(exact.values())
            and len(rows) == len(exact)
            and all(got.get(k) == n for k, n in exact.items()))
    return same, exact, got, len(rows)


CONTROLS = [  # (name, lines, pipeline, expected same?)
    ("plain keys, C locale", [b"b", b"a", b"b"], C_PIPELINE, True),
    ("keys with spaces and digits, C locale", [b"  x", b"7 dwarfs", b"  x"], C_PIPELINE, True),
    ("stub that merges every line into one row", [b"a", b"b", b"a"], MERGE_ALL, False),
    ("stub that drops one key", [b"a", b"b", b"a"], DROP_ONE, False),
    ("stub that swaps two keys' counts", [b"a", b"b", b"a"], SWAP_COUNTS, False),
    ("stub that prints one row per line, ungrouped", [b"a", b"b", b"a"], UNGROUPED, False),
]


def verdict(lines, cmd):
    try:
        return compare(lines, cmd)
    except (ValueError, OSError, subprocess.CalledProcessError) as e:
        return None, str(e)


def show(b):
    return b.decode("utf-8", "backslashreplace")


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 3
    bad = [name for name, lines, cmd, want in CONTROLS if verdict(lines, cmd)[0] is not want]
    if bad:
        for name in bad:
            print(f"CONTROL WRONG  {name}")
        print("refusing to judge: this checker cannot tell a correct table from a wrong one here")
        return 2
    try:
        raw = sys.stdin.buffer.read() if argv[1] == "-" else open(argv[1], "rb").read()
    except OSError as e:
        print(f"cannot read {argv[1]}: {e.strerror}", file=sys.stderr)
        return 3
    lines = raw.splitlines()
    result = verdict(lines, PIPELINE)
    if result[0] is None:
        print(f"cannot judge: {result[1]}")
        return 2
    same, exact, got, nrows = result
    env = " ".join(f"{k}={os.environ[k]}" for k in ("LC_ALL", "LC_COLLATE", "LANG") if os.environ.get(k)) or "(no locale variables set)"
    print(f"ran: sort | uniq -c   under {env}")
    print(f"total lines    exact {sum(exact.values()):>5}   pipeline {sum(got.values()):>5}")
    print(f"distinct keys  exact {len(exact):>5}   pipeline {nrows:>5} rows")
    if same:
        print("SAME   every key has the same count in both tables")
        return 0
    for k, n in exact.most_common():
        if k not in got:
            print(f"  missing from pipeline   {show(k)}  ({n})")
        elif got[k] != n:
            print(f"  count differs           {show(k)}  exact {n}, pipeline {got[k]}")
    for k in got:
        if k not in exact:
            print(f"  not in input            {show(k)}  ({got[k]})")
    if nrows != len(got):
        print(f"  {nrows - len(got)} key(s) printed on more than one row (input not grouped)")
    print("DIFFERENT   the pipeline's table is not a count of these lines")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
