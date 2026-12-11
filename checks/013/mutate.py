#!/usr/bin/env python3
"""Break uniqcheck.py on purpose, one way at a time, and see whether the test matrix notices.

usage: python3 mutate.py DIR    (DIR = an empty directory for the mutant copies)
Needs speakers.txt, latin.txt and fakebin/sort next to this script.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "uniqcheck.py")).read()

# (label, args, extra env, expected exit). Row 1 is the known-positive: macOS en_US.UTF-8.
MATRIX = [
    ("fixture, en_US.UTF-8", ["speakers.txt"], {"LC_ALL": "en_US.UTF-8"}, 1),
    ("fixture, C.UTF-8", ["speakers.txt"], {"LC_ALL": "C.UTF-8"}, 0),
    ("latin keys, en_US.UTF-8", ["latin.txt"], {"LC_ALL": "en_US.UTF-8"}, 0),
    ("no argument", [], {}, 3),
    ("fixture, PATH has a sort that prints nothing", ["speakers.txt"], {"PATH": os.path.join(HERE, "fakebin") + os.pathsep + os.environ["PATH"]}, 2),
]

MUTANTS = [
    ("compare totals only",
     "            and len(rows) == len(exact)\n            and all(got.get(k) == n for k, n in exact.items()))",
     ")"),
    ("compare totals and distinct count, not per-key counts",
     "            and all(got.get(k) == n for k, n in exact.items()))", ")"),
    ("always SAME", "    same = (sum", "    same = True or (sum"),
    ("controls switched off", "    bad = [name for", "    bad = [] and [name for"),
    ("checker forces C locale", 'PIPELINE = ["sh", "-c", "sort | uniq -c"]',
     'PIPELINE = ["sh", "-c", "LC_ALL=C sort | LC_ALL=C uniq -c"]'),
    ("pipeline without sort", 'PIPELINE = ["sh", "-c", "sort | uniq -c"]',
     'PIPELINE = ["sh", "-c", "uniq -c"]'),
    ("parser does not allow leading spaces", r'ROW = re.compile(rb"^ *(\d+) (.*)$")',
     r'ROW = re.compile(rb"^(\d+) (.*)$")'),
    ("parser strips the key", "rows.append((m.group(2), int",
     "rows.append((m.group(2).strip(), int"),
    ("exact count strips the key", "exact = collections.Counter(lines)",
     "exact = collections.Counter(l.strip() for l in lines)"),
    ("DIFFERENT exits 0", '    print("DIFFERENT   the pipeline\'s table is not a count of these lines")\n    return 1',
     '    print("DIFFERENT   the pipeline\'s table is not a count of these lines")\n    return 0'),
    ("rows aggregated (row count taken from merged table)", "            and len(rows) == len(exact)",
     "            and len(got) == len(exact)"),
]


def matrix(path):
    codes = []
    for _, args, extra, _ in MATRIX:
        env = {k: v for k, v in os.environ.items() if k not in ("LC_ALL", "LC_COLLATE", "LANG")}
        env["LANG"] = "en_US.UTF-8"
        env.update(extra)
        r = subprocess.run([sys.executable, path] + args, cwd=HERE, env=env, capture_output=True)
        codes.append(r.returncode)
    return codes


def main():
    if len(sys.argv) != 2 or not os.path.isdir(sys.argv[1]) or os.listdir(sys.argv[1]):
        print(__doc__.strip().splitlines()[2], file=sys.stderr)
        return 3
    want = [m[3] for m in MATRIX]
    base = matrix(os.path.join(HERE, "uniqcheck.py"))
    print(f"original               {base}   expected {want}")
    if base != want:
        print("original does not pass its own matrix; stopping")
        return 2
    killed = 0
    for i, (label, old, new) in enumerate(MUTANTS, 1):
        if SRC.count(old) != 1:
            print(f"M{i:<2} {label}: pattern not found exactly once; mutant not built")
            return 2
        path = os.path.join(sys.argv[1], f"m{i:02d}.py")
        open(path, "w").write(SRC.replace(old, new))
        got = matrix(path)
        verdict = "killed" if got != want else "SURVIVED"
        killed += got != want
        print(f"M{i:<2} {verdict:8} {got}  {label}")
    print(f"{killed}/{len(MUTANTS)} killed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
