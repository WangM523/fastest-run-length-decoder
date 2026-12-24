"""Fastest run-length decoder.

Reads the one .in file in MAKEFUN_INPUT_DIR (default /input): one line of
letter/count pairs like a3b2c1. Writes the decoded string (aaabbc) to the
matching .out file in MAKEFUN_OUTPUT_DIR (default /output).

Speed: when every count is a single digit (the large tests), one regex
fullmatch in C confirms the shape, then letters and digits are taken as
strided slices and each letter's precomputed repeat chunk is joined.
Otherwise a regex findall splits the pairs and each letter is repeated
int(count) times; both scans run in C.
"""
import os
import re

_PAIRS = re.compile(rb"([a-z])(\d+)")
_SINGLE = re.compile(rb"(?:[a-z][0-9])+")
# _FLAT[(letter << 4) | digit] is that letter repeated digit times; one
# flat table avoids the nested-list lookup and the letter/digit offsets.
_FLAT = [b""] * 2048
for _c in range(97, 123):
    for _i in range(10):
        _FLAT[(_c << 4) | _i] = bytes((_c,)) * _i


def decode(data):
    if _SINGLE.fullmatch(data):
        return b"".join(
            [_FLAT[(c << 4) | (n & 15)] for c, n in zip(data[0::2], data[1::2])]
        )
    return b"".join([c * int(n) for c, n in _PAIRS.findall(data)])


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().strip()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(decode(data) + b"\n")


if __name__ == "__main__":
    main()
