# Chassis CAD

**ARM ON HOLD.** The user has not chosen the arm and its servos. Both plates wait for that
choice, the base plate also for the battery: do not cut them yet. The arm's own parts are not
exported unless you ask for them.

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
  so101.py       the SO-ARM101: joints, masses, loads and enclosing shapes, from vendor/so101_outline.json
  pod_parts.py   the pod's finished printed parts, with every hole and seat
  cable_sheets.py paper sheets for docs/CABLE_TEST.md, 1:1
  rover_parts.py printed holders between and under the plates
  arm_parts.py   the arm's adapter box, shoulder stop and 12 V socket holder
  check_arm.py   solid checks of those
  check_rover.py solid checks of those
  plastic.py     measures printed solids: plastic round each insert, thinnest places
  check_pod.py   solid checks: overlaps, pan/tilt sweep, room inside the pod, cables, screws, tool access
  export_parts.py  one STL + STEP per finished part, lying as it prints
  arm_package.py   ON HOLD. The maker's own files, checked, and our parts. Its first run needs internet: it
                   downloads the maker's files and keeps them in cad/out/so101_official/
  webview.py     that assembly as one interactive HTML page (click a part to inspect it)
  vendor/        three.js, inlined into viewer.html so it works offline; so101_outline.json, simplified from the
                 official SO-ARM101 files (TheRobotStudio/SO-ARM100, commit 141aea7, Apache 2.0)
```

Two workflows. The manufacturing files need nothing installed:

```sh
python3 cad/build.py
```

```
cad/out/template.pdf    7 sheets: 1-5 at 1:1, sheet 6 parts legend (6a, 6b, ...; the arm's parts on the last), sheet 7 overview at 1:3
cad/out/sheet_1_base_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf    not for the laser shop yet
cad/out/sheet_2_upper_plate_DO_NOT_CUT_ARM_ON_HOLD.dxf   not for the laser shop yet
cad/out/manifest.txt    cut list + hardware; the arm in a block of its own at the end
```

`build.py` first deletes these files, then checks `params.py` and the plates' holes. If a check
fails it ends with an error and writes nothing. In the DXF, only the layer `CUT` is cut; the
layer `NOTES` holds the text "DO NOT CUT, ARM ON HOLD".

The 3D view needs CadQuery in its own venv, because the OCP kernel is a
400 MB dependency that the 2D pipeline must not inherit:

```sh
python3.12 -m venv .venv-cad
.venv-cad/bin/pip install "cadquery==2.8.0" "cadquery-ocp==7.9.3.1.1"
.venv-cad/bin/pip install "matplotlib==3.11.2"      # only for cable_sheets.py
.venv-cad/bin/python cad/model.py --explode
```

These are the versions the checks were run with, on Python 3.12.

```
cad/out/assembly.step            full assembly, opens in any CAD package
cad/out/assembly.stl             mesh, opens in any slicer or viewer
cad/out/assembly_exploded.step   parts pulled apart along their assembly axes
cad/out/viewer.html              interactive 3D; click a part (or its Parts-list row) to inspect it
```

`cad/out/` is git-ignored: these are generated artefacts. Regenerate them
locally with the commands above, and only force-add them
(`git add -f cad/out/...`) once the CAD design is declared ready.

Printed pod parts (same venv), one file each, in `cad/out/parts/`:

```sh
.venv-cad/bin/python cad/check_pod.py      # the longest one; --quick for a coarse sweep
.venv-cad/bin/python cad/check_arm.py      # the arm's printed parts, on the rover and on a table
.venv-cad/bin/python cad/check_rover.py    # between the plates: overlaps, screws, room for hands and plugs
.venv-cad/bin/python cad/export_parts.py   # says which parts are NOT READY to order, and why; --arm adds the arm's parts
.venv-cad/bin/python cad/cable_sheets.py   # paper sheets for docs/CABLE_TEST.md
```

Each check ends with exit code 1 if anything fails. `check_pod.py`, `check_rover.py` and
`export_parts.py` stop at once if `params.check()` fails.

**Viewing: open `cad/out/viewer.html` in a browser.**

```sh
.venv-cad/bin/python cad/webview.py   # regenerate, takes minutes
open cad/out/viewer.html
```

`viewer.html` has no external dependencies, so AirDropping that one file to a
phone, tablet or another machine and opening it there also works.

One file, no server, no CAD package, no Qt. Drag to orbit, wheel to zoom,
right-drag to pan. Everything in it comes from the same sources as the rest of
the project — solids from `model.parts()`, names and colours from
`params.PARTS`, the checks from `params.check()` — so it cannot drift from the
STEP or the DXF.

- **Labels on the model**, with leader lines, collided apart into two columns
  so the names stay readable. Click a label to select its solid.
- **Click any part** to select it: the rest of the model goes translucent, and
  the inspector gives its registry name, node name, dimensions, purpose,
  `qty`, measured bounding box, and the height band (Z min..max) it occupies.
- **Make** is explicit per part: `laser cut`, `PETG print`, `official file` (the arm maker's) or `bought`, with
  the material — the same fields that reach `manifest.txt` and template
  sheet 6. Parts of the arm say `ON HOLD` and have a group of their own. The legend groups the part types by process and click-toggles
  them, so "what do I have to print" is one click away.
- **Hide shell** drops the two plates and the standoffs, which is how you see
  the between-decks layout without guessing.
- **Explode slider**, 0-120 mm, using the same per-part axes as
  `model.py --explode`.
- **Gaps under 8 mm**: exact OCP minimum distance for every pair whose boxes
  come near each other, computed at build time. Click a row to frame both
  parts and read the gap in the inspector. Pairs that fit into one another
  (shaft into hub, motor into coupling) are flagged
  `mate` and sorted to the bottom, because the visual model draws those as
  solid bodies with no bores and their distance is an artefact, not a design
  gap.
- **Design checks**: `params.check()` and the plates' hole checks, verbatim.

Every solid in the STEP is named for its part — `wheel_FL_L`, `motor_RR`,
`bts7960_FR`, `standoff_+140_+100`, … — and coloured per the registry in
`params.py`, the same names and colours the viewer, `manifest.txt` and
template sheet 6 use. `model.py` re-loads the STEP it just wrote and fails the
build if any name is lost in the round-trip, so an importer that keeps names
opens the tree you expect; one that flattens assemblies will not.

On an Intel Mac, first run `.venv-cad/bin/pip install "llvmlite==0.45.1" "numba==0.62.1"`.
CadQuery 2.8 pulls in numba, and llvmlite stopped publishing x86_64 macOS wheels
after 0.45.1, so anything newer falls back to a source build and fails.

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
3. Lay the real Pi 5 and UPS module on their outlines in the pod on sheet 2.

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

- **No printed part carries the drive.** Printed motor brackets creep under load and the
  motors get warm; steel L-brackets and aluminium plate do not. Other printed parts do carry
  load: the pod's shell, the pan tower and the mast hold the display, and the rover's trays hold
  the boards and the battery.
- **No board patterns in the plates.** Every bought part sits on a small printed
  holder (`rover_parts.py`), and only the holders have holes in the base plate.
  So another board or relay costs a small reprint, never a new plate. The 20 mm
  grid stays in both plates for later parts and cable ties (see `docs/HARDWARE.md` §9.10).
- **The pan-tilt and the dock are designed** (`pod_parts.py`, `rover_parts.py` and `DOCK_*` in
  `params.py`, HARDWARE.md §9.5/§10). The pan-tilt turns on two 12 V STS3215
  bus servos, sweep-checked by `check_pod.py`, and is screwed to the pod lid.
  Both still carry `VERIFY` numbers against samples to buy (servos, cameras,
  charging sockets and leads), so print them last. `docs/POD_MEASUREMENTS.md` lists them.

## Before the first cut

`params.py` marks the motor length and shaft length `VERIFY`: hshop does not
publish them for the GB37-520 (the bracket, wheel-width and coupling numbers
come from dimensioned drawings/listings on the hshop pages). Measure the motor
numbers with calipers when the sample drivetrain arrives; the drawings update
themselves. Wheel width (37.4 mm) and coupling (18 mm) should be confirmed on
the sample too.

Both plates are aluminium. The upper deck was acrylic until the arm was
considered: PMMA creeps under sustained load and cracks from a drilled hole, so
it cannot react an arm's bending moment. Aluminium costs 320 g. The arm itself is on hold, so the
upper plate's holes for it can still change.
