# Chassis CAD

Two flat plates, four 37 mm L-brackets, four standoffs. The design is
deliberately boring: it is the construction every proven 4WD rover uses, and it
is the only one that survives contact with a laser shop and a drill.

```
cad/
  params.py      every dimension, one place, with proof tags
  geometry.py    pure-python feature list (holes, slots, outlines)
  dxfwrite.py    DXF R12 writer for laser / waterjet
  pdfwrite.py    tiny PDF writer (millimetres in, millimetres out)
  template.py    the 1:1 sheets, the Z-section stack and the parts legend
  build.py       renders the 2D manufacturing set into cad/out/
  model.py       3D assembly with CadQuery, for looking at the robot
  webview.py     that assembly as one interactive HTML page (click a part to inspect it)
  vendor/        three.js, inlined into viewer.html so it works offline
```

Two workflows. The manufacturing files need nothing installed:

```sh
python3 cad/build.py
```

```
cad/out/template.pdf             7 sheets: 1-5 at 1:1, sheet 6 parts legend, sheet 7 overview at 1:3, print and check by hand
cad/out/sheet_1_base_plate.dxf   send to the laser shop
cad/out/sheet_2_upper_plate.dxf  send to the laser shop
cad/out/manifest.txt             cut list + hardware, for the quote
```

The 3D view needs CadQuery in its own venv, because the OCP kernel is a
400 MB dependency that the 2D pipeline must not inherit:

```sh
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 \
    -m venv .venv-cad
.venv-cad/bin/pip install "llvmlite==0.45.1" "numba==0.62.1"
.venv-cad/bin/pip install cadquery
.venv-cad/bin/python cad/model.py --explode
```

```
cad/out/assembly.step            full assembly, opens in any CAD package
cad/out/assembly.stl             mesh, opens in any slicer or viewer
cad/out/assembly_exploded.step   parts pulled apart along their assembly axes
cad/out/viewer.html              interactive 3D; click a part (or its Parts-list row) to inspect it
```

`cad/out/` is git-ignored: these are generated artefacts. Regenerate them
locally with the commands above, and only force-add them
(`git add -f cad/out/...`) once the CAD design is declared ready.

**Viewing: open `cad/out/viewer.html` in a browser.**

```sh
.venv-cad/bin/python cad/webview.py   # regenerate, ~15 s
open cad/out/viewer.html
```

To look at it from a phone, tablet or another machine on the same Wi-Fi, serve
it instead of opening the file:

```sh
./scripts/serve-cad.sh
# Serving .../cad/out
#   http://localhost:8000/viewer.html
#   http://192.168.0.245:8000/viewer.html
```

The script regenerates `viewer.html` when it is missing or older than
`cad/*.py` or `cad/vendor/*`, then serves all of `cad/out` read-only, so the
same address also downloads `template.pdf`, the DXFs, `manifest.txt` and the
STEP/STL. On the first run macOS asks whether `python3` may accept incoming
connections — allow it, or the LAN URL will time out while localhost still
works. `--rebuild` forces a fresh viewer; `CAD_PORT=8001` and `CAD_HOST=...`
override the defaults. There is no authentication, so use this only on a
network you trust; Ctrl-C stops it.

`viewer.html` has no external dependencies, so AirDropping that one file is
the offline alternative when no server is wanted.

One file, no server, no CAD package, no Qt. Drag to orbit, wheel to zoom,
right-drag to pan. Everything in it comes from the same sources as the rest of
the project — solids from `model.parts()`, names and colours from
`params.PARTS`, the checks from `params.check()` — so it cannot drift from the
STEP or the DXF.

- **Labels on the model**, with leader lines, collided apart into two columns
  so all 75 names stay readable. Click a label to select its solid.
- **Click any part** to select it: the rest of the model goes translucent, and
  the inspector gives its registry name, node name, dimensions, purpose,
  `qty`, measured bounding box, and the height band (Z min..max) it occupies.
- **Make** is explicit per part: `laser cut`, `PETG print` or `bought`, with
  the material — the same fields that reach `manifest.txt` and template
  sheet 6. The legend groups the 39 part types by process and click-toggles
  them, so "what do I have to print" is one click away.
- **Hide shell** drops the two plates and the standoffs, which is how you see
  the between-decks layout without guessing.
- **Explode slider**, 0-120 mm, using the same per-part axes as
  `model.py --explode`.
- **Gaps under 8 mm**: exact OCP minimum distance for every pair whose boxes
  come near each other, computed at build time. Click a row to frame both
  parts and read the gap in the inspector. Pairs that fit into one another
  (shaft into hub, motor into coupling, carrier against the Pi) are flagged
  `mate` and sorted to the bottom, because the visual model draws those as
  solid bodies with no bores and their distance is an artefact, not a design
  gap.
- **Design checks**: `params.check()` verbatim — motor-to-motor gap, ground
  clearance, shaft engagement, carrier margins.

Every solid in the STEP is named for its part — `wheel_FL_L`, `motor_RR`,
`bts7960_FR`, `standoff_+140_+100`, … — and coloured per the registry in
`params.py`, the same names and colours the viewer, `manifest.txt` and
template sheet 6 use. `model.py` re-loads the STEP it just wrote and fails the
build if any name is lost in the round-trip, so an importer that keeps names
opens the tree you expect; one that flattens assemblies will not.

The llvmlite/numba pin is not optional on an Intel Mac. CadQuery 2.8 pulls in
numba, and llvmlite stopped publishing x86_64 macOS wheels after 0.45.1, so
anything newer falls back to a source build and fails. On Apple Silicon or
Linux, plain `pip install cadquery` is enough.

`model.py` is a visual model, not a manufacturing source. If the two ever
disagree, `params.py` wins, because that is what the DXF is cut from.

## Do M0 before you buy anything else

`template.pdf` exists so that the first mistake costs a photocopy instead of a
plate. Print it at **100 %, never "fit to page"**, on A3. Measure the 100 mm bar
at the bottom left of each sheet first. Then, on sheet 1:

1. Lay a real 37 mm L-bracket over one group of four slots. All four screws
   must pass. If they do not, the bracket's foot pattern differs from the
   vendor's listed 30 × 24 mm and only `params.py` changes.
2. Lay a real motor and wheel on sheet 3 and sheet 4. Check the 20 mm under
   the bracket faces (the lowest point) and the gap between the two motors.
   Lay each wheel on its labelled corner on sheet 1 and confirm the hand:
   X-configuration **FL=L, FR=R, RL=R, RR=L** — a swapped side makes the
   robot spin instead of strafe.
3. Put the real Pi 5 and UPS module on sheet 2.

Every number you correct is a number you change once, in `params.py`, and
everything re-renders.

## The design in one paragraph

The four brackets bolt to the **underside** of the base plate and hang down, so
the motors sit below the deck and the wheel flanges reach the floor. That puts
the deck at 67 mm and gives 20 mm of clearance under the bracket faces (the
lowest point; 21.5 mm under the motor bodies), which is the number that
decides whether the robot climbs a rug. The motor bodies are transverse and
reach to within a few millimetres of the centreline at the assumed 95 mm
length, so **the track width is set by motor length, not by taste**: 280 mm
between wheel planes. With the 37.4 mm wide wheels that is a 317 mm wide
robot, which still passes any door.

## What is deliberately not here

- **No printed structural parts.** Printed brackets creep under load and the
  motors get warm. Steel L-brackets and aluminium plate do not.
- **Almost no holes for the electronics in the main plate.** Every board gets a
  small printed adapter that bolts to the 20 mm grid, so getting the UPS
  module's holes wrong costs a 20 g reprint, never a 380 g recut. The only
  dedicated holes are the e-stop and charge-inlet panel
  holes, and the dock-bracket bolts — operator hardware, not board patterns
  (see `docs/HARDWARE.md` §9.10 for the full between-decks layout).
- **The pan-tilt and the dock are designed** (`pantilt_*` / `dock_*` in
  `params.py`, HARDWARE.md §9.5/§10). Pan-tilt: three printed parts on
  top of the slim display case (Pi-owned via a PCA9685 on the carrier),
  sweep-checked in `params.check()`. The head docks on a short
  dovetail shoe/receiver (§9.6.1) — no stand plate, no long rails.
  Both still carry `VERIFY` numbers against bought samples (MG90S and
  Camera Module 3 dims; dock pogo pin), so print them last.

## Before the first cut

`params.py` marks the motor length and shaft length `VERIFY`: hshop does not
publish them for the GB37-520 (the bracket, wheel-width and coupling numbers
come from dimensioned drawings/listings on the hshop pages). Measure the motor
numbers with calipers when the sample drivetrain arrives; the drawings update
themselves. Wheel width (37.4 mm) and coupling (18 mm) should be confirmed on
the sample too.

Both plates are aluminium. The upper deck was acrylic until the arm was
considered: PMMA creeps under sustained load and cracks from a drilled hole, so
it cannot react an arm's bending moment. Aluminium costs 320 g and settles it.
