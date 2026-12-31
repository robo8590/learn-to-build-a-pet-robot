"""The whole robot as an assembly: rover, pod and arm, in the order you would build it."""

from __future__ import annotations

import cadquery as cq

import arm.model
import pod.model
import rover.model


def parts(explode: float = 0.0) -> list[tuple[str, cq.Solid, tuple]]:
    dz = explode                                               # what stands on the upper plate goes up with it
    return (rover.model.frame_parts(explode) + pod.model.pod_base_parts(explode, dz) + arm.model.parts(explode, dz)
            + pod.model.display_mast_parts(explode, dz) + rover.model.inner_parts(explode))
