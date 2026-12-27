#!/usr/bin/env python3
# Byte-level balanced-bracket checker using a direct 256-entry lookup table and iterative stack.
import os


# Direct byte→action table (size 256): OPENER_MAP[b]=1 for op chars,
# CLOSER_MAP[b]=expected_opener_byte for closers; both 0 elsewhere.
OPENER_MAP = [0] * 256
CLOSER_MAP = [0] * 256


def _init_tables() -> None:
    OPENER_MAP[40] = OPENER_MAP[91] = OPENER_MAP[123] = 1  # mark as "push"
    CLOSER_MAP[41] = 40   # ')' expects '('
    CLOSER_MAP[93] = 91   # ']' expects '['
    CLOSER_MAP[125] = 123 # '}' expects '{'


_init_tables()

# cached set of closer byte values (avoids index-0 ambiguity)
_CLOSERS = frozenset({41, 93, 125})


def check_brackets(line: bytes) -> bool:
    """Return True if the brackets in *line* are balanced and properly nested.
    Uses a direct byte-to-action table (no dict hashing inside the loop).
    """
    stack: list[int] = []
    for b in line:
        push = OPENER_MAP[b]
        if push:
            stack.append(b)
        elif b in _CLOSERS:
            need = CLOSER_MAP[b]
            if stack and stack[-1] == need:
                stack.pop()
            else:
                return False
        # all other bytes: no-op, skip
    return not stack


def main() -> None:
    # Discover the <id> from the single file in /input/
    rid = [f for f in os.listdir("/input") if f.endswith(".in")][0].rstrip(".in")

    input_path = f"/input/{rid}.in"
    output_path = f"/output/{rid}.out"

    os.makedirs("/output", exist_ok=True)

    with open(input_path, "rb") as fh:
        data = fh.read()

    # Split on LF. The brief guarantees every file ends with LF, so the last
    # split element is always an empty b"" artifact – drop it.
    parts = data.split(b"\n")
    if data.endswith(b"\n"):
        parts.pop()

    # Build output in memory: fast for <=12 MB input → ≤500K lines
    out = bytearray()
    for p in parts:
        if check_brackets(p):
            out.extend(b"true\n")
        else:
            out.extend(b"false\n")

    with open(output_path, "wb") as fh:
        fh.write(out)


if __name__ == "__main__":
    main()
