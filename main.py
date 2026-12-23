"""The Flowerpot Did It.

A wordless picture for make.fun's "Cat Crime Scene: Wordless Comedy"
bounty. A huge orange house cat sits like royalty on a sunlit
windowsill, chin lifted, eyes half-open in a smug deadpan glance at
the viewer, one muddy front paw raised in a regal wave, a single red
flower tucked behind one ear like a trophy. Beside it a terracotta
flowerpot lies overturned and cracked, dark soil spilled in a wide
fan, an uprooted plant sprawled with its roots showing, and a trail
of muddy pawprints leads from the pot straight to the cat. No words
anywhere: the denial and the evidence carry the joke in one glance.

The painting ships beside this program as entry.jpg (1024 by 1024).
This program validates those bytes against the gate and writes them
unchanged to /output/entry.png on every run, deterministically.
Stdlib only, offline.
"""

import os

MAX_BYTES = 1_048_576


def picture_path() -> str:
    """The shipped painting sits beside this program in the repo."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.jpg")


def load_picture(path: str) -> bytes:
    """Hold the painting to the gate: whole JPEG, at most 1 MiB."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 4:
        raise ValueError("entry.jpg is too short to be a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg is {len(data)} bytes, over 1 MiB")
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("entry.jpg does not start with a JPEG header")
    if not data.endswith(b"\xff\xd9"):
        raise ValueError("entry.jpg does not end with a JPEG trailer")
    width, height = jpeg_size(data)
    if (width, height) != (1024, 1024):
        raise ValueError(f"entry.jpg is {width}x{height}, not 1024x1024")
    return data


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from the JPEG start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("entry.jpg has a broken JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + seg_len
    raise ValueError("entry.jpg has no JPEG start-of-frame segment")


def main() -> None:
    data = load_picture(picture_path())
    folder = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
