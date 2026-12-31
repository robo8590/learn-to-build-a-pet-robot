"""Rewrite docs/wiring.csv from docs/wiring.json, the single source, after checking it.

    python3 scripts/wiring_csv.py
"""

import csv
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"


def problems(data: dict) -> list[str]:
    rows = data["connections"]
    ids = [row["id"] for row in rows]
    out = [f"{i}: two connections share this id" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for row in rows:
        if list(row) != list(rows[0]):
            out.append(f"{row['id']}: other fields than the first row")
        if row["status"] not in data["status_values"]:
            out.append(f"{row['id']}: unknown status {row['status']}")
        out += [f"{row['id']}: unknown source {s}" for s in row["sources"] if s not in data["sources"]]
    for conflict in data["conflicts"]:
        out += [f"{conflict['id']}: unknown connection {i}" for i in conflict["rows"] if i not in ids]
    return out


def main() -> None:
    data = json.loads((DOCS / "wiring.json").read_text(encoding="utf-8"))
    if wrong := problems(data):
        raise SystemExit("wiring.json is wrong, wiring.csv was not written:\n  " + "\n  ".join(wrong))
    rows = data["connections"]
    with (DOCS / "wiring.csv").open("w", newline="", encoding="utf-8") as fh:
        out = csv.DictWriter(fh, list(rows[0]))
        out.writeheader()
        for row in rows:
            flat = {k: "" if v is None else v for k, v in row.items()}
            out.writerow(flat | {"sources": "; ".join(row["sources"])})
    print(f"{len(rows)} connections, {len(data['conflicts'])} conflicts")


if __name__ == "__main__":
    main()
