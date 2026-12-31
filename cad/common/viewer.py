"""A standalone 3D viewer: one HTML file, no server, no CAD package.

Double-click it and Chrome renders the assembly; click any solid (or its row in the
Parts list) to inspect its name, dimensions, material and process (laser cut, PETG
print, official file, bought), plus the clearance list so the gaps can be judged
rather than guessed. There are deliberately no floating labels: selection is the label.

Everything comes from its caller: the solids that also make the STEP file, the parts
list, the findings of the numbers. The page itself is viewer.html. three.js is read from
common/vendor and put into the file, so it works with no network.
"""

from __future__ import annotations

import base64
import json
import os
import re
import time

import numpy as np

from common.registry import part_type

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")

TOL = 0.25          # tessellation tolerance, mm
ANG_TOL = 0.3
EXPLODE_SRC = 90.0  # the distance of an exploded view
NEAR_MM = 8.0       # report pairs closer than this
PREFILTER_MM = 12.0  # AABB margin before paying for an exact distance

CORNER_RE = re.compile(r"_(FL|FR|RL|RR)(?:_|$)")


def corner(name: str) -> str:
    m = CORNER_RE.search(name)
    return m.group(1) if m else ""


def b64(arr: np.ndarray) -> str:
    return base64.b64encode(arr.tobytes()).decode("ascii")


def _aabb_gap(a, b) -> float:
    dx = max(a.xmin - b.xmax, b.xmin - a.xmax, 0.0)
    dy = max(a.ymin - b.ymax, b.ymin - a.ymax, 0.0)
    dz = max(a.zmin - b.zmax, b.zmin - a.zmax, 0.0)
    return (dx * dx + dy * dy + dz * dz) ** 0.5


def parts_payload(ps, offsets, known) -> list[dict]:
    out = []
    for (name, solid, color), off in zip(ps, offsets):
        verts, tris = solid.tessellate(TOL, ANG_TOL)
        v = np.array([[p.x, p.y, p.z] for p in verts], dtype=np.float32)
        t = np.array(tris, dtype=np.uint32)
        bb = solid.BoundingBox()
        out.append(
            {
                "n": name,
                "pid": part_type(name, known),
                "corner": corner(name),
                "c": [round(c, 3) for c in color],
                "v": b64(v),
                "t": b64(t),
                "mn": [round(bb.xmin, 2), round(bb.ymin, 2), round(bb.zmin, 2)],
                "mx": [round(bb.xmax, 2), round(bb.ymax, 2), round(bb.zmax, 2)],
                "off": [round(x, 3) for x in off],
            }
        )
    return out


def explode_offsets(base, exploded) -> list[tuple[float, float, float]]:
    """Per-part translation, in model axes, for one mm of explode distance."""
    out = []
    for (n0, s0, _), (n1, s1, _) in zip(base, exploded):
        assert n0 == n1, f"part order changed between builds: {n0} vs {n1}"
        b0, b1 = s0.BoundingBox(), s1.BoundingBox()
        out.append(
            (
                (b1.xmin + b1.xmax - b0.xmin - b0.xmax) / 2.0 / EXPLODE_SRC,
                (b1.ymin + b1.ymax - b0.ymin - b0.ymax) / 2.0 / EXPLODE_SRC,
                (b1.zmin + b1.zmax - b0.zmin - b0.zmax) / 2.0 / EXPLODE_SRC,
            )
        )
    return out


def clearances(ps, known, mates) -> tuple[list[list], int]:
    """Exact minimum distance for every pair whose boxes are near each other.

    The AABB filter matters: an exact OCP distance is 0.1 s, and all
    pairs would take many minutes. The boxes cut that to a few hundred.
    """
    boxes = [s.BoundingBox() for _, s, _ in ps]
    touching = 0
    near = []
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            if _aabb_gap(boxes[i], boxes[j]) > PREFILTER_MM:
                continue
            d = ps[i][1].distance(ps[j][1])
            if d <= 0.05:
                touching += 1
            elif d <= NEAR_MM:
                pair = frozenset((part_type(ps[i][0], known), part_type(ps[j][0], known)))
                near.append([ps[i][0], ps[j][0], round(d, 1), pair in mates])
    near.sort(key=lambda row: (row[3], row[2]))
    return near, touching


def cables_payload(cables: list[dict]) -> list[dict]:
    """Pictures of the cables. They are not parts: no gaps, no printing, no STEP."""
    out = []
    for c in cables:
        verts, tris, base = [], [], 0
        for v, t in c["meshes"]:
            verts.append(v)
            tris.append(t + base)
            base += len(v)
        v = np.vstack(verts).astype(np.float32)
        out.append({k: c[k] for k in ("id", "name", "src", "dst", "kind", "state", "length", "wires", "checked", "note")}
                   | {"n": "cable_" + c["id"], "c": [round(x, 3) for x in c["colour"]],
                      "v": b64(v), "t": b64(np.vstack(tris).astype(np.uint32)),
                      "mn": [round(float(x), 2) for x in v.min(0)], "mx": [round(float(x), 2) for x in v.max(0)], "off": [0, 0, 0]})
    return out


def registry_payload(known: dict, hold: dict[str, str]) -> dict:
    """`hold` = id -> why nothing may be done with this part yet."""
    return {
        pid: {
            "name": p["name"],
            "qty": p["qty"],
            "dims": p["dims"],
            "purpose": p["purpose"],
            "material": p["material"],
            "process": p["process"],
            "verify": p["verify"],
            "hold": hold.get(pid, ""),
            "arm": p["on_hold"],
        }
        for pid, p in known.items()
    }


def build(path: str, title: str, model, known: dict, mates: set, cables: list[dict], notes: list[str], hold: dict[str, str],
          shell: tuple, cable_note: str = "") -> None:
    """`model(explode)` gives the solids. `mates` = pairs that fit into one another by
    design; `shell` = what the button "hide shell" takes away."""
    t0 = time.time()
    base = model(0.0)
    parts = parts_payload(base, explode_offsets(base, model(EXPLODE_SRC)), known)
    near, touching = clearances(base, known, mates)
    print(f"  {len(parts)} parts; {len(near)} pairs closer than {NEAR_MM:g} mm, {touching} touching pairs left out")
    tris = f"{sum(len(base64.b64decode(p['t'])) // 12 for p in parts):,}"
    data = {
        "parts": parts,
        "cables": cables_payload(cables),
        "cableNote": cable_note,
        "shell": list(shell),
        "registry": registry_payload(known, hold),
        "clearances": near,
        "notes": notes,
        "meta": {"near": NEAR_MM, "tris": tris, "built": time.strftime("%Y-%m-%d %H:%M"),
                 "envelope": [round(max(p["mx"][i] for p in parts) - min(p["mn"][i] for p in parts), 1) for i in range(3)]},
    }
    html = (
        _read(HERE, "viewer.html").replace("__TITLE__", title)
        .replace("__META__", f"{len(parts)} solids &middot; {tris} tris &middot; built {data['meta']['built']}")
        .replace("__NEAR__", f"{NEAR_MM:g}")
        .replace("__THREE__", _read(VENDOR, "three-0.147.0.min.js"))
        .replace("__ORBIT__", _read(VENDOR, "OrbitControls-0.147.0.js"))
        .replace("__DATA__", json.dumps(data, separators=(",", ":")))
    )
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"{os.path.getsize(path):9d}  {path}   ({time.time() - t0:.0f} s)")


def _read(folder: str, name: str) -> str:
    with open(os.path.join(folder, name), encoding="utf-8") as fh:
        return fh.read()
