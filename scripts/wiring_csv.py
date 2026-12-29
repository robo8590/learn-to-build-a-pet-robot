"""Rewrite docs/wiring.csv from docs/wiring.json, the single source, after checking it.

    python3 scripts/wiring_csv.py
"""

import csv
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"


def main() -> None:
    data = json.loads((DOCS / "wiring.json").read_text(encoding="utf-8"))
    rows = data["connections"]
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids)), "two connections share an id"
    for row in rows:
        assert row["status"] in data["status_values"], f"{row['id']}: unknown status"
        assert set(row["sources"]) <= set(data["sources"]), f"{row['id']}: unknown source"
    for conflict in data["conflicts"]:
        assert set(conflict["rows"]) <= set(ids), f"{conflict['id']}: unknown connection"
    with (DOCS / "wiring.csv").open("w", newline="", encoding="utf-8") as fh:
        out = csv.DictWriter(fh, list(rows[0]))
        out.writeheader()
        for row in rows:
            flat = {k: "" if v is None else v for k, v in row.items()}
            out.writerow(flat | {"sources": "; ".join(row["sources"])})
    print(f"{len(rows)} connections, {len(data['conflicts'])} conflicts")


if __name__ == "__main__":
    main()
