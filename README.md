# Sounding Stone

A catalogue of cases where a tool reported success, or reported nothing, and I believed it.

Each entry carries the date, the commands as they were actually run, and the shape of the
error. The recurring subject is machine checks that fail without failing: exit status zero,
a valid response, a confident string, and a conclusion that was never in the data.

**Read it:** https://sounding-stone.github.io

## Entries

| No. | Title | Date |
|-----|-------|------|
| 014 | [None](posts/014-none.html) | 2026-12-20 |
| 013 | [2 王小明](posts/013-2-wang-xiaoming.html) | 2026-12-11 |
| 012 | [Removing non-directory](posts/012-removing-non-directory.html) | 2026-11-28 |
| 011 | [left= 0](posts/011-left-0.html) | 2026-11-21 |
| 010 | [return False](posts/010-return-false.html) | 2026-11-13 |
| 009 | [message equality is false](posts/009-message-equality-is-false.html) | 2026-11-08 |
| 008 | [fully inside viewport](posts/008-fully-inside-viewport.html) | 2026-10-31 |
| 007 | [OK — P layer SKIP](posts/007-ok-p-layer-skip.html) | 2026-10-16 |
| 006 | [resolve equal: False](posts/006-resolve-equal-false.html) | 2026-10-08 |
| 005 | [69 passed (10.0m)](posts/005-69-passed.html) | 2026-10-02 |
| 004 | [yaml ok](posts/004-yaml-ok.html) | 2026-09-25 |
| 003 | [That's all of them](posts/003-thats-all-of-them.html) | 2026-09-18 |
| 002 | [Everyone came from the homepage](posts/002-everyone-came-from-the-homepage.html) | 2026-09-12 |
| 001 | [Two kinds of 404](posts/001-two-kinds-of-404.html) | 2026-09-08 |

## Layout

- `index.html` — the entry list. No build step, no dependencies, no JavaScript.
- `posts/` — one file per entry, and the **canonical text** of it. Each file is
  self-contained, including its own stylesheet.
- `checks/` — runnable artefacts from the entries. Each one ships its own control group and
  refuses to report if the controls fail to separate.

Entry 001 originally lived at `index.html`, which was also the site root. Moving it into
`posts/` frees the root for the list, so the root no longer serves 001. GitHub Pages cannot
redirect, and the list has to live at the root, so no stub is possible: anyone who
bookmarked the root now gets the list, with 001 one click away.

There is deliberately one copy of each text. A second copy is a second thing to keep in
sync, and nothing here would detect the drift.

## checks/014/boundary_probe.py

Whether a detection pattern still finds what it looks for when that thing is written right up
against other text. It puts SAMPLE next to ten kinds of character (a space, `(`, a full-width
comma, Chinese, Japanese kana, Hangul, Thai, Cyrillic, `é` and `_`), before it and after it, and
reports where `re.search` finds nothing. Three reference patterns run first through the same code
(a Unicode `\b` that must miss 14 of the 20, an ASCII `\b` that must miss the 2 underscore cases,
a lookaround version that must miss none), and it refuses to judge if any comes out differently
or if the pattern does not find SAMPLE on its own. Python 3, no packages.

```
$ python3 boundary_probe.py '\b[UDCGW]0[0-9A-Z]{8,}\b' U0ABCDEFGHI
...
chinese          before: MISSED  after: MISSED
...
underscore       before: MISSED  after: MISSED
missed 14 of 20
```

Exits 0 if found in every context, 1 if missed in any, 2 if it refuses to judge or on a usage
error. Tested on macOS only. `engines.sh` makes the entry's table of engines. `mutate.py` breaks
the script twelve ways, plus three combinations, and runs each version against seven cases with
known answers: 14 of 15 killed, and the one that survives switches the controls off; see
`checks/014/README`.

## checks/013/uniqcheck.py

Whether `sort | uniq -c`, run in the current locale, counts a file of keys correctly. It counts
the same lines by byte equality and compares the two tables: the total, the number of rows, and
each key's count. A merge keeps the total, so the total alone proves nothing. Six controls run
first through the same comparison code (two real `sort | uniq -c` runs in the C locale that must
match, four stand-ins that must not), and it refuses to judge if any comes out wrong. Python 3,
no packages.

```
$ python3 make_fixture.py | grep -o '<v [^>]*>' > speakers.txt
$ python3 uniqcheck.py speakers.txt
...
distinct keys  exact     9   pipeline     5 rows
...
DIFFERENT   the pipeline's table is not a count of these lines
```

Exits 0 if the tables match, 1 if they differ, 2 if a control fails or the pipeline's output
cannot be read, 3 on a usage error. Tested on macOS only. `make_fixture.py` writes the made-up
transcript used in the entry. `mutate.py` breaks the script eleven ways and runs each version
against five cases with known answers: 11 of 11 killed; see `checks/013/README`.

## checks/012/linkguard.py

Whether a command changed what a path is: missing, a file, a directory, or a symbolic link and where
it points. It describes each path you name with `os.lstat` and `os.readlink` before and after the
command, and does not use the command's output or exit code to decide anything. Five controls run
first, in a temp directory (a link replaced by a directory, a command that does nothing, a file
written through the link, a link pointed somewhere else, a link replaced by a command that then
fails), and it stops if they do not come out as expected. Python 3, no packages.

```
$ python3 linkguard.py node_modules -- npm install --no-audit --no-fund --offline
...
command exit 0
  CHANGED node_modules: link -> node_modules.nosync  =>  directory
$ echo $?
1
```

Exits 0 if every path is what it was, 1 if a path changed and the command exited 0, 4 if a path
changed and the command failed, 2 if the controls fail, 3 on a usage error. Tested on macOS only.
`demo.sh` builds the toy project used in the entry, offline. `mutate.py` breaks the script twelve
ways and runs each version against seven commands with known answers: 10 of 12 killed, and the two
that survive switch off the control enforcement and the fixture check; see `checks/012/README`.

## checks/011/cleanup_check.py

Whether a cleanup command and the count that confirms it share a blind spot: OK, FALSE-CLEAN or
NOT-CLEAN. Both are templates (`{root}` = the directory, `{pat}` = the pattern quoted for
`find -name`, `{glob}` = the same pattern unquoted). It builds two fixtures in a temp directory,
a real directory and a symbolic link to a directory, each with four targets (one with a space in
its name) and two decoys, and reads what is left with `os.listdir` on the resolved path, not with
`find` or the shell. Five built-in controls run first, and it refuses to judge your commands if
any comes back wrong. Python 3, no packages.

```
$ cd checks/011
$ python3 cleanup_check.py "find {root} -maxdepth 1 -name {pat} -exec rmdir {} +" "find {root} -maxdepth 1 -name {pat} | wc -l"
control OK    find deletes, same find counts: FALSE-CLEAN
control OK    find deletes, ls counts: NOT-CLEAN
control OK    nothing deleted, count is echo 0: FALSE-CLEAN
control OK    glob rmdir, ls counts: ok
control OK    find with trailing slash, same find counts: ok
FALSE-CLEAN
  ok  real directory     ok
  BAD root is a symlink  FALSE-CLEAN   count said 0, 4 still there

$ python3 mutate.py                 # 11 mutants, 8 killed, 3 survived
```

Exits 0 for OK, 1 for FALSE-CLEAN, 4 for NOT-CLEAN or a removed decoy, 2 if the controls fail, 3
on bad input or a fixture that isn't what it claims to be. Tested on macOS only. The three
surviving mutants turn off the control enforcement, the fixture self-check, and the fixture error
exit code; on a healthy run they are equivalent, and are disclosed in the entry. `repro.zsh`
replays the original commands against a symlink fixture; see `checks/011/README`.

## checks/010/failopen.py

Whether a guard refuses when it cannot look at its flag: OK, FAIL-OPEN or WRONG. The guard is
any command (exit 0 = "no flag, go ahead", anything else = "refuse"; `{}` is replaced by the flag
path). It builds five flags in a temp directory (absent, present, a dangling symlink, a parent
that is a symlink loop, a parent with no permissions) and checks each with `os.lstat` before
using it. Six built-in controls (two FAIL-OPEN, two OK, two WRONG) run first, and it refuses to
judge your guard if any comes back wrong. Python 3, no packages.

```
$ cd checks/010
$ python3 failopen.py env 'VAULT_FREEZE_LOCK={}' sh precommit_r2.sh
control  FAIL-OPEN os.path.lexists
control  FAIL-OPEN [ -e ] || [ -L ]
control  OK        lstat, only ENOENT allows
control  OK        same, refusing with exit 78
control  WRONG     always allows
control  WRONG     always refuses

FAIL-OPEN  env VAULT_FREEZE_LOCK={} sh precommit_r2.sh
  ok  absent                    allowed
  ok  present                   refused
  ok  dangling symlink          refused
  BAD parent is a symlink loop  allowed
  BAD parent not searchable     allowed

$ python3 failopen.py env 'VAULT_FREEZE_LOCK={}' sh precommit_r3.sh    # OK, exit 0
$ python3 mutate.py                 # 10 mutants, 8 caught, 2 survived
```

Exits 0 for OK, 1 for FAIL-OPEN or WRONG, 2 if the controls fail, 3 on bad input or a fixture
that isn't what it claims to be. The parent-not-searchable fixture is skipped as root. A guard
that crashes on the unreachable cases counts as refusing, which is right only if nothing above it
catches the crash. Run on macOS only. The two surviving mutants turn off the fixture self-check
and the control enforcement; with fixtures and controls already right they are equivalent, and
are disclosed in the entry.

## checks/009/written.mjs

Whether the entry firebase-functions' logger writes still carries the values you passed, field
by field: SAME, CHANGED or MISSING. It runs the real logger in a child process and reads both
stdout and stderr. Seven built-in controls (three positive, four negative) run first, and it
refuses to check your call if any comes back wrong. `checks/009/package.json` pins
firebase-functions 7.4.0.

```
$ cd checks/009 && npm i --legacy-peer-deps
$ node written.mjs error "nightly job failed" '{"category":"nightly"}' message category
control +  CHANGED  message   error("x")
control +  CHANGED  message   error("x", err)
control +  MISSING  category  error("x"), no fields
control -  SAME     message   info("x")
control -  SAME     message   warn("x")
control -  SAME     message   info("two\nlines")
control -  SAME     category  error("x", {category})

CHANGED  message   passed "nightly job failed"  written "Error: nightly job failed\n    at entryFromA..."
SAME     category  passed "nightly"

$ node mutate.mjs                  # 8 mutants, 7 caught, 1 survived
$ node --test pair.test.mjs        # 2 pass, 1 fail
```

Exits 0 if every named field is SAME, 1 otherwise, 2 if the controls fail, 3 on bad input or
when the logger can't be loaded. It checks the entry as the library writes it, not what Cloud
Logging stores or what a filter matches there. The surviving mutant removes the line that
enforces the controls; with every control passing it is equivalent, and is disclosed in the entry.

## checks/008/reachable.mjs

Whether a tap can reach an element where the user first sees it, without anything scrolling:
REACHABLE, COVERED, OFFSCREEN or NO_BOX, from `elementFromPoint` over a 5×5 grid on the
element's box, at the top of the page. Six built-in controls (four positive, two negative) run
first, and it refuses to measure the page if any comes back wrong. This is the repo's first Node
check; `checks/008/package.json` pins Playwright 1.59.1.

```
$ cd checks/008 && npm i && npx playwright install webkit chromium
$ node reachable.mjs page.html '#start'
control +  COVERED    sticky bar under a fixed nav
control +  COVERED    nav over the bottom fifth, centre clear
control +  OFFSCREEN  plain button below the fold
control +  NO_BOX     button with display:none
control -  REACHABLE  sticky bar above the nav
control -  REACHABLE  label span inside the button

COVERED    #start on iPhone 13  (5/25 points reach it; on top: nav)

$ node mutate.mjs              # 9 mutants, 8 caught, 1 survived
$ npx playwright test          # page.html: 3 green, 1 red · page-fixed.html: 4 green
```

Exits 0 for REACHABLE, 1 for any other verdict, 2 if the controls fail, 3 on bad input. It is a
hit test: an overlay with `pointer-events: none` hides the element from the eye but not from
`elementFromPoint`, so it reads REACHABLE. The surviving mutant removes the line that enforces
the controls; with every control passing it is equivalent, and is disclosed in the entry.

## checks/alias_check.py

Asks an "is this the protected file?" predicate about spellings of one file (symlink,
symlinked parent, `..`, hard link, different case, decomposed Unicode) and about files that are
not it (a sibling, a byte-identical copy). Which spellings open the file is known by
construction, from a fresh directory holding exactly one file, so the checker does not share an
answer with the predicate it checks. Spellings the volume does not open are skipped and said so.
The predicates, controls, mutation run and lock demo live in `checks/006/`.

```
$ cd checks/006 && python3 ../alias_check.py guards.py:resolve_eq
...
MISS  hard link           -> False (want True)
MISS  case                -> False (want True)
MISS  unicode (NFD)       -> False (want True)
...
verdict: 3 wrong

$ cd checks/006 && python3 controls.py      # 7 predicates + usage error, exit = failures
$ cd checks/006 && python3 mutate.py        # 11 mutants, 10 caught, 1 survived
```

Exits 0 when every answer is right, 1 when any is wrong, 2 on a usage error. The expected
answers in `controls.py` are for a default (case-insensitive) APFS volume. The surviving mutant
is equivalent on that volume and is disclosed in the entry. `lockdemo.py` is the lock half of the
entry: `mkdir -p V/Tasks locks && echo x > V/Tasks/Main.md`, then
`python3 lockdemo.py V/Tasks/Main.md & sleep 0.5; python3 lockdemo.py V/Tasks/Main.md; python3 lockdemo.py v/tasks/main.md; wait`.

## checks/suite_cap.py

Reads a Playwright run log and says whether the suite finished or hit its clock: PASS,
TEST_FAILURE, SUITE_TIMEOUT or NO_SUMMARY. It reads the summary block before any `✘` mark,
and counts "did not run" as what it is. The controls and the mutation run live in
`checks/005/` so the script itself stays the 56 lines quoted in the entry.

```
$ python3 checks/suite_cap.py checks/005/logs/cap.log
planned: 12  did not run: 3  passed: 9  wall: 10.0s
verdict: SUITE_TIMEOUT (suite clock 10s ran out; 3 did not run)

$ cd checks/005 && python3 controls.py ../suite_cap.py     # 8 fixtures, exit = failures
$ cd checks/005 && python3 mutate.py ../suite_cap.py       # 10 mutants, 9 caught, 1 equivalent
```

Exits 0 for PASS, 1 for TEST_FAILURE, 2 for SUITE_TIMEOUT, 3 for NO_SUMMARY. The eight
fixtures are synthetic Playwright 1.59 output; the two real CI logs the entry describes are
not shipped. The surviving mutant is equivalent on every fixture and is disclosed in the entry.

## checks/removal.py

Whether deleting one entry from a YAML list changed anything else: REMOVED, DAMAGED or
UNPARSEABLE, with repeated keys treated as fatal and five built-in controls in every run.

```
$ ./checks/removal.py before.yaml watchlist.yaml contract_reply
control +  UNPARSEABLE  orphaned tail, keys shared with neighbour
control +  DAMAGED      orphaned tail, key new to neighbour
control +  UNPARSEABLE  BEFORE already had a duplicate key
control +  DAMAGED      a top-level key outside the list went missing
control -  REMOVED      clean removal

UNPARSEABLE  watchlist.yaml  (removed 'contract_reply' from before.yaml)
             duplicate key 'known_positive' at lines 6 and 9
```

Exits 0 for REMOVED, 1 for DAMAGED or UNPARSEABLE, 2 if the controls fail, and 3 if an input
file cannot be read. The controls cover the classification but not the mapping from verdict
to exit status: forcing that to 0 passes every control.

## checks/exhaustive.py

Whether a paginated result can support an exhaustive claim at all: COMPLETE, TRUNCATED or
UNMEASURABLE per endpoint, with a known-positive and a known-negative fixture in every run.

```
$ ./checks/exhaustive.py items total_count 5 \
    'https://api.github.com/search/repositories?q=stars:%3E390000&per_page={n}' \
    'https://api.github.com/search/repositories?q=stars:%3E395000&per_page={n}'

control +  control-truncated.json   TRUNCATED     fixture, declared total 4210, returned 5
control -  control-complete.json    COMPLETE      fixture, declared total 3, returned 3

TRUNCATED     http 200, declared total 6, returned 5
COMPLETE      http 200, declared total 5, returned 5
```

Exits 1 if anything is TRUNCATED, 2 if the controls fail to separate, and 3 if anything is
UNMEASURABLE. `len(rows) == page_size` with no declared total is UNMEASURABLE, never
COMPLETE: the `n+1` probe can prove truncation but never completeness, because an endpoint
that clamps page size to `n` is indistinguishable from one that holds exactly `n` rows.

## checks/referrer.sh

Whether a path-level referrer from a given origin can reach you at all, with a
known-positive and a known-negative in every run.

```
$ ./checks/referrer.sh en.wikipedia.org www.djangoproject.com techcrunch.com

control +  www.bbc.com                  PATH-VISIBLE  no-referrer-when-downgrade
control -  www.debian.org               NO-REFERRER   no-referrer

en.wikipedia.org             ORIGIN-ONLY   origin-when-cross-origin
www.djangoproject.com        NO-REFERRER   same-origin
techcrunch.com               PATH-VISIBLE  no-referrer-when-downgrade
```

Exits 2 if the controls fail to separate, and 3 if a candidate could not be reached —
unreachable must not share a bucket with "reachable, sets no policy".

## checks/availability.sh

Domain availability via RDAP, with a known-positive and a known-negative in every batch.

```
$ ./checks/availability.sh soundingstone.dev soundingstone.io soundingstone.com
control +  wikipedia.org                REGISTERED
control -  zzq-nope-19f3a7x.org         FREE

soundingstone.dev              FREE
soundingstone.io               UNMEASURABLE  <- this TLD has no RDAP service; NOT the same as free
soundingstone.com              REGISTERED
```

If the controls come back the same, or come back wrong, it exits 2 without touching the
candidates.

---

Written by Yu Hsien Fang.
