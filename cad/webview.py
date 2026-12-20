"""Generate a standalone 3D viewer for the chassis: cad/out/viewer.html.

    .venv-cad/bin/python cad/webview.py
    open cad/out/viewer.html

One file, no server, no CAD package. Double-click it and Chrome renders the
assembly with the part names, dimensions, material and process (laser cut,
PETG print, bought) attached to every solid, plus the clearance list so the
gaps can be judged rather than guessed.

Everything comes from the same sources as the rest of the project: geometry
from `model.parts()` (the solids the STEP is built from), registry entries
from `params.PARTS`, colours from the registry, and the design checks from
`params.check()`. Nothing is duplicated here.

The payload is inlined as base64: about 23k triangles at 0.25 mm tessellation
tolerance, ~1 MB after base64. three.js is read from cad/vendor/ and inlined
too, so the file works with no network.
"""

from __future__ import annotations

import base64
import json
import os
import re
import time

import numpy as np

import model
import params as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
VENDOR = os.path.join(HERE, "vendor")
VIEWER = os.path.join(OUT, "viewer.html")

TOL = 0.25          # tessellation tolerance, mm
ANG_TOL = 0.3
EXPLODE_SRC = 90.0  # the explode distance model.py --explode uses
NEAR_MM = 8.0       # report pairs closer than this
PREFILTER_MM = 12.0  # AABB margin before paying for an exact distance

CORNER_RE = re.compile(r"_(FL|FR|RL|RR)(?:_|$)")

# Pairs that fit into one another by design. The visual model draws shafts,
# hubs, wheels, carrier pillars and couplings as solid bodies with no bores,
# so the exact distance between them is a modelling artefact, not a
# clearance to improve. They stay in the list, flagged, at the bottom.
MATES = {
    frozenset(("shaft", "hub")),
    frozenset(("shaft", "wheel_L")),
    frozenset(("shaft", "wheel_R")),
    frozenset(("motor", "coupling")),
    frozenset(("carrier_plate", "pi5_board")),
    frozenset(("carrier_plate", "nvme_ssd")),
    frozenset(("speaker_pod", "speaker_driver")),
    frozenset(("mic_pod", "mic_inmp441")),
    # Pan-tilt joints: horns on shafts, servo ears in the pedestal rails /
    # yoke cheek, camera board in the tray pocket -- fits, not gaps.
    frozenset(("mg90s_servo", "pantilt_pedestal")),
    frozenset(("mg90s_servo", "pantilt_yoke")),
    frozenset(("mg90s_servo", "pantilt_tilt_arm")),
    frozenset(("pantilt_tilt_arm", "camera_3")),
    frozenset(("pantilt_yoke", "mg90s_servo")),
    # Display: frame pads meet the panel back at its ear holes; the
    # active-area glass sits on the panel face.
    frozenset(("display_lcd", "display_lcd")),
    # Case/mount: panel in the bezel, carrier against the panel back,
    # dovetail fin in the receiver groove, case sitting on the shoe.
    frozenset(("display_case", "display_lcd")),
    frozenset(("display_case", "carrier_plate")),
    frozenset(("display_lcd", "carrier_plate")),
    frozenset(("display_case", "head_ups")),
    frozenset(("display_case", "speaker_pod")),
    frozenset(("display_case", "mic_pod")),
    frozenset(("head_mount_shoe", "head_mount_receiver")),
    frozenset(("head_mount_shoe", "head_dock")),
    frozenset(("head_mount_shoe", "display_case")),
}


def pid_for(name: str) -> str:
    """Assembly node name -> registry id: motor_RR -> motor, wheel_FL_L -> wheel_L."""
    if name in P.PART_BY_ID:
        return name
    bits = name.split("_")
    for k in range(len(bits) - 1, 0, -1):
        cand = "_".join(bits[:k])
        if cand in P.PART_BY_ID:
            return cand
    if name.startswith("wheel_"):
        return f"wheel_{name.rsplit('_', 1)[1]}"
    return ""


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


def parts_payload(ps, offsets) -> list[dict]:
    out = []
    for (name, solid, color), off in zip(ps, offsets):
        verts, tris = solid.tessellate(TOL, ANG_TOL)
        v = np.array([[p.x, p.y, p.z] for p in verts], dtype=np.float32)
        t = np.array(tris, dtype=np.uint32)
        bb = solid.BoundingBox()
        out.append(
            {
                "n": name,
                "pid": pid_for(name),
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


def clearances(ps) -> tuple[list[list], int]:
    """Exact minimum distance for every pair whose boxes are near each other.

    The AABB filter matters: an exact OCP distance is 0.1 s, and all 1378
    pairs would take over two minutes. The boxes cut that to a few hundred.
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
                pair = frozenset((pid_for(ps[i][0]), pid_for(ps[j][0])))
                near.append([ps[i][0], ps[j][0], round(d, 1), pair in MATES])
    near.sort(key=lambda row: (row[3], row[2]))
    return near, touching


def registry_payload() -> dict:
    return {
        pid: {
            "name": p["name"],
            "qty": p["qty"],
            "dims": p["dims"],
            "purpose": p["purpose"],
            "material": p["material"],
            "process": p["process"],
            "verify": p["verify"],
        }
        for pid, p in P.PART_BY_ID.items()
    }


HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>SPARKY chassis - 3D viewer</title>
<style>
  :root {
    --bg:#0f1317; --panel:#161c22; --line:#2a3540; --text:#e6edf3;
    --muted:#8b9aa8; --accent:#61b0ff; --laser:#f2c14e; --print:#7ac36a;
    --bought:#8a9bb0; --warn:#ff7a6b;
  }
  * { box-sizing:border-box; }
  html,body { margin:0; height:100%; background:var(--bg); color:var(--text);
    font:13px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
    overflow:hidden; }
  canvas { position:fixed; inset:0; width:100%; height:100%; display:block; }
  #leaders { position:fixed; inset:0; width:100%; height:100%;
    pointer-events:none; }
  #labels { position:fixed; inset:0; pointer-events:none; }
  #labels div { position:absolute; pointer-events:auto; cursor:pointer;
    font-size:11px; padding:1px 6px; border-radius:9px; white-space:nowrap;
    background:rgba(16,22,28,.82); border:1px solid var(--line);
    color:var(--text); transform:translate(0,-50%); }
  #labels div:hover, #labels div.sel { border-color:var(--accent);
    color:var(--accent); }
  header { position:fixed; top:0; left:0; right:0; height:44px; display:flex;
    align-items:center; gap:10px; padding:0 14px; z-index:5;
    background:linear-gradient(#0f1317ee,#0f131799 70%,#0f131700);
    pointer-events:none; }
  header > * { pointer-events:auto; }
  .ttl { font-weight:600; letter-spacing:.2px; }
  #meta { color:var(--muted); font-size:12px; }
  .spacer { flex:1; }
  button { background:#1c242c; color:var(--text); border:1px solid var(--line);
    border-radius:7px; padding:5px 9px; font-size:12px; cursor:pointer; }
  button:hover { border-color:var(--accent); color:var(--accent); }
  label.tog { display:flex; align-items:center; gap:5px; color:var(--muted);
    font-size:12px; cursor:pointer; user-select:none; }
  label.tog input { accent-color:var(--accent); }
  input[type=range] { width:110px; accent-color:var(--accent); }
  aside { position:fixed; top:52px; bottom:14px; width:288px; overflow:auto;
    background:var(--panel); border:1px solid var(--line); border-radius:12px;
    padding:12px 13px; z-index:4; }
  #left { left:14px; }
  #right { right:14px; width:320px; }
  aside h2 { font-size:11px; text-transform:uppercase; letter-spacing:.9px;
    color:var(--muted); margin:16px 0 7px; font-weight:600; }
  aside h2:first-child { margin-top:0; }
  .row { display:flex; align-items:center; gap:8px; padding:3px 5px;
    border-radius:6px; cursor:pointer; }
  .row:hover { background:#1e2831; }
  .row.off { opacity:.38; }
  .sw { width:11px; height:11px; border-radius:3px; flex:none;
    box-shadow:inset 0 0 0 1px #0006; }
  .row .nm { flex:1; overflow:hidden; text-overflow:ellipsis;
    white-space:nowrap; }
  .row .qty { color:var(--muted); font-variant-numeric:tabular-nums;
    font-size:11px; }
  .badge { font-size:10px; padding:0 5px; border-radius:6px;
    border:1px solid currentColor; }
  .laser { color:var(--laser); } .print { color:var(--print); }
  .bought { color:var(--bought); }
  .grp { display:flex; align-items:center; gap:7px; margin:10px 0 3px;
    color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.7px; }
  .grp .hits { margin-left:auto; }
  #gaps .row { font-variant-numeric:tabular-nums; font-size:12px; }
  #gaps .row.mate { opacity:.5; }
  #gaps .d { margin-left:auto; color:var(--accent); }
  #gaps .tight { color:var(--warn); }
  .tag { font-size:9px; color:var(--muted); border:1px solid var(--line);
    border-radius:5px; padding:0 4px; text-transform:uppercase;
    letter-spacing:.4px; }
  pre#notes { margin:0; white-space:pre-wrap; font-size:11px; color:#b9c6d2;
    font-family:ui-monospace,SFMono-Regular,Menlo,monospace; }
  #inspector .node { font-family:ui-monospace,SFMono-Regular,Menlo,monospace;
    font-size:12px; color:var(--accent); }
  #inspector h3 { margin:2px 0 8px; font-size:15px; }
  #inspector dl { display:grid; grid-template-columns:76px 1fr; gap:3px 8px;
    margin:0 0 10px; }
  #inspector dt { color:var(--muted); font-size:11px; text-transform:uppercase;
    letter-spacing:.5px; padding-top:2px; }
  #inspector dd { margin:0; }
  #inspector .sep { height:1px; background:var(--line); margin:11px 0; }
  .muted { color:var(--muted); }
  .warn { color:var(--warn); }
  #hint { position:fixed; bottom:14px; left:50%; transform:translateX(-50%);
    color:var(--muted); font-size:11px; background:#0f1317cc; padding:4px 10px;
    border-radius:8px; z-index:3; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<svg id="leaders"></svg>
<div id="labels"></div>

<header>
  <span class="ttl">SPARKY chassis</span>
  <span id="meta">__META__</span>
  <span class="spacer"></span>
  <button data-view="iso">iso</button>
  <button data-view="front">front</button>
  <button data-view="side">side</button>
  <button data-view="top">top</button>
  <label class="tog"><input type="checkbox" id="labelsTog" checked> labels</label>
  <label class="tog"><input type="checkbox" id="shellTog"> hide shell</label>
  <label class="tog">explode <input type="range" id="explode" min="0" max="120"
    step="1" value="0"></label>
</header>

<aside id="left">
  <h2>Parts &mdash; click to show / hide</h2>
  <div id="legend"></div>
  <h2>Gaps under __NEAR__ mm <span id="gapnum" class="muted"></span></h2>
  <div id="gaps"></div>
  <h2>Design checks</h2>
  <pre id="notes"></pre>
</aside>

<aside id="right">
  <div id="inspector"><p class="muted">Click a part in the model or a label
  to inspect it. Shift-click a second part to measure the gap between
  them.</p></div>
</aside>

<div id="hint">drag orbit &middot; wheel zoom &middot; right-drag pan &middot;
click select &middot; L labels &middot; H hide shell &middot; Esc clear</div>

<script>__THREE__</script>
<script>__ORBIT__</script>
<script>
const DATA = __DATA__;

const canvas = document.getElementById('c');

// A blank canvas is the one failure nobody can debug, so any startup error is
// written where the inspector would be.
function fail(what, err) {
  document.getElementById('inspector').innerHTML =
    '<p class="warn">' + what + ': ' + (err && err.message ? err.message : err)
    + '</p><p class="muted">This page needs WebGL. Chrome and Safari both work;'
    + ' if it still fails, the message above names the reason.</p>';
}
window.addEventListener('error', e => fail('Script error', e.message));

let renderer;
try {
  renderer = new THREE.WebGLRenderer({canvas, antialias: true});
} catch (err) {
  fail('WebGL did not start', err);
  throw err;
}
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0f1317);

const camera = new THREE.PerspectiveCamera(34, 1, 1, 8000);
const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;

scene.add(new THREE.HemisphereLight(0xffffff, 0x2c3a46, 1.55));
const key = new THREE.DirectionalLight(0xffffff, 1.25);
key.position.set(420, 700, 560);
scene.add(key);
const fill = new THREE.DirectionalLight(0xffffff, 0.55);
fill.position.set(-500, 260, -420);
scene.add(fill);

const group = new THREE.Group();
group.rotation.x = -Math.PI / 2;   // model is Z-up, three.js is Y-up
scene.add(group);

const grid = new THREE.GridHelper(1400, 28, 0x2a3540, 0x1b232b);
scene.add(grid);

// ---------------------------------------------------------------- geometry
function bytes(s) {
  const bin = atob(s), u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  return u8;
}

const meshes = [], byName = new Map();
for (const p of DATA.parts) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(
    new Float32Array(bytes(p.v).buffer), 3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(bytes(p.t).buffer), 1));
  g.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(p.c[0], p.c[1], p.c[2]),
    metalness: 0.12, roughness: 0.62, side: THREE.DoubleSide,
    transparent: true, opacity: 1
  });
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = p.n;
  mesh.userData.part = p;
  mesh.position.set(0, 0, 0);
  group.add(mesh);
  meshes.push(mesh);
  byName.set(p.n, mesh);
}

const bounds = new THREE.Box3();
for (const m of meshes) bounds.expandByObject(m);

// ------------------------------------------------------------------ camera
function modelBox() {
  const b = new THREE.Box3();
  const list = selection.length ? selection.map(n => byName.get(n)) : meshes;
  for (const m of list) {
    if (!m || !m.visible) continue;
    const p = m.userData.part;
    b.expandByPoint(new THREE.Vector3(p.mn[0], p.mn[1], p.mn[2]).add(m.position));
    b.expandByPoint(new THREE.Vector3(p.mx[0], p.mx[1], p.mx[2]).add(m.position));
  }
  return b.isEmpty() ? bounds.clone() : b;
}

function frame(dir, pad) {
  group.updateMatrixWorld(true);
  const box = modelBox().applyMatrix4(group.matrixWorld);
  const target = box.getCenter(new THREE.Vector3());
  const radius = box.getSize(new THREE.Vector3()).length() / 2;
  const d = radius / Math.sin(THREE.MathUtils.degToRad(camera.fov / 2)) * (pad || 1.05);
  camera.position.copy(target).add(dir.clone().normalize().multiplyScalar(d));
  controls.target.copy(target);
  controls.update();
}

const VIEWS = {
  iso: new THREE.Vector3(1, 0.78, 1),
  front: new THREE.Vector3(1, 0.12, 0.0001),
  side: new THREE.Vector3(0.0001, 0.12, 1),
  top: new THREE.Vector3(0.0001, 1, 0.0001)
};

// --------------------------------------------------------------- selection
let selection = [];
const shellPids = new Set(['base_plate', 'upper_plate', 'standoff']);

function applyXray() {
  const active = selection.length > 0;
  for (const m of meshes) {
    const p = m.userData.part;
    const sel = selection.includes(p.n);
    const on = active ? (sel ? 1 : 0.10) : 1;
    m.material.opacity = on;
    m.material.emissive.setRGB(0, 0, 0);
    m.material.depthWrite = on > 0.5;
    if (sel) m.material.emissive.setRGB(p.c[0] * 0.30, p.c[1] * 0.30, p.c[2] * 0.30);
  }
}

function select(names, additive) {
  if (!additive) selection = [];
  for (const n of names) {
    const i = selection.indexOf(n);
    if (i >= 0) selection.splice(i, 1); else selection.push(n);
  }
  applyXray();
  renderInspector();
  syncLabelSelection();
}

function renderInspector() {
  const box = document.getElementById('inspector');
  if (!selection.length) {
    const e = DATA.meta.envelope;
    box.innerHTML = '<p class="muted">Click a part in the model or a label to '
      + 'inspect it. Shift-click a second part to measure the gap between them.'
      + '</p><div class="sep"></div>'
      + '<dl><dt>Envelope</dt><dd>' + e[0].toFixed(0) + ' &times; '
      + e[1].toFixed(0) + ' &times; ' + e[2].toFixed(0)
      + ' mm (x / y / z)</dd><dt>Parts</dt><dd>' + DATA.parts.length
      + ' solids, ' + DATA.meta.tris + ' triangles</dd></dl>';
    return;
  }
  let html = '';
  for (const name of selection) {
    const p = byName.get(name).userData.part;
    const r = DATA.registry[p.pid] || {};
    const dx = (p.mx[0] - p.mn[0]), dy = (p.mx[1] - p.mn[1]), dz = (p.mx[2] - p.mn[2]);
    const badge = r.process ? '<span class="badge ' + r.process + '">' + r.process
      + '</span>' : '';
    html += '<div class="node">' + name + (p.corner ? ' &middot; ' + p.corner : '')
      + '</div><h3>' + (r.name || name) + '</h3><dl>'
      + '<dt>Make</dt><dd>' + badge
      + (r.material ? ' <span class="muted">' + r.material + '</span>' : '') + '</dd>'
      + '<dt>Dims</dt><dd>' + (r.dims || '-') + (r.verify
        ? ' <span class="warn">VERIFY</span>' : '') + '</dd>'
      + '<dt>Qty</dt><dd>' + (r.qty || '1') + ' total</dd>'
      + '<dt>Purpose</dt><dd>' + (r.purpose || '-') + '</dd>'
      + '<dt>Box</dt><dd>' + dx.toFixed(1) + ' &times; ' + dy.toFixed(1) + ' &times; '
      + dz.toFixed(1) + ' mm</dd>'
      + '<dt>Height</dt><dd>Z ' + p.mn[2].toFixed(1) + ' to ' + p.mx[2].toFixed(1)
      + ' mm</dd></dl>';
  }
  if (selection.length === 2) {
    const [a, b] = selection.slice().sort();
    const hit = DATA.clearances.find(c => (c[0] === selection[0] && c[1] === selection[1])
      || (c[0] === selection[1] && c[1] === selection[0]));
    const gap = hit ? hit[2] : null;
    html += '<div class="sep"></div><dl><dt>Gap</dt><dd>'
      + (gap === null ? '<span class="muted">over ' + DATA.meta.near
        + ' mm (mates excluded)</span>' : '<strong>' + gap + ' mm</strong> minimum '
        + 'between the two solids') + '</dd></dl>';
    box.innerHTML = html;
    return;
  }
  if (selection.length > 2) {
    html += '<div class="sep"></div><p class="muted">' + selection.length
      + ' parts selected.</p>';
  }
  box.innerHTML = html;
}

// ------------------------------------------------------------------- labels
const labelEl = document.getElementById('labels');
const svg = document.getElementById('leaders');
const labelDivs = new Map(), leaderLines = new Map();
for (const p of DATA.parts) {
  const d = document.createElement('div');
  d.textContent = p.n;
  d.dataset.name = p.n;
  d.addEventListener('click', e => { e.stopPropagation(); select([p.n], e.shiftKey); });
  d.style.display = 'none';
  labelEl.appendChild(d);
  labelDivs.set(p.n, d);
  const ln = document.createElementNS('http://www.w3.org/2000/svg', 'line');
  ln.setAttribute('stroke', '#4d6070');
  ln.setAttribute('stroke-width', '1');
  ln.style.display = 'none';
  svg.appendChild(ln);
  leaderLines.set(p.n, ln);
}

function syncLabelSelection() {
  for (const [name, d] of labelDivs) {
    d.classList.toggle('sel', selection.includes(name));
  }
}

let labelsOn = true;

function updateLabels() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!labelsOn) {
    for (const [, d] of labelDivs) d.style.display = 'none';
    for (const [, l] of leaderLines) l.style.display = 'none';
    return;
  }
  const cols = {left: [], right: []};
  for (const m of meshes) {
    if (!m.visible) continue;
    const p = m.userData.part;
    const a = new THREE.Vector3(
      (p.mn[0] + p.mx[0]) / 2 + p.off[0] * explodeT,
      (p.mn[1] + p.mx[1]) / 2 + p.off[1] * explodeT,
      (p.mn[2] + p.mx[2]) / 2 + p.off[2] * explodeT);
    group.localToWorld(a);
    const v = a.clone().project(camera);
    if (v.z > 1) { labelDivs.get(p.n).style.display = 'none';
      leaderLines.get(p.n).style.display = 'none'; continue; }
    const x = (v.x * 0.5 + 0.5) * w, y = (-v.y * 0.5 + 0.5) * h;
    if (x < -80 || x > w + 80 || y < -40 || y > h + 40) {
      labelDivs.get(p.n).style.display = 'none';
      leaderLines.get(p.n).style.display = 'none';
      continue;
    }
    const side = x < w / 2 ? 'left' : 'right';
    cols[side].push({name: p.n, ax: x, ay: y});
  }
  for (const side of ['left', 'right']) {
    const list = cols[side].sort((a, b) => a.ay - b.ay);
    const step = 17, top = 56, bottom = h - 26;
    // two passes: clamp into range, then push apart downward
    let prev = top - step;
    for (const it of list) {
      it.ly = Math.max(top, Math.min(bottom, it.ay));
      it.ly = Math.max(it.ly, prev + step);
      prev = it.ly;
    }
    // anything that fell off the bottom is spread back up
    let next = bottom + step;
    for (let i = list.length - 1; i >= 0; i--) {
      list[i].ly = Math.min(list[i].ly, next - step);
      next = list[i].ly;
    }
    const xEdge = side === 'left' ? 312 : w - 336;
    for (const it of list) {
      const d = labelDivs.get(it.name), ln = leaderLines.get(it.name);
      const lx = side === 'left' ? xEdge : xEdge - d.offsetWidth;
      d.style.display = '';
      d.style.left = lx + 'px';
      d.style.top = it.ly + 'px';
      ln.style.display = '';
      ln.setAttribute('x1', it.ax);
      ln.setAttribute('y1', it.ay);
      ln.setAttribute('x2', side === 'left' ? lx + d.offsetWidth : lx);
      ln.setAttribute('y2', it.ly);
    }
  }
}

// ------------------------------------------------------------------ legend
const PROC = {laser: 'laser cut', print: 'PETG print', bought: 'bought'};
const legend = document.getElementById('legend');
const legendRows = new Map();
for (const proc of ['laser', 'print', 'bought']) {
  const ids = Object.keys(DATA.registry).filter(id => DATA.registry[id].process === proc);
  if (!ids.length) continue;
  const g = document.createElement('div');
  g.className = 'grp';
  g.innerHTML = '<span>' + PROC[proc] + '</span><span class="hits">'
    + ids.length + ' types</span>';
  legend.appendChild(g);
  for (const id of ids) {
    const r = DATA.registry[id];
    const row = document.createElement('div');
    row.className = 'row';
    const col = (DATA.parts.find(p => p.pid === id) || {c: [0.5, 0.5, 0.5]}).c;
    row.innerHTML = '<span class="sw" style="background:rgb('
      + col.map(c => Math.round(c * 255)).join(',') + ')"></span>'
      + '<span class="nm">' + r.name + '</span>'
      + '<span class="qty">&times;' + r.qty + '</span>';
    row.addEventListener('click', () => {
      const members = meshes.filter(m => m.userData.part.pid === id);
      const anyOn = members.some(m => m.visible);
      for (const m of members) m.visible = !anyOn;
      row.classList.toggle('off', anyOn);
    });
    legend.appendChild(row);
    legendRows.set(id, row);
  }
}

// -------------------------------------------------------------------- gaps
const gapsEl = document.getElementById('gaps');
let matedCount = 0;
for (const [a, b, d, mated] of DATA.clearances) {
  if (mated) matedCount++;
  const row = document.createElement('div');
  row.className = 'row' + (mated ? ' mate' : '');
  row.innerHTML = '<span class="nm">' + a + ' &harr; ' + b + '</span>'
    + (mated ? '<span class="tag">mate</span>' : '')
    + '<span class="d' + (d < 2 && !mated ? ' tight' : '') + '">'
    + d.toFixed(1) + '</span>';
  row.addEventListener('click', () => {
    selection = [a, b];
    applyXray(); renderInspector(); syncLabelSelection();
    frame(VIEWS.iso, 1.15);
  });
  gapsEl.appendChild(row);
}
document.getElementById('gapnum').textContent = DATA.clearances.length + ' pairs, '
  + matedCount + ' mated';
if (!DATA.clearances.length) {
  gapsEl.innerHTML = '<p class="muted">Nothing closer than ' + DATA.meta.near + ' mm.</p>';
}

document.getElementById('notes').textContent = DATA.notes.join('\\n');

// ----------------------------------------------------------------- explode
let explodeT = 0;
const explode = document.getElementById('explode');
explode.addEventListener('input', () => {
  explodeT = Number(explode.value);
  for (const m of meshes) {
    const p = m.userData.part;
    m.position.set(p.off[0] * explodeT, p.off[1] * explodeT, p.off[2] * explodeT);
  }
});

// ------------------------------------------------------------------ toggles
const labelsTog = document.getElementById('labelsTog');
labelsTog.addEventListener('change', () => { labelsOn = labelsTog.checked; });

const shellTog = document.getElementById('shellTog');
shellTog.addEventListener('change', () => {
  for (const m of meshes) {
    const p = m.userData.part;
    if (shellPids.has(p.pid)) m.visible = !shellTog.checked;
  }
});

for (const btn of document.querySelectorAll('[data-view]')) {
  btn.addEventListener('click', () => frame(VIEWS[btn.dataset.view]));
}

// ------------------------------------------------------------------- picking
const ray = new THREE.Raycaster();
const ptr = new THREE.Vector2();
let down = null;

canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerup', e => {
  if (!down) return;
  const moved = Math.hypot(e.clientX - down[0], e.clientY - down[1]);
  down = null;
  if (moved > 4) return;
  ptr.x = (e.clientX / canvas.clientWidth) * 2 - 1;
  ptr.y = -(e.clientY / canvas.clientHeight) * 2 + 1;
  ray.setFromCamera(ptr, camera);
  const hits = ray.intersectObjects(meshes.filter(m => m.visible), false);
  if (!hits.length) { select([], false); return; }
  select([hits[0].object.name], e.shiftKey);
});

window.addEventListener('keydown', e => {
  if (e.key === 'Escape') { select([], false); }
  if (e.key === 'l' || e.key === 'L') {
    labelsTog.checked = !labelsTog.checked; labelsOn = labelsTog.checked;
  }
  if (e.key === 'h' || e.key === 'H') {
    shellTog.checked = !shellTog.checked;
    shellTog.dispatchEvent(new Event('change'));
  }
});

// -------------------------------------------------------------------- render
function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}

window.addEventListener('resize', resize);
resize();
renderInspector();
frame(VIEWS.iso);
renderer.setAnimationLoop(() => {
  controls.update();
  renderer.render(scene, camera);
  updateLabels();
});
</script>
</body>
</html>
"""


def build() -> None:
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)

    base = model.parts(0.0)
    exploded = model.parts(EXPLODE_SRC)
    offsets = explode_offsets(base, exploded)
    parts = parts_payload(base, offsets)
    print(f"  tessellated {len(parts)} parts ({time.time() - t0:.0f}s)")

    near, touching = clearances(base)
    print(f"  clearances: {len(near)} pairs < {NEAR_MM:g} mm, "
          f"{touching} touching pairs excluded ({time.time() - t0:.0f}s)")

    tricount = sum(len(base64.b64decode(p["t"])) // 12 for p in parts)
    envelope = [
        round(max(p["mx"][i] for p in parts) - min(p["mn"][i] for p in parts), 1)
        for i in range(3)
    ]
    meta = {
        "near": NEAR_MM,
        "tris": f"{tricount:,}",
        "envelope": envelope,
        "built": time.strftime("%Y-%m-%d %H:%M"),
    }

    data = {
        "parts": parts,
        "registry": registry_payload(),
        "clearances": near,
        "notes": P.check(),
        "meta": meta,
    }

    html = (
        HTML.replace("__META__",
                     f"{len(parts)} solids &middot; {meta['tris']} tris &middot; "
                     f"built {meta['built']}")
        .replace("__NEAR__", f"{NEAR_MM:g}")
        .replace("__THREE__", _read("three-0.147.0.min.js"))
        .replace("__ORBIT__", _read("OrbitControls-0.147.0.js"))
        .replace("__DATA__", json.dumps(data, separators=(",", ":")))
    )

    with open(VIEWER, "w") as fh:
        fh.write(html)

    print(f"  {os.path.getsize(VIEWER):,d}  {VIEWER}")
    print(f"  open {VIEWER}   ({time.time() - t0:.0f}s total)")


def _read(name: str) -> str:
    with open(os.path.join(VENDOR, name)) as fh:
        return fh.read()


if __name__ == "__main__":
    build()
