# CAD of the rover

**DO NOT CUT, ARM ON HOLD.** The user has not chosen the arm and its servos. Both plates wait
for that choice, the base plate also for the battery. In the DXF files only the layer `CUT` is
cut; the layer `NOTES` holds this warning.

Two flat plates, four 37 mm L-brackets, four standoffs. The design is
deliberately boring: it is the construction every proven 4WD rover uses, and it
is the only one that survives contact with a laser shop and a drill.

Commands: [`../README.md`](../README.md). The 3D model is for looking and checking. If it and the
numbers in `rover/params` ever disagree, the numbers win: the DXF is cut from them.

## Do M0 before you buy anything else

`out/robot/template.pdf` (`python3 cad/make.py robot paper`) exists so that the first mistake costs a photocopy instead of a
plate. Print it at **100 %, never "fit to page"**, on A3. Measure the 100 mm bar
at the bottom left of each sheet first. Then, on sheet 1:

1. Lay a real 37 mm L-bracket over one group of four slots. All four screws
   must pass. If they do not, the bracket's foot pattern differs from the
   vendor's listed 30 × 24 mm and only `rover/params/frame.py` changes.
2. Lay a real motor and wheel on sheet 3 and sheet 4. Check the 20 mm under
   the bracket faces (the lowest point) and the gap between the two motors.
   Lay each wheel on its labelled corner on sheet 1 and confirm the hand:
   X-configuration **FL=L, FR=R, RL=R, RR=L** — a swapped side makes the
   robot spin instead of strafe.
3. Lay the real Pi 5 and UPS module on their outlines in the pod on sheet 2.

Every number you correct is a number you change once, in `params/`, and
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
  holder (`rover/parts.py`), and only the holders have holes in the base plate.
  So another board or relay costs a small reprint, never a new plate. The 20 mm
  grid stays in both plates for later parts and cable ties (see [the rover's body](../../docs/rover/details/body.md)).
- **The charging bracket is designed** (`rover/parts.py`, `DOCK_*` in `rover/params/holders.py`,
  [dock](../../docs/rover/details/dock.md)), but still carries `VERIFY` numbers against sockets and
  leads to buy, so print it last.

## Before the first cut

`rover/params/frame.py` marks the motor length and shaft length `VERIFY`: hshop does not
publish them for the GB37-520 (the bracket, wheel-width and coupling numbers
come from dimensioned drawings/listings on the hshop pages). Measure the motor
numbers with calipers when the sample drivetrain arrives; the drawings update
themselves. Wheel width (37.4 mm) and coupling (18 mm) should be confirmed on
the sample too.

Both plates are aluminium. The upper deck was acrylic until the arm was
considered: PMMA creeps under sustained load and cracks from a drilled hole, so
it cannot react an arm's bending moment. Aluminium costs 320 g. The arm itself is on hold, so the
upper plate's holes for it can still change.
