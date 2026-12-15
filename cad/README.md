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
```

Two workflows. The manufacturing files need nothing installed:

```sh
python3 cad/build.py
```

```
cad/out/template.pdf             6 sheets: 1-5 at 1:1, sheet 6 parts legend, print and check by hand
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
cad/out/render_iso.png           shaded isometric
cad/out/render_front.png         front elevation
cad/out/render_side.png          side elevation
cad/out/render_top.png           plan
cad/out/render_exploded.png      isometric, exploded
```

The renders are drawn by a small z-buffer rasteriser in `model.py` (numpy +
Pillow, both already in the venv), so they work over ssh with no display and no
OpenGL. A painter's algorithm is not used: the Pi sits 1.6 mm above the deck and
the two fight for the same depth. Every PNG carries a colour/name legend strip
from the part registry; the exploded render adds leader-line callouts (parts
hidden under the raised deck, ESP32 and UPS, are legend/tree-identified only).

**Viewing in cq-editor:** open `cad/out/assembly.step` (or
`assembly_exploded.step`). Every solid is named for its part — `wheel_FL_L`,
`motor_RR`, `bts7960_FR`, `standoff_+140_+100`, `pi5_board`, `ups_module`, … —
and coloured per the registry in `params.py` (`PARTS`), the same names/colours
used in `manifest.txt`, the render legends and template sheet 6. Clicking a
name in the editor tree highlights that solid. `model.py` re-loads the STEP it
just wrote and fails the build if any name is lost in the round-trip, so the
tree you see is the tree that was exported. (No other CAD tool is needed for
this; a generic STEP importer that flattens assemblies would lose the names.)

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
  dedicated holes are the Pi riser feet, the e-stop and charge-inlet panel
  holes, and the dock-bracket bolts — operator hardware, not board patterns
  (see `docs/HARDWARE.md` §9.10 for the full between-decks layout).
- **No pan-tilt and no dock.** Only the four mast holes at the front and rear of
  the upper deck are reserved for them.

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
