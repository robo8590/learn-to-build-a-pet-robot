"""Rewrite the wiring.csv of pod, rover and arm, each from the wiring.json beside it, after checking them.

    python3 scripts/wiring_csv.py
"""

import csv
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
PARTS = {"pod": DOCS / "pod/details", "rover": DOCS / "rover/details", "arm": DOCS / "arm"}


def load() -> dict[str, dict]:
    return {part: json.loads((folder / "wiring.json").read_text(encoding="utf-8")) for part, folder in PARTS.items()}


def problems(tables: dict[str, dict]) -> list[str]:
    """An id counts once in all tables together: conflicts and the CAD's cables.py files name connections of any part."""
    ids = [row["id"] for data in tables.values() for row in data["connections"]]
    fields = list(tables["pod"]["connections"][0])
    out = [f"{i}: two connections share this id" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for part, data in tables.items():
        for row in data["connections"]:
            if list(row) != fields:
                out.append(f"{row['id']}: other fields than the first row")
            if row["area"] != part:
                out.append(f"{row['id']}: area {row['area']} in the table of {part}")
            if row["status"] not in data["status_values"]:
                out.append(f"{row['id']}: unknown status {row['status']}")
            out += [f"{row['id']}: unknown source {s}" for s in row["sources"] if s not in data["sources"]]
        for conflict in data["conflicts"]:
            out += [f"{conflict['id']}: unknown connection {i}" for i in conflict["rows"] if i not in ids]
    return out


def main() -> None:
    tables = load()
    if wrong := problems(tables):
        raise SystemExit("A wiring.json is wrong, no wiring.csv was written:\n  " + "\n  ".join(wrong))
    for part, data in tables.items():
        rows = data["connections"]
        with (PARTS[part] / "wiring.csv").open("w", newline="", encoding="utf-8") as fh:
            out = csv.DictWriter(fh, list(rows[0]))
            out.writeheader()
            for row in rows:
                flat = {k: "" if v is None else v for k, v in row.items()}
                out.writerow(flat | {"sources": "; ".join(row["sources"])})
        print(f"{part}: {len(rows)} connections, {len(data['conflicts'])} conflicts")


if __name__ == "__main__":
    main()
