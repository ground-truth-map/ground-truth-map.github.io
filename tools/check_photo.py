#!/usr/bin/env python3
"""Fail if a JPEG under photos/ is too big or carries metadata other than a GPS position. Stdlib only.

    python3 tools/check_photo.py photos/<city>/<name>.jpg ...
"""
import struct
import sys

# Exif tags that say nothing about who took the photo, with what, or when.
ALLOWED = {
    "image": {0x0112, 0x011A, 0x011B, 0x0128, 0x0213, 0x8769, 0x8825},
    "exif": {0x9000, 0x9101, 0xA000, 0xA001, 0xA002, 0xA003, 0xA406},
    "gps": {0, 1, 2, 3, 4, 5, 6, 16, 17},
}
POINTERS = {0x8769: "exif", 0x8825: "gps"}


def tags(tiff):
    """Return problems found in one Exif TIFF block."""
    order = {b"II": "<", b"MM": ">"}[tiff[:2]]
    read = lambda fmt, at: struct.unpack_from(order + fmt, tiff, at)[0]
    problems, queue = [], [("image", read("I", 4))]
    for kind, at in queue:
        count = read("H", at)
        for n in range(count):
            entry = at + 2 + 12 * n
            tag = read("H", entry)
            if tag not in ALLOWED[kind]:
                problems.append(f"{kind} tag 0x{tag:04X}")
            elif kind == "image" and tag in POINTERS:
                queue.append((POINTERS[tag], read("I", entry + 8)))
        if kind == "image" and read("I", at + 2 + 12 * count):
            problems.append("embedded thumbnail (it can show unblurred faces)")
    return problems


def check(data):
    if data[:2] != b"\xff\xd8":
        return ["not a JPEG"]
    problems = ["over 800 KB"] if len(data) > 800_000 else []
    at = 2
    while at + 4 <= len(data) and data[at] == 0xFF and data[at + 1] != 0xDA:
        marker, size = data[at + 1], struct.unpack_from(">H", data, at + 2)[0]
        body = data[at + 4:at + 2 + size]
        if marker == 0xE1 and body.startswith(b"Exif\0\0"):
            problems += tags(body[6:])
        elif marker in (0xE1, 0xED, 0xFE):
            problems.append("XMP, IPTC or comment block")
        at += 2 + size
    if not data.rstrip(b"\0").endswith(b"\xff\xd9"):
        problems.append("data after the end of the image")
    return problems


if __name__ == "__main__":
    failed = False
    for path in sys.argv[1:]:
        try:
            with open(path, "rb") as file:
                problems = check(file.read())
        except (KeyError, struct.error):
            problems = ["unreadable metadata"]
        for problem in problems:
            print(f"ERROR: {path}: {problem}; prepare it with tools/blur_faces.swift")
            failed = True
    sys.exit(failed)
