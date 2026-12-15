#!/usr/bin/env python3
"""
Generate printable STL meshes for a handheld fidget click toy ("Klick").

Parts:
  - click_toy_body.stl     : housing with guides + click ridges
  - click_toy_button.stl   : press top with flexure click-arms
  - click_toy_onepiece.stl : print-in-place single-piece clicker

Units: millimeters. Designed for FDM (PLA/PETG), 0.4 mm nozzle.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh
from trimesh.creation import box, cylinder
from trimesh.transformations import rotation_matrix, translation_matrix


OUT_DIR = Path(__file__).resolve().parents[1] / "stl"

BODY_L, BODY_W, BODY_H = 56.0, 34.0, 22.0
WALL = 2.6
CORNER_R = 8.0

BUTTON_D = 26.0
BUTTON_TOP_H = 5.0
STEM_D = 13.0
STEM_H = 12.0

FLEX_W = 4.5
FLEX_T = 1.2


def move(mesh: trimesh.Trimesh, x=0.0, y=0.0, z=0.0) -> trimesh.Trimesh:
    m = mesh.copy()
    m.apply_transform(translation_matrix([x, y, z]))
    return m


def rot(mesh: trimesh.Trimesh, axis: str, deg: float) -> trimesh.Trimesh:
    axes = {"x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]}
    m = mesh.copy()
    m.apply_transform(rotation_matrix(np.radians(deg), axes[axis]))
    return m


def U(*meshes: trimesh.Trimesh) -> trimesh.Trimesh:
    parts = [m for m in meshes if m is not None and not m.is_empty]
    if len(parts) == 1:
        return parts[0].copy()
    out = trimesh.boolean.union(list(parts), engine="manifold")
    if out is None or out.is_empty:
        raise RuntimeError("union failed")
    return out


def D(a: trimesh.Trimesh, *cutters: trimesh.Trimesh) -> trimesh.Trimesh:
    out = a
    for c in cutters:
        out = trimesh.boolean.difference([out, c], engine="manifold")
        if out is None or out.is_empty:
            raise RuntimeError("difference failed")
    return out


def rounded_box(sx: float, sy: float, sz: float, r: float, seg: int = 32) -> trimesh.Trimesh:
    r = min(r, sx / 2 - 0.05, sy / 2 - 0.05)
    parts = [
        box(extents=[sx - 2 * r, sy, sz]),
        box(extents=[sx, sy - 2 * r, sz]),
    ]
    for sx_s in (-1, 1):
        for sy_s in (-1, 1):
            c = cylinder(radius=r, height=sz, sections=seg)
            parts.append(move(c, sx_s * (sx / 2 - r), sy_s * (sy / 2 - r), 0))
    return U(*parts)


def assert_one_component(mesh: trimesh.Trimesh, name: str) -> trimesh.Trimesh:
    parts = mesh.split(only_watertight=False)
    if len(parts) != 1:
        vols = [round(p.volume, 1) for p in parts]
        raise RuntimeError(f"{name} has {len(parts)} components, vols={vols}")
    return mesh


def finalize(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    mesh = mesh.copy()
    mesh.merge_vertices()
    mesh.update_faces(mesh.unique_faces())
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def make_body() -> trimesh.Trimesh:
    """
    Closed rounded housing, open only at the top button aperture.
    Click ridges grow inward from the long side walls.
    Guide rails grow up from the floor.
    """
    outer = rounded_box(BODY_L, BODY_W, BODY_H, CORNER_R)

    cavity = rounded_box(
        BODY_L - 2 * WALL,
        BODY_W - 2 * WALL,
        BODY_H - WALL + 0.4,
        max(1.5, CORNER_R - WALL),
    )
    cavity = move(cavity, 0, 0, WALL / 2 + 0.2)
    body = D(outer, cavity)

    # Top aperture
    body = D(
        body,
        move(cylinder(radius=BUTTON_D / 2 + 0.45, height=WALL + 4, sections=64), 0, 0, BODY_H / 2),
    )

    # Undercut ring for retention flanges
    undercut = move(
        cylinder(radius=BUTTON_D / 2 + 1.9, height=1.6, sections=64),
        0,
        0,
        BODY_H / 2 - WALL - 0.4,
    )
    keep = move(
        cylinder(radius=STEM_D / 2 + 2.2, height=2.5, sections=48),
        0,
        0,
        BODY_H / 2 - WALL - 0.4,
    )
    body = D(body, D(undercut, keep))

    floor_z = -BODY_H / 2 + WALL  # top of floor
    inner_y = BODY_W / 2 - WALL

    # Click ridges: cantilever inward from ±Y walls, overlapping wall solid
    ridge_z = floor_z + 6.5
    for y_s in (-1.0, 1.0):
        # Overlap 1.5 mm into the wall so boolean union merges
        ridge = box(extents=[STEM_D + 4.0, 5.0, 1.4])
        ridge = move(ridge, 0, y_s * (inner_y - 2.0), ridge_z)
        body = U(body, ridge)

    # Guide rails from floor (±X), overlapping floor
    for x_s in (-1.0, 1.0):
        rail = box(extents=[1.8, 6.0, 9.0])
        # bottom of rail overlaps floor by ~1 mm
        rail = move(rail, x_s * (STEM_D / 2 + 2.6), 0, floor_z + 4.0)
        body = U(body, rail)

    # Shallow exterior grip grooves (must not cut through 2.6 mm wall)
    for y_s in (-1.0, 1.0):
        groove = rot(cylinder(radius=4.0, height=BODY_L - 22, sections=36), "y", 90)
        groove = move(groove, 0, y_s * (BODY_W / 2 + 2.9), 1.0)
        body = D(body, groove)

    body = D(body, move(box(extents=[20.0, 7.0, 0.5]), 0, 0, -BODY_H / 2 + 0.2))
    body = finalize(body)
    return assert_one_component(body, "body")


def make_button() -> trimesh.Trimesh:
    """
    Top disc + stem + retention flanges + two flexure arms with hooks.
    All solids overlap generously so the result is one component.
    """
    top = cylinder(radius=BUTTON_D / 2, height=BUTTON_TOP_H, sections=64)
    cap = move(
        cylinder(radius=BUTTON_D / 2 - 1.0, height=1.0, sections=64),
        0,
        0,
        BUTTON_TOP_H / 2 + 0.35,
    )
    stem = move(
        cylinder(radius=STEM_D / 2, height=STEM_H, sections=48),
        0,
        0,
        -BUTTON_TOP_H / 2 - STEM_H / 2 + 0.4,  # overlap into top disc
    )
    button = U(top, cap, stem)

    # Retention collar — ring under the top that snaps into body undercut.
    # Built as annulus overlapping the stem so it stays one solid.
    collar_outer = move(
        cylinder(radius=STEM_D / 2 + 2.4, height=1.5, sections=48),
        0,
        0,
        -BUTTON_TOP_H / 2 - 2.2,
    )
    collar_inner = move(
        cylinder(radius=STEM_D / 2 - 1.0, height=2.0, sections=48),
        0,
        0,
        -BUTTON_TOP_H / 2 - 2.2,
    )
    button = U(button, D(collar_outer, collar_inner))

    # Guide slots for body rails (±X). Cut after collar; slots are narrow
    # so most of the collar remains.
    for x_s in (-1.0, 1.0):
        slot = box(extents=[2.4, 6.2, STEM_H + 1])
        slot = move(slot, x_s * (STEM_D / 2 - 0.1), 0, -BUTTON_TOP_H / 2 - STEM_H / 2)
        button = D(button, slot)

    # Flexure arms with hooks — root overlaps stem
    arm_z = -BUTTON_TOP_H / 2 - 7.0
    for y_s in (-1.0, 1.0):
        root = box(extents=[FLEX_W, 4.0, 3.5])
        root = move(root, 0, y_s * (STEM_D / 2 - 0.2), arm_z + 1.0)  # into stem
        leaf = box(extents=[FLEX_W, 7.0, FLEX_T])
        leaf = move(leaf, 0, y_s * (STEM_D / 2 + 3.5), arm_z)
        hook = box(extents=[FLEX_W, 1.8, 1.8])
        hook = move(hook, 0, y_s * (STEM_D / 2 + 6.6), arm_z + 0.8)
        button = U(button, root, leaf, hook)

    dimple = move(
        cylinder(radius=3.8, height=1.2, sections=32),
        0,
        0,
        BUTTON_TOP_H / 2 + 0.55,
    )
    button = D(button, dimple)
    button = finalize(button)
    return assert_one_component(button, "button")


def make_onepiece() -> trimesh.Trimesh:
    """
    Print-in-place clicker: outer frame + center pad on four flexure beams.
    Detent bumps on the pad snap past ridges on the frame.
    """
    frame_l, frame_w, frame_t = 50.0, 36.0, 8.0
    inner_l, inner_w = 34.0, 22.0
    pad_d = 16.0
    beam_t = 1.2
    beam_w = 3.4

    frame = D(
        rounded_box(frame_l, frame_w, frame_t, 6.0),
        rounded_box(inner_l, inner_w, frame_t + 2, 3.0),
    )

    pad = cylinder(radius=pad_d / 2, height=frame_t - 0.4, sections=64)
    pad = D(
        pad,
        move(cylinder(radius=3.5, height=1.2, sections=32), 0, 0, (frame_t - 0.4) / 2 + 0.2),
    )

    # Diagonal beams: one solid per corner bridging pad → frame
    for ang in (45.0, 135.0, 225.0, 315.0):
        # Long beam that overlaps both pad and frame wall
        beam = box(extents=[16.0, beam_w, beam_t])
        beam = rot(beam, "z", ang)
        rad = 11.0
        beam = move(beam, rad * np.cos(np.radians(ang)), rad * np.sin(np.radians(ang)), 0)
        pad = U(pad, beam)

    # Detent bumps on pad
    for x_s in (-1.0, 1.0):
        bump = move(box(extents=[2.0, 4.5, frame_t - 1.2]), x_s * (pad_d / 2 - 0.2), 0, 0)
        pad = U(pad, bump)

    # Ridges on frame — overlap into frame wall
    for x_s in (-1.0, 1.0):
        ridge = box(extents=[2.5, 5.5, 2.2])
        ridge = move(ridge, x_s * (inner_l / 2 - 0.2), 0, 0)
        frame = U(frame, ridge)

    toy = U(frame, pad)

    for y_s in (-1.0, 1.0):
        scoop = rot(cylinder(radius=5.0, height=frame_l - 16, sections=36), "y", 90)
        scoop = move(scoop, 0, y_s * (frame_w / 2 + 3.3), 0)
        toy = D(toy, scoop)

    toy = finalize(toy)
    return assert_one_component(toy, "onepiece")


def make_preview() -> trimesh.Trimesh:
    body = make_body()
    button = move(make_button(), 0, 0, BODY_H / 2 - BUTTON_TOP_H / 2 + 1.0)
    return trimesh.util.concatenate([body, button])


def export_stl(mesh: trimesh.Trimesh, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        mesh.process(validate=True)
    except Exception:
        pass
    if mesh.volume < 0:
        mesh.invert()
    mesh.export(path)
    print(
        f"Wrote {path.name:36s} faces={len(mesh.faces):5d}  "
        f"watertight={mesh.is_watertight}  vol={mesh.volume:.0f} mm³  "
        f"size={np.array(mesh.extents).round(1)}"
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    body = make_body()
    button = make_button()
    onepiece = make_onepiece()
    preview = make_preview()

    export_stl(body, OUT_DIR / "click_toy_body.stl")
    export_stl(button, OUT_DIR / "click_toy_button.stl")
    export_stl(onepiece, OUT_DIR / "click_toy_onepiece.stl")
    export_stl(preview, OUT_DIR / "click_toy_preview_assembly.stl")

    for name, m in [("body", body), ("button", button), ("onepiece", onepiece)]:
        n = len(m.split(only_watertight=False))
        print(f"check {name}: components={n} watertight={m.is_watertight}")
        if n != 1:
            raise SystemExit(f"{name} still disconnected")


if __name__ == "__main__":
    main()
