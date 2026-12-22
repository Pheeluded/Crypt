#!/usr/bin/env python3
"""Generate printable STL parts for the Klick toy (Anycubic Kobra X)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent / "stl"

# --- FDM-friendly dimensions (mm), 0.4 mm nozzle ---
HOUSING_XY = 60.0
HOUSING_Z = 28.0
WALL = 2.8
FLOOR = 5.0
CAVITY_XY = 44.0
CAVITY_Z = HOUSING_Z - FLOOR  # open from top

# Sliding clearance ~0.35 mm per side
CLICKER_XY = CAVITY_XY - 0.7
CLICKER_Z = 15.0
PAD_XY = CLICKER_XY - 6.0
PAD_Z = 3.2
STEM_XY = 10.0
STEM_Z = 6.0

# Detent bumps on housing walls (retention when seated)
DETENT_W = 4.0
DETENT_D = 0.55
DETENT_H = 2.2
DETENT_Z = FLOOR + 8.0

# Flex click bars in the floor
FLEX_LEN = 18.0
FLEX_W = 8.0
FLEX_T = 1.0
FLEX_GAP = 1.2


def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    mesh = trimesh.creation.box(extents=(sx, sy, sz))
    mesh.apply_transform(T(x, y, z + sz / 2.0))
    return mesh


def make_housing() -> trimesh.Trimesh:
    body = box(HOUSING_XY, HOUSING_XY, HOUSING_Z)
    cavity = box(
        CAVITY_XY,
        CAVITY_XY,
        CAVITY_Z + 0.2,
        z=FLOOR,
    )
    housing = body.difference(cavity)

    # Corner chamfers via subtracting edge wedges is heavy; keep square for strength.
    # Add four retention detents on inner walls (mid cavity height).
    inset = CAVITY_XY / 2.0 - DETENT_D / 2.0 + 0.01
    for sx, sy in (
        (inset, 0.0),
        (-inset, 0.0),
        (0.0, inset),
        (0.0, -inset),
    ):
        if abs(sx) > abs(sy):
            bump = box(DETENT_D, DETENT_W, DETENT_H, x=sx, y=sy, z=DETENT_Z)
        else:
            bump = box(DETENT_W, DETENT_D, DETENT_H, x=sx, y=sy, z=DETENT_Z)
        housing = housing.union(bump)

    # Pocket in the floor so the clicker stem can reach the flex tongue
    stem_pocket = box(STEM_XY + 1.2, STEM_XY + 1.2, FLOOR - FLEX_T + 0.2, z=FLEX_T - 0.05)
    housing = housing.difference(stem_pocket)

    # Side slots under the floor so the remaining center strip can flex when pressed
    for y in (-FLEX_W / 2.0 - FLEX_GAP / 2.0, FLEX_W / 2.0 + FLEX_GAP / 2.0):
        slot = box(FLEX_LEN, FLEX_GAP, FLOOR + 0.4, y=y, z=-0.2)
        housing = housing.difference(slot)

    # Undercut from below — leaves a thin flex tongue under the stem pocket
    undercut = box(FLEX_LEN - 2.0, FLEX_W, FLOOR - FLEX_T, z=-0.05)
    housing = housing.difference(undercut)

    # Finger notch on one outer wall to help hold while inserting clicker
    notch = box(18.0, WALL + 0.4, 8.0, y=-(HOUSING_XY / 2.0) + WALL / 2.0, z=HOUSING_Z - 10.0)
    housing = housing.difference(notch)

    housing.merge_vertices()
    housing.remove_unreferenced_vertices()
    housing.fix_normals()
    return housing


def make_clicker() -> trimesh.Trimesh:
    body = box(CLICKER_XY, CLICKER_XY, CLICKER_Z)

    # Raised finger pad
    pad = box(PAD_XY, PAD_XY, PAD_Z, z=CLICKER_Z - 0.01)
    clicker = body.union(pad)

    # Center dimple (visual + thumb target)
    dimple = trimesh.creation.cylinder(radius=3.2, height=2.0, sections=48)
    dimple.apply_transform(T(0, 0, CLICKER_Z + PAD_Z - 0.6))
    clicker = clicker.difference(dimple)

    # Bottom stem that presses the flex tongue
    stem = box(STEM_XY, STEM_XY, STEM_Z, z=-STEM_Z + 0.05)
    clicker = clicker.union(stem)

    # Side grooves that pass the detents (slightly deeper than bump)
    groove_d = DETENT_D + 0.25
    groove_w = DETENT_W + 0.6
    groove_h = DETENT_H + 1.2
    # Grooves run from bottom up to just above detent height so clicker can insert,
    # leaving a solid shelf that snaps past the detent.
    for sx, sy in (
        (CLICKER_XY / 2.0 - groove_d / 2.0 + 0.02, 0.0),
        (-(CLICKER_XY / 2.0 - groove_d / 2.0 + 0.02), 0.0),
        (0.0, CLICKER_XY / 2.0 - groove_d / 2.0 + 0.02),
        (0.0, -(CLICKER_XY / 2.0 - groove_d / 2.0 + 0.02)),
    ):
        if abs(sx) > abs(sy):
            groove = box(groove_d, groove_w, groove_h + 6.0, x=sx, y=sy, z=-0.2)
        else:
            groove = box(groove_w, groove_d, groove_h + 6.0, x=sx, y=sy, z=-0.2)
        clicker = clicker.difference(groove)

    # Label recess "C" mark instead of full text (reliable at 0.4 mm nozzle)
    mark = box(8.0, 2.2, 0.8, z=CLICKER_Z + PAD_Z - 0.5)
    clicker = clicker.difference(mark)
    mark2 = box(2.2, 8.0, 0.8, z=CLICKER_Z + PAD_Z - 0.5)
    clicker = clicker.difference(mark2)

    clicker.merge_vertices()
    clicker.remove_unreferenced_vertices()
    clicker.fix_normals()
    return clicker


def make_plate(housing: trimesh.Trimesh, clicker: trimesh.Trimesh) -> trimesh.Trimesh:
    """Both parts on one bed plate for Kobra X (260 mm)."""
    h = housing.copy()
    c = clicker.copy()
    # Sit both on z=0
    h.apply_translation([0, 0, -h.bounds[0][2]])
    c.apply_translation([0, 0, -c.bounds[0][2]])
    # Place side by side with 8 mm gap
    gap = 8.0
    h_w = h.extents[0]
    c_w = c.extents[0]
    h.apply_translation([-(c_w / 2.0 + gap / 2.0), 0, 0])
    c.apply_translation([h_w / 2.0 + gap / 2.0, 0, 0])
    plate = trimesh.util.concatenate([h, c])
    return plate


def report(name: str, mesh: trimesh.Trimesh) -> None:
    b = mesh.bounds
    ext = mesh.extents
    print(
        f"{name}: watertight={mesh.is_watertight} volume={mesh.is_volume} "
        f"extents={ext.round(2)} mm  faces={len(mesh.faces)} "
        f"z=[{b[0][2]:.2f},{b[1][2]:.2f}]"
    )
    if ext[0] > 260 or ext[1] > 260 or ext[2] > 260:
        raise SystemExit(f"{name} exceeds Kobra X build volume 260³ mm")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    housing = make_housing()
    clicker = make_clicker()
    # Rest housing and clicker on bed (z=0)
    housing.apply_translation([0, 0, -housing.bounds[0][2]])
    clicker.apply_translation([0, 0, -clicker.bounds[0][2]])
    plate = make_plate(housing, clicker)

    report("housing", housing)
    report("clicker", clicker)
    report("plate", plate)

    housing.export(OUT / "klick_housing.stl")
    clicker.export(OUT / "klick_clicker.stl")
    plate.export(OUT / "klick_plate_kobra_x.stl")
    print(f"Wrote STLs to {OUT}")


if __name__ == "__main__":
    main()
