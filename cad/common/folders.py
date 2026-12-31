"""Where the files go: cad/out/pod, cad/out/rover, cad/out/arm, cad/out/robot."""

from __future__ import annotations

import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")


def folder(part: str, read_first: str) -> str:
    """The folder of one part, with its READ_FIRST.txt."""
    path = os.path.join(OUT, part)
    os.makedirs(path, exist_ok=True)
    with open(os.path.join(path, "READ_FIRST.txt"), "w", encoding="utf-8") as fh:
        fh.write(read_first)
    return path


def clear(path: str, names: tuple) -> None:
    """Deletes what an earlier run wrote: old files must not look valid."""
    for name in names:
        if os.path.exists(os.path.join(path, name)):
            os.remove(os.path.join(path, name))


def sizes(path: str, names: tuple) -> None:
    for name in names:
        print(f"{os.path.getsize(os.path.join(path, name)):9d}  {os.path.join(path, name)}")


def failed(findings: list[str]) -> bool:
    """Prints what is wrong with the numbers. Then nothing may be written."""
    bad = [line.strip() for line in findings if "FAIL" in line]
    if bad:
        print("\n".join(bad) + f"\n{len(bad)} failure(s): nothing written, and the files of the last run are deleted")
    return bool(bad)
