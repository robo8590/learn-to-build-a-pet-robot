# Pod: display and camera

The user chose the Waveshare 7inch HDMI LCD (H), 1024 × 600, without a case, and the Orbbec Gemini 2 as the one camera for depth and colour. The display's touch is **not used** (decided by the user: talking instead).

## Display housing

- **Display housing (`display_housing`, `display_housing_back`, `display_cable_cover`):** `177 × 132 × 22 mm`, printed PETG.
  - The Waveshare 7inch HDMI LCD (H) goes in from behind and hangs on its four ears. Thin
    washers under the ears bring its glass level with the bezel.
  - The back carries four M4 brass inserts on a **75 × 75 mm VESA pattern**. They are pressed
    in from inside against a shoulder, so the screws cannot pull them out.
  - The cables come from behind to the left side. HDMI and the power plug sit there under
    `display_cable_cover`, which comes off with two screws while the display is in place.
    The sockets are marked on the back. The display's VGA socket has a mini HDMI shape; it is
    not used, and the housing covers it.
    The HDMI plug must be **straight**, and with its sleeve at most 22 × 12 and 28 long beyond the
    socket. At the Pi: straight too, at most 18 × 10 and 30 long. Angled plugs do not fit.
  - The five buttons are reached through holes in the right side.

## Camera rail and adapter

- **Camera rail (`display_top_rail`) and adapter (`display_camera_adapter`):** the rail bolts to
  the housing's top edge with four M3 screws and fits any camera. The adapter is made for the
  Orbbec Gemini 2, so another camera needs only another adapter. **Keep both unprinted until the
  real camera is measured.**
  - Two narrow posts hold the camera by the M3 threads in its rear face. They leave most of its
    cooling fins open. Fit rail and adapter first, then the camera.
  - The cable needs about 680 from the Pi, with part of a turn round the drum and 40 spare for the lid. 0.8 m leaves about one turn more (101), 1 m three.
    It leaves the sleeve right before the cable cover and runs up openly.
  - The cable leaves at the left end and runs down behind the housing. Tie it to the slots in the
    back: that is its strain relief. The camera also has two M2 threads, 15 apart, for a plug with
    locking screws.
  - The datasheet's pictures disagree on which end the socket is. If it is the right end, turn the
    camera over and rotate the picture in software.
  - Space of 132 × 36 × 51 above the housing is kept free for another model, and the Wi-Fi mast
    clears it.

## What the camera is for

- **Cameras (two).** They are the main inputs of the planned model that drives the base and the arm
  from pictures and a command, so both need a rigid mount, a repeatable position and, where possible,
  fixed focus. One **depth and colour camera** on top of the display serves navigation,
  obstacle distance, arm target localization and the "look and …" functions. A small **RGB wrist camera** (not bought, waits with the arm) would sit in the official
  mount on the gripper, for final-grasp alignment (cable along the arm: VERIFY).

- **The camera is the only obstacle sensor, and it turns with the display.** It sees only where
  the face points, 91° wide. Nothing sees the sides or the rear.
  - Floor ahead of the plates that it cannot see, over the rover's whole width: 620 with the
    display level, 340 at 15° down, 160 at 30° down. The parked arm hides nothing of it.
  - **User's decision:** the robot stops whenever its face turns to someone, so there is no extra
    front sensor. Sideways and backward driving stays blind.
  - **Wider rule:** the robot must not drive while the display is turned away from the way ahead, for
    any reason.
- **No lidar:** distance and navigation come from this depth camera, plus the wheels' odometry and the IMU.

Fixed positions, angles and stops: [pan and tilt](pan-tilt.md). Heights on the rover: housing `177 × 132 × 22`, plus a cable cover 28 wide on its left side, at X 24 to 46, Z 306 to 438; the camera's lenses at Z about 464, its top at 476.
