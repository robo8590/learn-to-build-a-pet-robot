"""All dimensions of the rover, by group. `import rover.params as P` gives them together,
with the pod's and the arm's interfaces.

    frame     motors, wheels, plates, heights       prints    print list, screws, inserts, open points
    holders   what stands between the plates        registry  parts list        check  compares the sizes
"""

from arm.interface import *
from common.sizes import *
from pod.interface import *
from rover.params.frame import *
from rover.params.holders import *
from rover.params.prints import *
from rover.params.registry import *
from rover.params.check import *

ROVER_MASS_EST = [                         # g, x, y, z, estimated (docs/rover/details/body.md, Weight). VERIFY on a scale
    ("plates", 950.0, 0.0, 0.0, 99.0), ("brackets, standoffs, screws", 260.0, 0.0, 0.0, 75.0), ("printed holders", 320.0, 6.0, 14.0, 71.0),
    ("motors", 800.0, 0.0, 0.0, 40.0), ("wheels", 280.0, 0.0, 0.0, 40.0), ("rover battery", 350.0, 43.0, 0.0, 95.0), ("drivers", 264.0, 17.0, 0.0, 95.0),
    ("rover hub", 207.0, 0.0, 29.0, 48.0), ("relays, fuses, button, wires", 300.0, -10.0, 0.0, 90.0)]
