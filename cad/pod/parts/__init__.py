"""The pod's printed parts, with every hole and seat, and its bought parts, as CadQuery solids.

`import pod.parts as R` gives them together; PRINTED lists what is printed. All
dimensions come from pod/params.

Frame of every part: the pan axis is x = y = 0, z = 0 is the top of the pod's lid,
+X points to the front. `to_world()` moves a part to the robot. Shell, lid and boards
are written in the pod frame (pod's centre, z from its underside) and moved by `from_pod()`.
"""

from common.shapes import *
from pod.parts.place import *
from pod.parts.bought import *
from pod.parts.shell import *
from pod.parts.lid import *
from pod.parts.inside import *
from pod.parts.head import *
from pod.parts.wifi import *
from pod.parts.tower import *
from pod.parts.mast import *
from pod.parts.display import *
from pod.parts.camera import *
from pod.parts.fit_test import *

PRINTED = {
    "pod_base_shell": pod_base_shell,
    "pod_base_lid": pod_base_lid,
    "pod_middle_plate": pod_middle_plate,
    "pod_inner_cover": pod_inner_cover,
    "pod_cover_door": pod_cover_door,
    "pod_lid_collar": pod_lid_collar,
    "pod_charge_cap": pod_charge_cap,
    "mic_head_top": mic_head_top,
    "mic_head_floor": mic_head_floor,
    "pod_hub_holder": pod_hub_holder,
    "pod_cable_tray": pod_cable_tray,
    "wifi_mast_bracket": wifi_mast_bracket,
    "wifi_mast_post": wifi_mast_post,
    "pan_tower": pan_tower,
    "pan_tray": pan_tray,
    "pan_hub": pan_hub,
    "pan_spacer": pan_spacer,
    "pan_coupler": pan_coupler,
    "display_mast": display_mast,
    "cable_bar": cable_bar,
    "vesa_bracket": vesa_bracket,
    "display_housing": display_housing,
    "display_housing_back": display_housing_back,
    "display_cable_cover": display_cable_cover,
    "display_top_rail": display_top_rail,
    "display_camera_adapter": display_camera_adapter,
    "fit_test_block": fit_test_block,
    "fit_test_ring": fit_test_ring,
}
