#!/usr/bin/env python3
"""Write a small WebVTT transcript with made-up speakers to stdout.

Nine speakers: two with Latin-script names, two unlabelled "Speaker N",
five with names in Chinese. Every name is invented. Cue counts are fixed
so the output is the same on every run.
"""
COUNTS = [
    ("Ben", 14), ("Ana", 11), ("Speaker 1", 6), ("Speaker 2", 3),
    ("王小明", 12), ("陳大文", 9), ("林美玲", 7), ("張志豪", 5), ("李淑芬", 3),
]

queue = []
left = dict(COUNTS)
while any(left.values()):
    for name, _ in COUNTS:
        if left[name]:
            queue.append(name)
            left[name] -= 1

print("WEBVTT\n")
for i, name in enumerate(queue, 1):
    s = (i - 1) * 4
    print(f"{i}\n00:{s // 60:02d}:{s % 60:02d}.000 --> 00:{(s + 4) // 60:02d}:{(s + 4) % 60:02d}.000")
    print(f"<v {name}>line {i}\n")
