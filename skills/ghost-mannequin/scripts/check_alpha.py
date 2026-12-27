"""Read-only PNG checks for a ghost mannequin outfit. Requires Pillow."""

import argparse
from collections import deque
from pathlib import Path

from PIL import Image


def components(alpha, width, threshold=100):
    """Return the two largest 8-connected areas, ignoring isolated edge noise."""
    # A zero border keeps left/right edges of adjacent rows separate.
    stride = width + 2
    table = bytes(int(v >= threshold) for v in range(256))
    mask = bytearray(stride)
    for start in range(0, len(alpha), width):
        mask.extend(b"\0" + alpha[start:start + width].translate(table) + b"\0")
    mask.extend(bytes(stride))
    steps = (-1, 1, -stride, stride, -stride - 1, -stride + 1, stride - 1, stride + 1)
    first = second = start = 0
    while (start := mask.find(b"\1", start)) != -1:
        queue = deque([start])
        mask[start] = 0
        size = 0
        while queue:
            pos = queue.popleft()
            size += 1
            for step in steps:
                nxt = pos + step
                if mask[nxt]:
                    mask[nxt] = 0
                    queue.append(nxt)
        if size > first:
            first, second = size, first
        elif size > second:
            second = size
    return first, second


def inspect_alpha(alpha, width, threshold=100):
    flags = []
    clear = alpha.count(0) / len(alpha)
    if clear < 0.01:
        flags.append("little or no fully transparent background")
    if max(alpha[:width] + alpha[-width:] + alpha[::width] + alpha[width - 1::width]) >= 16:
        flags.append("visible pixels touch canvas edge")
    first, second = components(alpha, width, threshold)
    if first < max(1, len(alpha) // 1000):
        flags.append("empty or very faint subject")
    if second > max(16, len(alpha) // 15000):
        flags.append(f"separate piece ({second} px)")
    return clear, flags


def inspect_file(path, threshold):
    with Image.open(path, formats=["PNG"]) as im:
        if im.is_animated:
            raise ValueError("expected a single still PNG")
        if "A" not in im.getbands() and "transparency" not in im.info:
            return im.size, 0, ["no alpha channel or transparency key"]
        # Decode palette transparency too. Never write or modify the input.
        rgba = im if "A" in im.getbands() else im.convert("RGBA")
        alpha = rgba.getchannel("A").tobytes()
        clear, flags = inspect_alpha(alpha, im.width, threshold)
        return im.size, clear, flags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="one PNG or a directory of final PNGs")
    parser.add_argument("--expected-count", type=int, help="number of main looks")
    parser.add_argument("--threshold", type=int, default=100, help="alpha for connectivity, 1–255")
    args = parser.parse_args()
    if not 1 <= args.threshold <= 255:
        parser.error("--threshold must be 1–255")
    root = args.path
    if root.is_dir():
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".png")
    else:
        files = [root] if root.is_file() else []
    if not files:
        parser.error("no input PNGs found")
    code = 0
    if args.expected_count is not None and len(files) != args.expected_count:
        print(f"REVIEW expected {args.expected_count} files, found {len(files)}")
        code = 1
    for path in files:
        name = path.relative_to(root) if root.is_dir() else path.name
        try:
            (w, h), clear, flags = inspect_file(path, args.threshold)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            print(f"ERROR {name} | {exc}")
            code = 2
            continue
        state = "REVIEW" if flags else "PASS"
        print(f"{state} {name} | {w}x{h} | clear {clear:.1%}", *flags, sep=" | ")
        code = max(code, int(bool(flags)))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
