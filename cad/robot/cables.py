"""The two cables between the pod and the rover, added to the pod's own. Pictures, see pod/cables.py."""

from __future__ import annotations

import numpy as np

import pod.cables
import pod.parts as R
import robot.params as P
from common.tubes import length, rounded, tube
from pod.cables import BLACK, cable, pod as at
from rover.cables import charge_lead_line


def rover_usb() -> dict:
    px0 = P.POD_PI5_LOCAL[0] - P.POD_PI5_SIZE[0] / 2.0
    usb_mid = P.POD_PI5_LOCAL[1] + P.POD_PI5_SIZE[1] / 2.0 - 29.1                      # the middle stack of the Pi's sockets
    top = P.POD_PI5_Z + P.POD_BOARD_T
    down = rounded([at(px0 - 3, usb_mid, top + 4), at(-64, usb_mid, top + 4), at(-64, -12, top + 4), at(-64, -12, -11), at(-20, -12, -11)], 8)
    return cable("rover_usb", "USB cable to the rover", "Raspberry Pi, blue USB 3 socket", "USB hub on the rover, not drawn", "round, USB 2 or better", BLACK, "unproven",
        [tube(down, 4.5)], None, ["R43"], "opening in the pod's floor", "Drawn to just in front of the stop button, where it turns forward close under the plate. Its plug goes through at a slant: 19 free there, VERIFY with the real plug. Unplug it before the pod comes off.")


def pod_charge_lead() -> dict:
    back = P.POD_BASE_L / 2.0
    _, jz, _ = P.POD_JACK
    line = charge_lead_line() - (P.DISPLAY_MAST_X, 0.0, P.POD_BASE_TOP_Z)
    x, y = P.CHARGE_LEAD_SLOT[:2]
    out_, wide, up_, dn = P.CHARGE_ANGLE
    body = R.build([R.box(-back - out_, -back - 0.3, y - wide / 2, y + wide / 2, jz - up_, jz + up_), R.box(-back - out_, -back - out_ + 12.0, y - wide / 2, y + wide / 2, jz - dn, jz)])
    av, af = R.from_pod(body).tessellate(0.5)
    plug = np.array([at(x - P.POD_BASE_CENTRE_X, y, jz - dn - 28.0), at(x - P.POD_BASE_CENTRE_X, y, jz - dn)])
    return cable("pod_charge_lead", "The pod's charging lead on the rover", "Socket at the rover's front, marked 12.6 V", "Pod's charging jack, through the angled adapter", "ready-made DC 5.5/2.1 lead, 0.5 m", BLACK, "unproven",
        [tube(line, P.CHARGE_LEAD[0]), tube(plug, P.CHARGE_LEAD[1]), (np.array([v.toTuple() for v in av]), np.array(af))], 500.0, ["R50"], "under the upper plate, by rover/check.py",
        f"Drawn {length(line) + 28 + dn:.0f} long to the jack. Pull it out of the angled adapter before the pod comes off.")


def cables() -> list[dict]:
    return pod.cables.cables() + [rover_usb(), pod_charge_lead()]
