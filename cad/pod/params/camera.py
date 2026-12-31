"""The camera on top of the display, its rail and its adapter."""

from __future__ import annotations


# One camera on top of the display housing, in the middle, turning with it: it
# gives depth and colour. The user's choice is the Orbbec Gemini 2, not
# ordered. Sizes from its datasheet v1.7 (docs/pod/details/measurements.md, item 3);
# * is scaled from the drawing. display_top_rail bolts to the four inserts in
# the housing and fits any camera; display_camera_adapter is made for this one.
DEPTH_CAM_BODY_W = 90.0                    # VERIFY: across (Y)
DEPTH_CAM_BODY_H = 25.0                    # VERIFY: height, +/-0.5
DEPTH_CAM_BODY_D = 30.0                    # VERIFY: depth, +/-0.5
DEPTH_CAM_FINS = (69.8, 10.0)              # VERIFY*: the rear part with the cooling fins: width, depth
DEPTH_CAM_HOLES = 45.0                     # VERIFY: M3 threads in the rear face, +/-0.3 apart, at half its height*
DEPTH_CAM_USB = (34.9, 5.0)                # VERIFY*: USB-C socket in the end of the finned part: y, distance from the rear face
DEPTH_CAM_USB_PLUG = (16.0, 7.0, 26.9)     # VERIFY: straight plug's body: height, thickness, length (example: EFB 1.0 m cable)
DEPTH_CAM_CABLE = (4.5, 17.0, 12.0)        # VERIFY: USB 3 cable (same example): diameter; bend beside the camera, which does not move; smallest bend
DEPTH_CAM_IR_Y = (-25.0, 25.0)             # the two lenses that measure depth
DEPTH_CAM_RGB_Y = 11.0                     # the colour lens
DEPTH_CAM_FOV = (91.0, 66.0)               # depth: across, up and down
DEPTH_CAM_RGB_FOV = (86.0, 55.0)           # colour, 16:9
DEPTH_CAM_Y = 0.0                          # its middle
DEPTH_CAM_FRONT_D = 0.0                    # its front, level with the display's glass, so the housing is never in view
RAIL_PLATE = (3.0, 22.0, 8.0, 66.0)        # display_top_rail: first and last depth, thickness, half width
RAIL_HEAD = 3.2                            # counterbore for its four M3 into the housing: 4.8 is left under the head
RAIL_INSERT = ((-33.0, 33.0), (8.0, 17.0))    # M3 inserts for a camera adapter: y, depth
DEPTH_CAM_PLATE = (39.0, 4.0)              # display_camera_adapter: half width, thickness; as deep as the rail
DEPTH_CAM_GAP = 1.0                        # air between plate and camera; its feet stand 0.4 proud*
DEPTH_CAM_POST = (11.0, 0.3, 4.7, 5.5)     # two posts behind the camera: width, gap to it, thickness, height above the screw
DEPTH_CAM_MOUNT_W = 2.0 * RAIL_PLATE[3]
DEPTH_CAM_MOUNT_H = RAIL_PLATE[2] + DEPTH_CAM_PLATE[1] + DEPTH_CAM_GAP    # underside of the camera above the housing
HOLE_WALL_MIN = 1.5                        # plastic between any two holes in the rail and the adapter
# Room kept free on top of the housing for any other camera: d0, d1, half width, height.
CAMERA_ROOM = (-1.0, 35.0, 66.0, 51.0)
DEPTH_CAM_MASS_G = 100.0                   # VERIFY: datasheet, 97 +/-3, without its cable
DEPTH_CAM_USB_LEN = 800.0                  # VERIFY: USB 3 cable, Pi 5 to the camera: about 590 with the lid's spare; the rest lies in one turn above the Pi's USB plugs. 1000 fits too: two turns of 200, 64 across
