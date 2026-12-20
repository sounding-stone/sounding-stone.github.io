#!/usr/bin/env python3
"""boundary_probe.py: does your detection pattern still fire when the thing
it looks for is glued to the text around it?

usage: python3 boundary_probe.py PATTERN SAMPLE [--json]

PATTERN  the regular expression your scanner uses (Python `re` syntax)
SAMPLE   one string the pattern must find, e.g. a made-up user ID

The probe puts SAMPLE next to characters from several scripts, on each side,
and asks re.search(PATTERN, text) whether it still finds something.

exit 0  found in every context
exit 1  missed in at least one context (listed)
exit 2  refused to judge: SAMPLE alone is not found, or a control came out
        wrong (the probe itself is broken)
"""
import json
import re
import sys

# (name, neighbour character). Each is tried before and after SAMPLE.
CONTEXTS = [
    ("space", " "),
    ("paren", "("),
    ("fullwidth-comma", "\uff0c"),   # ，
    ("chinese", "\u7684"),           # 的
    ("japanese", "\u306e"),          # の
    ("korean", "\uc758"),            # 의
    ("thai", "\u0e02"),              # ข
    ("cyrillic", "\u0434"),          # д
    ("e-acute", "\u00e9"),           # é
    ("underscore", "_"),
]
SIDES = ("before", "after")

# Contexts whose neighbour is a word character for a Unicode \b, and for an
# ASCII \b. Used only to check the probe against two patterns whose answers
# are known; never used to judge your pattern.
UNICODE_WORD = {"chinese", "japanese", "korean", "thai", "cyrillic",
                "e-acute", "underscore"}
ASCII_WORD = {"underscore"}


def texts(sample):
    for name, ch in CONTEXTS:
        for side in SIDES:
            text = ch + sample if side == "before" else sample + ch
            yield name, side, text


def missed(pattern, sample):
    rx = re.compile(pattern)
    out = set()
    for name, side, text in texts(sample):
        if rx.search(text) is None:
            out.add((name, side))
    return out


def controls(sample):
    """Run three reference patterns through missed(); their answers are known."""
    lit = re.escape(sample)
    # Spelled out, not taken from SIDES, so a probe that stops testing one
    # side cannot also lower what its controls expect.
    expect_unicode = {(n, s) for n in UNICODE_WORD for s in ("before", "after")}
    expect_ascii = {(n, s) for n in ASCII_WORD for s in ("before", "after")}
    checks = [
        ("unicode \\b", r"\b" + lit + r"\b", expect_unicode),
        ("ascii \\b", r"(?a)\b" + lit + r"\b", expect_ascii),
        ("ascii lookaround", r"(?<![0-9A-Za-z])" + lit + r"(?![0-9A-Za-z])",
         set()),
    ]
    bad = []
    for label, pat, expect in checks:
        got = missed(pat, sample)
        if got != expect:
            bad.append((label, sorted(expect), sorted(got)))
    return bad


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if a != "--json"]
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    pattern, sample = args
    try:
        rx = re.compile(pattern)
    except re.error as e:
        print(f"REFUSED: pattern does not compile: {e}", file=sys.stderr)
        return 2
    if rx.search(sample) is None:
        print("REFUSED: the pattern does not find SAMPLE on its own; "
              "nothing to judge", file=sys.stderr)
        return 2
    bad = controls(sample)
    if bad:
        for label, expect, got in bad:
            diff = sorted(set(expect) ^ set(got))
            where = ", ".join(f"{n} {s}" for n, s in diff[:4])
            more = f" and {len(diff) - 4} more" if len(diff) > 4 else ""
            print(f"REFUSED: control '{label}' should miss {len(expect)} "
                  f"of {len(CONTEXTS) * len(SIDES)} and missed {len(got)}; "
                  f"differs at {where}{more}",
                  file=sys.stderr)
        return 2
    miss = missed(pattern, sample)
    if as_json:
        print(json.dumps(sorted(miss)))
    else:
        for name, ch in CONTEXTS:
            cells = []
            for side in SIDES:
                cells.append("MISSED" if (name, side) in miss else "found")
            print(f"{name:<16} before: {cells[0]:<7} after: {cells[1]}")
        print(f"missed {len(miss)} of {len(CONTEXTS) * len(SIDES)}")
    return 1 if miss else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
