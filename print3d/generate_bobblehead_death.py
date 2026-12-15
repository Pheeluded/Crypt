#!/usr/bin/env python3
"""Bobblehead Death (Grim Reaper) with scythe — Anycubic Kobra X, supports needed."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent / "stl"

HEAD_R = 20.0
BODY_H = 52.0
BASE_R = 20.0
SPRING_H = 14.0
SPRING_OD = 8.0
PEG_R = 2.4
SOCKET_R = 2.7


def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4)
    m[:3, 3] = (x, y, z)
    return m


def box(sx, sy, sz, x=0.0, y=0.0, z=0.0):
    m = trimesh.creation.box(extents=(sx, sy, sz))
    m.apply_transform(T(x, y, z + sz / 2.0))
    return m


def cyl(r, h, z=0.0, sections=48):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    m.apply_transform(T(0, 0, z + h / 2.0))
    return m


def sphere(r, subdivisions=3):
    return trimesh.creation.icosphere(subdivisions=subdivisions, radius=r)


def settle(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    mesh = mesh.copy()
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
    return mesh


def make_body() -> trimesh.Trimesh:
    """Hooded cloak body on a round base, neck peg, hand grip for scythe."""
    base = cyl(BASE_R, 3.2)
    # Inner torso
    torso = cyl(8.0, BODY_H * 0.55, z=3.2)
    body = base.union(torso)

    # Cloak flare
    cloak = cyl(15.0, BODY_H * 0.55, z=3.2)
    cloak_in = cyl(11.5, BODY_H * 0.55 + 0.4, z=3.0)
    cloak = cloak.difference(cloak_in)
    # Front opening
    opening = box(10.0, 18.0, BODY_H * 0.5, y=11.0, z=4.0)
    cloak = cloak.difference(opening)
    body = body.union(cloak)

    # Shoulders / hood shoulders
    shoulders = sphere(12.0)
    shoulders.apply_scale([1.2, 0.8, 0.55])
    shoulders.apply_translation([0, 0, 3.2 + BODY_H * 0.58])
    body = body.union(shoulders)

    # Hood cowl (hollow-ish ring behind neck)
    hood = sphere(14.0)
    hood.apply_scale([1.05, 1.0, 0.85])
    hood.apply_translation([0, -2.0, 3.2 + BODY_H * 0.72])
    hood_cut = sphere(11.0)
    hood_cut.apply_translation([0, 2.5, 3.2 + BODY_H * 0.7])
    hood = hood.difference(hood_cut)
    # Open front of hood
    hood_front = box(20, 16, 20, y=8.0, z=3.2 + BODY_H * 0.55)
    hood = hood.difference(hood_front)
    body = body.union(hood)

    # Arms — left hangs, right holds scythe (socket)
    # Left arm
    left = cyl(3.0, 20.0, sections=24)
    left.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(75), [1, 0, 0]))
    left.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(-22), [0, 0, 1]))
    left.apply_translation([-11.0, 3.0, 3.2 + BODY_H * 0.52])
    left_hand = sphere(3.4, subdivisions=2)
    left_hand.apply_translation([-12.5, 13.0, 3.2 + BODY_H * 0.38])
    body = body.union(left).union(left_hand)

    # Right arm raised slightly to hold staff
    right = cyl(3.0, 18.0, sections=24)
    right.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(55), [1, 0, 0]))
    right.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(25), [0, 0, 1]))
    right.apply_translation([11.0, 2.0, 3.2 + BODY_H * 0.55])
    # Grip block with vertical hole for scythe staff
    grip = box(7.0, 7.0, 10.0, x=13.5, y=12.0, z=3.2 + BODY_H * 0.40)
    hole = cyl(2.35, 12.0, z=3.2 + BODY_H * 0.38)
    hole.apply_translation([13.5, 12.0, 0])
    grip = grip.difference(hole)
    body = body.union(right).union(grip)

    # Neck stump + peg
    neck = cyl(4.5, 3.5, z=3.2 + BODY_H * 0.70)
    peg = cyl(PEG_R, 6.0, z=3.2 + BODY_H * 0.70 + 3.0)
    body = body.union(neck).union(peg)

    body.merge_vertices()
    body.remove_unreferenced_vertices()
    try:
        body.fix_normals()
    except Exception:
        pass
    return body


def make_head() -> trimesh.Trimesh:
    """Oversized skull bobble head."""
    skull = sphere(HEAD_R)
    # Flatten bottom for socket
    cut = box(HEAD_R * 2.2, HEAD_R * 2.2, HEAD_R * 0.32, z=-HEAD_R - 0.05)
    skull = skull.difference(cut)
    skull.apply_translation([0, 0, HEAD_R * 0.32])

    # Cheek hollows
    for side in (-1, 1):
        cheek = sphere(7.5, subdivisions=2)
        cheek.apply_translation([side * 10.0, 8.0, HEAD_R * 0.35])
        skull = skull.difference(cheek)

    # Eye sockets
    for side in (-1, 1):
        eye = sphere(5.5, subdivisions=2)
        eye.apply_translation([side * 7.0, HEAD_R * 0.72, HEAD_R * 0.62])
        skull = skull.difference(eye)

    # Nasal cavity (triangle-ish via cone-ish cut)
    nose = sphere(3.5, subdivisions=2)
    nose.apply_scale([0.55, 1.0, 1.3])
    nose.apply_translation([0, HEAD_R * 0.78, HEAD_R * 0.42])
    skull = skull.difference(nose)

    # Jaw / teeth bar
    jaw = box(16.0, 6.0, 5.0, y=HEAD_R * 0.55, z=HEAD_R * 0.12)
    teeth_cut = box(14.0, 3.0, 2.2, y=HEAD_R * 0.72, z=HEAD_R * 0.22)
    skull = skull.union(jaw).difference(teeth_cut)
    # Tooth notches
    for tx in (-5.0, -1.5, 2.0, 5.5):
        notch = box(1.6, 3.5, 2.5, x=tx, y=HEAD_R * 0.7, z=HEAD_R * 0.18)
        skull = skull.difference(notch)

    # Cranium ridge
    ridge = sphere(HEAD_R + 0.8)
    ridge_cut = box((HEAD_R + 1) * 2, (HEAD_R + 1) * 2, HEAD_R, z=-2)
    ridge = ridge.difference(ridge_cut)
    ridge.apply_translation([0, -1.0, HEAD_R * 0.55])
    face_keep = sphere(HEAD_R * 0.95)
    face_keep.apply_translation([0, HEAD_R * 0.5, HEAD_R * 0.45])
    ridge = ridge.difference(face_keep)
    skull = skull.union(ridge)

    # Socket under head
    socket = cyl(SOCKET_R, 7.0, z=-0.5)
    socket.apply_translation([0, 0, HEAD_R * 0.32 - 1.0])
    counter = cyl(SOCKET_R + 1.2, 2.5, z=-0.5)
    counter.apply_translation([0, 0, HEAD_R * 0.32 - 1.0])
    skull = skull.difference(socket.union(counter))

    skull.merge_vertices()
    skull.remove_unreferenced_vertices()
    try:
        skull.fix_normals()
    except Exception:
        pass
    return skull


def make_scythe() -> trimesh.Trimesh:
    """Scythe staff + curved blade — needs supports when printed lying or upright."""
    # Staff
    staff_len = 95.0
    staff = cyl(2.15, staff_len, sections=32)
    # Tip taper
    tip = cyl(1.6, 8.0, z=staff_len - 2)
    staff = staff.union(tip)

    # Blade: arc of boxes / spheres approximating a crescent
    blade_parts = []
    for i in range(16):
        t = i / 15.0
        ang = np.deg2rad(20 + t * 110)
        r = 22.0
        x = r * np.sin(ang)
        z = staff_len - 6 + r * (1 - np.cos(ang)) * 0.35
        # blade cross-section stretched
        seg = box(2.2, 10.0 - t * 4.0, 1.6)
        seg.apply_transform(trimesh.transformations.rotation_matrix(ang - np.pi / 2, [0, 1, 0]))
        seg.apply_translation([x * 0.15 + 4.0, 5.5, z])
        blade_parts.append(seg)
    blade = trimesh.util.concatenate(blade_parts)
    # Hub connecting blade to staff
    hub = box(5.0, 6.0, 8.0, x=2.5, y=3.0, z=staff_len - 10)
    scythe = staff.union(blade).union(hub)

    # Grip stop ring so it rests in the hand hole
    ring = cyl(3.2, 2.0, z=38.0)
    scythe = scythe.union(ring)

    scythe.merge_vertices()
    scythe.remove_unreferenced_vertices()
    try:
        scythe.fix_normals()
    except Exception:
        pass
    return scythe


def make_spring() -> trimesh.Trimesh:
    turns = 5
    samples = 180
    tube_r = 1.15
    coil_r = SPRING_OD / 2.0 - tube_r
    path = []
    for i in range(samples + 1):
        t = i / samples
        ang = t * turns * 2 * np.pi
        z = t * SPRING_H
        path.append([coil_r * np.cos(ang), coil_r * np.sin(ang), z])
    path = np.array(path)
    parts = []
    for i in range(0, len(path) - 1, 3):
        mid = (path[i] + path[min(i + 3, len(path) - 1)]) / 2.0
        seg = sphere(tube_r, subdivisions=1)
        seg.apply_translation(mid)
        parts.append(seg)
    spring = trimesh.util.concatenate(parts)
    bottom_cap = cyl(PEG_R + 0.15, 3.0, z=-1.5).difference(cyl(PEG_R + 0.05, 3.4, z=-1.7))
    top_cap = cyl(PEG_R + 0.15, 3.0, z=SPRING_H - 1.5).difference(
        cyl(PEG_R + 0.05, 3.4, z=SPRING_H - 1.7)
    )
    return trimesh.util.concatenate([spring, bottom_cap, top_cap])


def make_plate(body, head, spring, scythe) -> trimesh.Trimesh:
    b, h, s, c = map(settle, (body, head, spring, scythe))
    # Lay scythe flat on bed for stabler print with supports
    c.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(90), [0, 1, 0]))
    c = settle(c)

    gap = 8.0
    # Two rows so the long scythe still fits on a 260 mm Kobra X bed
    # Row 1: body + head + spring
    row1 = []
    x = 0.0
    for p in (b, h, s):
        p = p.copy()
        p.apply_translation([x + p.extents[0] / 2.0, 0, 0])
        x += p.extents[0] + gap
        row1.append(p)
    row1_mesh = trimesh.util.concatenate(row1)
    # Row 2: scythe centered below
    c = c.copy()
    c.apply_translation([row1_mesh.extents[0] / 2.0, -(row1_mesh.extents[1] / 2.0 + gap + c.extents[1] / 2.0), 0])
    plate = trimesh.util.concatenate([row1_mesh, c])
    mid = (plate.bounds[0] + plate.bounds[1]) / 2.0
    plate.apply_translation([-mid[0], -mid[1], -plate.bounds[0][2]])
    if any(plate.extents[i] > 255 for i in range(3)):
        raise SystemExit(f"Plate too large for Kobra X: {plate.extents}")
    return plate

def report(name, mesh):
    print(f"{name}: extents={np.array(mesh.extents).round(2)} faces={len(mesh.faces)} z={mesh.bounds[1][2]:.1f}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    body = settle(make_body())
    head = settle(make_head())
    spring = settle(make_spring())
    scythe = settle(make_scythe())
    plate = make_plate(body, head, spring, scythe)

    report("death_body", body)
    report("death_head", head)
    report("death_spring", spring)
    report("death_scythe", scythe)
    report("plate", plate)

    body.export(OUT / "death_body.stl")
    head.export(OUT / "death_head.stl")
    spring.export(OUT / "death_spring.stl")
    scythe.export(OUT / "death_scythe.stl")
    plate.export(OUT / "death_bobblehead_plate_kobra_x.stl")
    print(f"Wrote STLs to {OUT}")


if __name__ == "__main__":
    main()
