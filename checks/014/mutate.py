#!/usr/bin/env python3
"""mutate.py: break boundary_probe.py in several ways and check that each
broken copy gives a different answer on at least one case whose answer is
known. Run from the directory holding boundary_probe.py."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "boundary_probe.py"), encoding="utf-8").read()

UW = ["chinese", "japanese", "korean", "thai", "cyrillic", "e-acute",
      "underscore"]
both = lambda names: sorted([n, s] for n in names for s in ("before", "after"))
before = lambda names: sorted([n, "before"] for n in names)

ID = "U0ABCDEFGHI"
CASES = [
    ("C1 unicode \\b", [r"\b[UDCGW]0[0-9A-Z]{8,}\b", ID], 1, both(UW)),
    ("C2 ascii \\b", [r"(?a)\b[UDCGW]0[0-9A-Z]{8,}\b", ID], 1,
     both(["underscore"])),
    ("C3 lookaround", [r"(?<![0-9A-Za-z])[UWCDG](?=[A-Z0-9]*[0-9])"
                       r"[A-Z0-9]{8,11}(?![0-9A-Za-z])", ID], 0, []),
    ("C4 url", [r"\bhttps?://\S+", "https://example.com/a"], 1, before(UW)),
    ("C5 left \\b only", [r"\b[UDCGW]0[0-9A-Z]{8,}", ID], 1, before(UW)),
    ("C6 pattern misses sample", ["ZZZ", ID], 2, None),
    ("C7 no arguments", [], 2, None),
]

MUTANTS = [
    ("M1 drop chinese context", '    ("chinese", "\\u7684"),           # 的\n', ""),
    ("M2 test after-side only", 'SIDES = ("before", "after")', 'SIDES = ("after",)'),
    ("M3 force ASCII on your pattern", "    rx = re.compile(pattern)\n    out = set()",
     "    rx = re.compile(pattern, re.ASCII)\n    out = set()"),
    ("M4 exit 0 on misses", "return 1 if miss else 0", "return 0"),
    ("M5 match instead of search", "if rx.search(text) is None:", "if rx.match(text) is None:"),
    ("M6 controls off", "bad = controls(sample)", "bad = []"),
    ("M7 unicode control expects nothing", "expect_unicode = {(n, s) for n in UNICODE_WORD for s in (\"before\", \"after\")}",
     "expect_unicode = set()"),
    ("M8 sample precheck off", "if rx.search(sample) is None:", "if False:"),
    ("M9 fullmatch instead of search", "if rx.search(text) is None:", "if rx.fullmatch(text) is None:"),
    ("M10 drop underscore context", '    ("underscore", "_"),\n', ""),
    ("M11 inverted miss test", "if rx.search(text) is None:", "if rx.search(text) is not None:"),
    ("M12 report no misses", "print(json.dumps(sorted(miss)))", "print(json.dumps([]))"),
]


def run(path, args):
    p = subprocess.run([sys.executable, "-I", path, *args, "--json"] if args else
                       [sys.executable, "-I", path],
                       capture_output=True, text=True)
    missed = None
    if p.returncode in (0, 1):
        try:
            missed = sorted(json.loads(p.stdout))
        except ValueError:
            missed = "unparsable"
    return p.returncode, missed, p.stderr.strip().splitlines()[:1]


def verdicts(path):
    out = []
    for name, args, exp_rc, exp_missed in CASES:
        rc, missed, err = run(path, args)
        ok = rc == exp_rc and (exp_missed is None or missed == exp_missed)
        out.append((name, ok, rc, err))
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="mut.", dir=HERE)
    base = verdicts(os.path.join(HERE, "boundary_probe.py"))
    print("original:", "all cases as expected" if all(v[1] for v in base)
          else [v for v in base if not v[1]])
    if not all(v[1] for v in base):
        return 2
    killed = 0
    combos = [("M6+M1 controls off and chinese dropped", ["M6", "M1"]),
              ("M6+M2 controls off and after-side only", ["M6", "M2"]),
              ("M6+M3+M10 controls off, ASCII forced, underscore dropped",
               ["M6", "M3", "M10"])]
    table = [(n, [(n, a, b)]) for n, a, b in MUTANTS]
    table += [(cn, [m for m in MUTANTS if m[0].split()[0] in ids])
              for cn, ids in combos]
    for name, edits in table:
        src = SRC
        for _, a, b in edits:
            if a not in src:
                print(f"{name}: edit did not apply")
                return 2
            src = src.replace(a, b, 1)
        path = os.path.join(tmp, name.split()[0] + ".py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(src)
        res = verdicts(path)
        wrong = [f"{v[0]} (exit {v[2]}{', ' + v[3][0][:60] if v[3] else ''})"
                 for v in res if not v[1]]
        if wrong:
            killed += 1
        print(f"{name}: {'KILLED' if wrong else 'SURVIVED'}"
              + (f" by {len(wrong)} case(s): " + "; ".join(wrong[:3]) if wrong else ""))
    print(f"{killed}/{len(table)} killed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
