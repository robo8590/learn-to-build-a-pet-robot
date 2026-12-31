"""ON HOLD. The arm as an assembly, parked on the rover: enclosing shapes of the official files, and our printed parts."""

from __future__ import annotations

import cadquery as cq

import arm.params as P
import arm.parts as AP
from arm import so101


COL = {pid: p["color"] for pid, p in P.PART_BY_ID.items()}


def parts(explode: float = 0.0, dz: float = 0.0) -> list[tuple[str, cq.Shape, tuple]]:
    """SO-ARM101 follower on the upper plate, parked (SO101_PARK in arm/params.py).
    Enclosing shapes of the official files: see arm/so101.py."""
    lift = {"so101_base": 0.5, "arm_servo_1_pan": 0.6, "so101_rotation_pitch": 0.8, "arm_servo_2_shoulder": 0.9,
            "so101_upper_arm": 1.0, "arm_servo_3_elbow": 1.1, "so101_lower_arm": 1.15}
    out = []
    for name, shape in so101.solids(P.SO101_PARK, so101.deck()).items():
        colour = COL["arm_servo"] if name.startswith("arm_servo") else COL[name]
        out.append((name, shape.translate(cq.Vector(0, 0, dz + lift.get(name, 1.25) * explode)), colour))
    frame = AP.arm_nut_frame().translate(cq.Vector(0, 0, P.ARM_SEAT_Z - P.ARM_SEAT_T + dz - 0.2 * explode))
    out.append(("arm_nut_frame", frame, COL["arm_nut_frame"]))
    for name, shape, up in (("arm_adapter_box", AP.on_rover(AP.arm_adapter_box()), 0.5), ("arm_servo_adapter", AP.on_rover(AP.arm_servo_adapter()), 0.7),
                            ("arm_fuse_holder", AP.on_rover(AP.arm_fuse()), 0.6), ("arm_box_cover", AP.on_rover(AP.arm_box_cover()), 0.9), ("arm_lever_connector", AP.on_rover(AP.arm_joint()), 0.8),
                            ("shoulder_stop", AP.stop_on_rover(AP.shoulder_stop(), P.SO101_PARK["shoulder_pan"]), 0.8),
                            ("shoulder_stop_rubber", AP.stop_on_rover(AP.stop_pad(), P.SO101_PARK["shoulder_pan"]), 0.8),
                            ("arm_socket", AP.arm_socket().translate(cq.Vector(0, 0, P.ARM_SEAT_Z)), 0.2)):
        out.append((name, shape.translate(cq.Vector(0, 0, dz + up * explode)), COL[name]))
    return out
