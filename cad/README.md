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
  template.py    the four 1:1 sheets
  build.py       renders everything into cad/out/
```

No CAD kernel, no dependencies, no install step. Python 3.9 or newer.

```sh
python3 cad/build.py
```

```
cad/out/template.pdf             4 sheets, 1:1, print and check by hand
cad/out/sheet_1_base_plate.dxf   send to the laser shop
cad/out/sheet_2_upper_plate.dxf  send to the laser shop
cad/out/manifest.txt             cut list + hardware, for the quote
```

## Do M0 before you buy anything else

`template.pdf` exists so that the first mistake costs a photocopy instead of a
plate. Print it at **100 %, never "fit to page"**, on A3. Measure the 100 mm bar
at the bottom left of each sheet first. Then, on sheet 1:

1. Lay a real 37 mm L-bracket over one group of four slots. All four screws
   must pass. If they do not, the bracket's foot pattern differs from the
   vendor's listed 30 × 24 mm and only `params.py` changes.
2. Lay a real motor and wheel on sheet 3 and sheet 4. Check the 21.5 mm under
   the motor and the 8 mm gap between the two motors.
3. Put the real Pi 5 and UPS module on sheet 2.

Every number you correct is a number you change once, in `params.py`, and
everything re-renders.

## The design in one paragraph

The four brackets bolt to the **underside** of the base plate and hang down, so
the motors sit below the deck and the wheel flanges reach the floor. That puts
the deck at 67 mm and gives 21.5 mm of clearance under the motor bodies, which
is the number that decides whether the robot climbs a rug. The motor bodies are
transverse and reach to within 4 mm of the centreline, so **the track width is
set by motor length, not by taste**: 280 mm between wheel planes. With 80 mm
wheels that is a 320 mm wide robot, which still passes any door.

## What is deliberately not here

- **No printed structural parts.** Printed brackets creep under load and the
  motors get warm. Steel L-brackets and aluminium plate do not.
- **No holes for the electronics in the main plate.** Every board gets a small
  printed adapter that bolts to the 20 mm grid. Getting the UPS module's holes
  wrong should cost a 20 g reprint, never a 376 g recut.
- **No pan-tilt and no dock.** Only the four mast holes at the front and rear of
  the upper deck are reserved for them.

## Before the first cut

`params.py` marks four numbers `VERIFY`: motor length, shaft length, wheel
width, coupling length. They are datasheet values, not measurements. Measure
them with calipers when the parts arrive; the drawings update themselves.
