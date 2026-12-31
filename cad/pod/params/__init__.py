"""All dimensions of the pod, by group. `import pod.params as P` gives them together.

    shell      walls, posts, openings, charging jack and switch     display   panel, housing, cable cover
    lid        lid, seat of the tower, collar round the sleeve      camera    camera, rail, adapter
    inside     boards, middle plate, inner cover, converter         movement  pan and tilt, sweep, weights
    cables     HDMI cable and tray, the moving bundle               rooms     boxes kept free inside
    head       microphone head                                      prints    print list, screws, inserts
    wifi       Wi-Fi mast                                           registry  parts list
    tower      servo shape, pan joint                               check     compares the sizes
    mast       mast, tilt cradle, yoke

What the rover must know is in pod/interface.py. Sizes shared with the arm are in
common/sizes.py. Numbers from a vendor carry their source; a number that must be
checked on a real part is marked VERIFY.
"""

from common.sizes import *
from pod.interface import *
from pod.params.shell import *
from pod.params.lid import *
from pod.params.inside import *
from pod.params.cables import *
from pod.params.head import *
from pod.params.wifi import *
from pod.params.tower import *
from pod.params.mast import *
from pod.params.display import *
from pod.params.camera import *
from pod.params.movement import *
from pod.params.rooms import *
from pod.params.prints import *
from pod.params.registry import *
from pod.params.check import *
