#!/usr/bin/env python3
"""Generate a 2-color dumpling Clicker + Kobra X print plate."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent / "stl"

# Colors (for docs / plate labels): cream dough + lime filling
COLOR_SHELL = "Cream / dough (PLA)"
COLOR_CORE = "Lime / filling (PLA)"

# Overall dumpling size (mm) — fits easily on Kobra X 260³
SHELL_RX, SHELL_RY, SHELL_RZ = 30.0, 24.0, 20.0
CORE_RX, CORE_RY, CORE_RZ = 11.5, 9.5, 8.5
STEM_R, STEM_H = 4.0, 6.5
SNAP_H = 2.2


def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def ellipsoid(rx, ry, rz, sections=48):
    s = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
    s.apply_scale([rx, ry, rz])
    return s


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    m = trimesh.creation.box(extents=(sx, sy, sz))
    m.apply_transform(T(x, y, z + sz / 2.0))
    return m


def make_shell() -> trimesh.Trimesh:
    """Cream dumpling wrapper with pleated top and cavity for the core."""
    # Keep most of the ellipsoid for a puffy dumpling; only slice a thin bottom flat
    body = ellipsoid(SHELL_RX, SHELL_RY, SHELL_RZ)
    flat_cut = box(SHELL_RX * 2.4, SHELL_RY * 2.4, SHELL_RZ * 0.35, z=-SHELL_RZ - 0.05)
    body = body.difference(flat_cut)
    lift = SHELL_RZ * 0.35
    body.apply_translation([0, 0, lift])

    # Inner cavity for core (open at top)
    cavity = ellipsoid(CORE_RX + 0.5, CORE_RY + 0.5, CORE_RZ + 1.4)
    cavity.apply_translation([0, 0, lift + SHELL_RZ * 0.25])
    top_cut = trimesh.creation.cylinder(radius=CORE_RX + 0.7, height=SHELL_RZ * 1.2, sections=48)
    top_cut.apply_transform(T(0, 0, lift + SHELL_RZ * 0.55))
    cavity = cavity.union(top_cut)
    shell = body.difference(cavity)

    # Pleat ridges along the top seam (visual dumpling folds)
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

    # Four retention nubs on the cavity wall
    nub_z = lift + SHELL_RZ * 0.22
    for ang in (0, 90, 180, 270):
        rad = np.deg2rad(ang)
        nx = np.cos(rad) * (CORE_RX + 0.15)
        ny = np.sin(rad) * (CORE_RY + 0.15)
        nub = trimesh.creation.cylinder(radius=0.75, height=2.2, sections=16)
        nub.apply_transform(T(nx, ny, nub_z))
        shell = shell.union(nub)

    shell.merge_vertices()
    shell.remove_unreferenced_vertices()
    shell.fix_normals()
    return shell


def make_core() -> trimesh.Trimesh:
    """Lime filling / press button that seats into the dumpling."""
    core = ellipsoid(CORE_RX, CORE_RY, CORE_RZ)
    # Flatten bottom of core slightly
    cut = box(CORE_RX * 2.4, CORE_RY * 2.4, CORE_RZ, z=-CORE_RZ - 0.05)
    core = core.difference(cut)
    core.apply_translation([0, 0, CORE_RZ * 0.45])

    # Stem under the core for click feel / seating depth
    stem = trimesh.creation.cylinder(radius=STEM_R, height=STEM_H, sections=32)
    stem.apply_transform(T(0, 0, -STEM_H / 2.0 + 0.4))
    core = core.union(stem)

    # Groove ring so nubs can snap past
    groove = trimesh.creation.cylinder(radius=CORE_RX + 0.05, height=2.4, sections=48)
    groove.apply_transform(T(0, 0, CORE_RZ * 0.45 + 1.2))
    inner = trimesh.creation.cylinder(radius=CORE_RX - 1.1, height=2.6, sections=48)
    inner.apply_transform(T(0, 0, CORE_RZ * 0.45 + 1.2))
    groove = groove.difference(inner)
    # Only cut grooves on the equator band of the core
    core = core.difference(groove)

    # Thumb dimple on top
    dimple = trimesh.creation.icosphere(subdivisions=2, radius=3.5)
    dimple.apply_translation([0, 0, CORE_RZ * 0.45 + CORE_RZ * 0.55])
    core = core.difference(dimple)

    core.merge_vertices()
    core.remove_unreferenced_vertices()
    core.fix_normals()
    return core


def settle(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    mesh = mesh.copy()
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
    return mesh


def make_plate(shell: trimesh.Trimesh, core: trimesh.Trimesh) -> trimesh.Trimesh:
    """Single-bed layout for Anycubic Kobra X (260×260)."""
    s = settle(shell)
    c = settle(core)
    gap = 12.0
    s_w = s.extents[0]
    c_w = c.extents[0]
    s.apply_translation([-(c_w / 2.0 + gap / 2.0), 0, 0])
    c.apply_translation([s_w / 2.0 + gap / 2.0, 0, 0])
    plate = trimesh.util.concatenate([s, c])
    # Ensure within bed
    if plate.extents[0] > 250 or plate.extents[1] > 250 or plate.extents[2] > 250:
        raise SystemExit(f"Plate too large for Kobra X: {plate.extents}")
    return plate


def report(name: str, mesh: trimesh.Trimesh) -> None:
    print(
        f"{name}: watertight={mesh.is_watertight} extents={mesh.extents.round(2)} "
        f"faces={len(mesh.faces)} zmax={mesh.bounds[1][2]:.2f}"
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    shell = settle(make_shell())
    core = settle(make_core())
    plate = make_plate(shell, core)

    report("dumpling_shell (color A)", shell)
    report("dumpling_core  (color B)", core)
    report("plate_kobra_x", plate)

    shell.export(OUT / "dumpling_shell.stl")
    core.export(OUT / "dumpling_core.stl")
    plate.export(OUT / "dumpling_plate_kobra_x.stl")

    meta = Path(__file__).resolve().parent / "DUMPLING_COLORS.txt"
    meta.write_text(
        f"Dumpling Clicker — 2-color assignment\n"
        f"=====================================\n"
        f"dumpling_shell.stl  ->  {COLOR_SHELL}\n"
        f"dumpling_core.stl   ->  {COLOR_CORE}\n"
        f"\n"
        f"Print both on one plate: dumpling_plate_kobra_x.stl\n"
        f"Then pause mid-print to swap filament, OR print separately\n"
        f"and snap the lime core into the cream shell.\n",
        encoding="utf-8",
    )
    print(f"Wrote STLs to {OUT}")


if __name__ == "__main__":
    main()
