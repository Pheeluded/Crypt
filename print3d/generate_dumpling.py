#!/usr/bin/env python3
"""
Dumpling shell (cream) + insertable Clicker mechanism (lime).

The mechanism is a separate print-in-place part you SET INTO the dumpling.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent / "stl"

COLOR_SHELL = "Cream / dough (PLA)"
COLOR_MECH = "Lime / Clicker mechanism (PLA)"

# Dumpling shell
SHELL_RX, SHELL_RY, SHELL_RZ = 30.0, 24.0, 20.0

# Insertable Clicker mechanism — sized like common fidget clicker inserts (~20 mm)
MECH_OD = 20.0
MECH_ID = 14.0
MECH_H = 15.0
GAP = 0.70  # FDM clearance inside print-in-place mechanism
POCKET_CLEAR = 0.35  # radial clearance shell ↔ mechanism
BUTTON_R = 6.2
BUTTON_H = 4.0
SPRING_T = 1.1


def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def ellipsoid(rx, ry, rz):
    s = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    s.apply_scale([rx, ry, rz])
    return s


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    m = trimesh.creation.box(extents=(sx, sy, sz))
    m.apply_transform(T(x, y, z + sz / 2.0))
    return m


def cyl(r, h, z=0.0, sections=48):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    m.apply_transform(T(0, 0, z + h / 2.0))
    return m


def settle(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    mesh = mesh.copy()
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
    return mesh


def make_mechanism() -> trimesh.Trimesh:
    """
    Print-in-place Clicker mechanism you insert into the dumpling.

    - Outer cup seats in the shell pocket
    - Inner plunger + side flex springs give the click
    - Printed as one piece (lime), then pushed into the cream shell
    """
    # Outer cup wall
    outer = cyl(MECH_OD / 2.0, MECH_H)
    inner_cut = cyl(MECH_ID / 2.0, MECH_H + 0.4, z=-0.2)
    cup = outer.difference(inner_cut)

    # Floor with center hole for stem guidance
    floor = cyl(MECH_OD / 2.0 - 0.05, 1.6)
    floor_hole = cyl(3.2, 2.2, z=-0.3)
    floor = floor.difference(floor_hole)
    cup = cup.union(floor)

    # Retention flange at bottom (snaps under shell nubs)
    flange = cyl(MECH_OD / 2.0 + 0.9, 1.4, z=-0.2)
    cup = cup.union(flange)

    # Detent nubs on inner wall (plunger clicks past these)
    cup_nubs = []
    for ang in (0, 90, 180, 270):
        rad = np.deg2rad(ang)
        nx = np.cos(rad) * (MECH_ID / 2.0 - 0.35)
        ny = np.sin(rad) * (MECH_ID / 2.0 - 0.35)
        nub = cyl(0.55, 1.6, z=MECH_H * 0.45, sections=16)
        nub.apply_translation([nx, ny, 0])
        cup_nubs.append(nub)
    cup = cup.union(trimesh.util.concatenate(cup_nubs))

    # --- Inner plunger (print-in-place, separated by GAP) ---
    plunger_r = MECH_ID / 2.0 - GAP
    plunger = cyl(plunger_r, 7.0, z=MECH_H - 7.0 - 0.5)
    # Button top (proud of cup)
    button = cyl(BUTTON_R, BUTTON_H, z=MECH_H - 1.0)
    plunger = plunger.union(button)
    # Stem down through floor hole
    stem = cyl(2.6, MECH_H - 2.0, z=1.2)
    plunger = plunger.union(stem)

    # Flex spring arms from plunger sides (thin cantilevers)
    arms = []
    for ang in (45, 225):
        rad = np.deg2rad(ang)
        # arm extends outward then has a tip that rides the detent
        arm_len = plunger_r + 1.8
        arm = box(arm_len, SPRING_T, 1.4, x=arm_len / 2.0 - 0.5, z=MECH_H * 0.38)
        rot = trimesh.transformations.rotation_matrix(rad, [0, 0, 1])
        arm.apply_transform(rot)
        # tip nub
        tip_x = np.cos(rad) * (plunger_r + 0.9)
        tip_y = np.sin(rad) * (plunger_r + 0.9)
        tip = cyl(0.6, 1.5, z=MECH_H * 0.36, sections=12)
        tip.apply_translation([tip_x, tip_y, 0])
        arms.append(arm.union(tip))
    plunger = plunger.union(trimesh.util.concatenate(arms))

    # Thumb dimple
    dimple = trimesh.creation.icosphere(subdivisions=2, radius=2.2)
    dimple.apply_translation([0, 0, MECH_H - 1.0 + BUTTON_H - 0.4])
    plunger = plunger.difference(dimple)

    # Combine cup + plunger as one print-in-place mesh (they don't union solids overlapping;
    # they are separate bodies in one file — concatenate keeps both for single STL print)
    mech = trimesh.util.concatenate([cup, plunger])
    # Trimesh concatenate of non-watertight multi-body is fine for printing
    return mech


def make_shell() -> trimesh.Trimesh:
    """Cream dumpling with a cylindrical pocket for the Clicker mechanism."""
    body = ellipsoid(SHELL_RX, SHELL_RY, SHELL_RZ)
    flat_cut = box(SHELL_RX * 2.4, SHELL_RY * 2.4, SHELL_RZ * 0.35, z=-SHELL_RZ - 0.05)
    body = body.difference(flat_cut)
    lift = SHELL_RZ * 0.35
    body.apply_translation([0, 0, lift])

    pocket_r = MECH_OD / 2.0 + POCKET_CLEAR
    pocket_h = MECH_H + 2.0
    # Pocket from top down
    pocket = cyl(pocket_r, pocket_h, z=lift + SHELL_RZ * 0.15)
    # Open top chimney
    chimney = cyl(pocket_r, SHELL_RZ, z=lift + SHELL_RZ * 0.4)
    # Flange recess near bottom of pocket so mechanism flange can snap under nubs
    flange_recess = cyl(pocket_r + 1.1, 2.0, z=lift + SHELL_RZ * 0.15)
    cavity = pocket.union(chimney).union(flange_recess)
    shell = body.difference(cavity)

    # Pleats
    pleats = []
    n = 11
    for i in range(n):
        t = (i / (n - 1)) * 2.0 - 1.0
        x = t * (SHELL_RX * 0.7)
        z = lift + SHELL_RZ * 0.78 - (t * t) * 5.5
        ridge = box(2.0, SHELL_RY * 0.55, 3.8, x=x, y=0, z=z - 1.8)
        angle = np.deg2rad(t * 14.0)
        rot = trimesh.transformations.rotation_matrix(angle, [0, 0, 1], point=[x, 0, 0])
        ridge.apply_transform(rot)
        pleats.append(ridge)
    shell = shell.union(trimesh.util.concatenate(pleats))

    # Retention nubs — mechanism flange snaps under these when inserted from top
    nub_z = lift + SHELL_RZ * 0.15 + 2.4
    for ang in (0, 90, 180, 270):
        rad = np.deg2rad(ang)
        nx = np.cos(rad) * (pocket_r - 0.2)
        ny = np.sin(rad) * (pocket_r - 0.2)
        nub = cyl(0.8, 2.0, z=nub_z, sections=16)
        nub.apply_translation([nx, ny, 0])
        shell = shell.union(nub)

    shell.merge_vertices()
    shell.remove_unreferenced_vertices()
    try:
        shell.fix_normals()
    except Exception:
        pass
    return shell


def make_plate(shell: trimesh.Trimesh, mech: trimesh.Trimesh) -> trimesh.Trimesh:
    s = settle(shell)
    m = settle(mech)
    gap = 14.0
    s.apply_translation([-(m.extents[0] / 2.0 + gap / 2.0), 0, 0])
    m.apply_translation([s.extents[0] / 2.0 + gap / 2.0, 0, 0])
    plate = trimesh.util.concatenate([s, m])
    if any(plate.extents[i] > 250 for i in range(3)):
        raise SystemExit(f"Plate too large for Kobra X: {plate.extents}")
    return plate


def report(name: str, mesh: trimesh.Trimesh) -> None:
    print(
        f"{name}: extents={np.array(mesh.extents).round(2)} "
        f"faces={len(mesh.faces)} zmax={mesh.bounds[1][2]:.2f}"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shell = settle(make_shell())
    mech = settle(make_mechanism())
    plate = make_plate(shell, mech)

    report("dumpling_shell (cream)", shell)
    report("clicker_mechanism (lime, insertable)", mech)
    report("plate_kobra_x", plate)

    # Keep old core name as alias? Prefer clear names.
    shell.export(OUT / "dumpling_shell.stl")
    mech.export(OUT / "clicker_mechanism.stl")
    # Compatibility alias for earlier docs
    mech.export(OUT / "dumpling_core.stl")
    plate.export(OUT / "dumpling_plate_kobra_x.stl")

    meta = Path(__file__).resolve().parent / "DUMPLING_COLORS.txt"
    meta.write_text(
        "Dumpling Clicker — insertable mechanism\n"
        "======================================\n"
        f"dumpling_shell.stl       ->  {COLOR_SHELL}\n"
        f"clicker_mechanism.stl    ->  {COLOR_MECH}\n"
        "\n"
        "Assembly: push the lime Clicker mechanism into the top hole\n"
        "of the cream dumpling until the flange snaps under the nubs.\n"
        "Press the button on the mechanism to click.\n"
        "\n"
        "Pocket ID ≈ 20.7 mm  |  Mechanism OD = 20.0 mm\n"
        "Plate: dumpling_plate_kobra_x.stl\n",
        encoding="utf-8",
    )
    print(f"Wrote STLs to {OUT}")


if __name__ == "__main__":
    main()
