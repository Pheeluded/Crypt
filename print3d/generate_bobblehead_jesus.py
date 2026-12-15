#!/usr/bin/env python3
"""Bobblehead Jesus — printable on Anycubic Kobra X (with supports)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

OUT = Path(__file__).resolve().parent / "stl"

# Overall size — comfortably inside 260³ mm
HEAD_R = 22.0
BODY_H = 55.0
BASE_R = 22.0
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
    """Robed figure on a round base, neck peg for the spring."""
    base = cyl(BASE_R, 3.5)
    # Torso under robe (slightly tapered via stacked cylinders)
    torso = cyl(9.0, BODY_H * 0.55, z=3.5)
    torso_mid = cyl(10.5, BODY_H * 0.25, z=3.5 + BODY_H * 0.35)
    body = base.union(torso).union(torso_mid)

    # Robe flare (outer skirt)
    skirt = cyl(14.0, BODY_H * 0.45, z=3.5)
    skirt_inner = cyl(11.5, BODY_H * 0.45 + 0.4, z=3.3)
    skirt = skirt.difference(skirt_inner)
    # Open front slit suggestion
    slit = box(6.0, 16.0, BODY_H * 0.4, y=10.0, z=4.0)
    skirt = skirt.difference(slit)
    body = body.union(skirt)

    # Shoulders / upper robe
    shoulders = sphere(11.0)
    shoulders.apply_scale([1.15, 0.75, 0.55])
    shoulders.apply_translation([0, 0, 3.5 + BODY_H * 0.62])
    body = body.union(shoulders)

    # Arms (slightly forward) — need supports when printed upright
    for side in (-1, 1):
        arm = cyl(3.2, 22.0, sections=24)
        arm.apply_transform(
            trimesh.transformations.rotation_matrix(np.deg2rad(70), [1, 0, 0])
        )
        arm.apply_transform(
            trimesh.transformations.rotation_matrix(np.deg2rad(side * 18), [0, 0, 1])
        )
        arm.apply_translation([side * 10.5, 4.0, 3.5 + BODY_H * 0.55])
        hand = sphere(3.6, subdivisions=2)
        # hand at arm end approx
        hand.apply_translation([side * 12.0, 14.0, 3.5 + BODY_H * 0.42])
        body = body.union(arm).union(hand)

    # Sash
    sash = cyl(11.2, 3.0, z=3.5 + BODY_H * 0.28)
    sash_cut = cyl(9.5, 3.4, z=3.5 + BODY_H * 0.28 - 0.2)
    sash = sash.difference(sash_cut)
    body = body.union(sash)

    # Neck stump + peg for spring
    neck = cyl(4.5, 4.0, z=3.5 + BODY_H * 0.72)
    peg = cyl(PEG_R, 6.0, z=3.5 + BODY_H * 0.72 + 3.5)
    body = body.union(neck).union(peg)

    body.merge_vertices()
    body.remove_unreferenced_vertices()
    try:
        body.fix_normals()
    except Exception:
        pass
    return body


def make_head() -> trimesh.Trimesh:
    """Oversized bobble head with hair, beard, simple face features."""
    head = sphere(HEAD_R)
    # Flatten bottom slightly for socket pad
    cut = box(HEAD_R * 2.2, HEAD_R * 2.2, HEAD_R * 0.35, z=-HEAD_R - 0.05)
    head = head.difference(cut)
    head.apply_translation([0, 0, HEAD_R * 0.35])

    # Hair dome
    hair = sphere(HEAD_R + 1.2)
    hair_cut = box((HEAD_R + 1.2) * 2.2, (HEAD_R + 1.2) * 2.2, HEAD_R + 2, z=-2)
    hair = hair.difference(hair_cut)
    hair.apply_translation([0, 0, HEAD_R * 0.55])
    # Face opening in hair
    face_cut = sphere(HEAD_R * 0.95)
    face_cut.apply_translation([0, HEAD_R * 0.55, HEAD_R * 0.45])
    hair = hair.difference(face_cut)
    head = head.union(hair)

    # Beard
    beard = sphere(HEAD_R * 0.72)
    beard.apply_scale([0.85, 0.7, 1.05])
    beard.apply_translation([0, HEAD_R * 0.25, HEAD_R * 0.05])
    # Keep lower face
    beard_keep = box(HEAD_R * 1.6, HEAD_R, HEAD_R, y=HEAD_R * 0.2, z=-2)
    # Simpler: ellipsoid chin beard
    beard = sphere(10.5, subdivisions=2)
    beard.apply_scale([0.9, 0.75, 1.15])
    beard.apply_translation([0, 8.0, HEAD_R * 0.15])
    head = head.union(beard)

    # Nose
    nose = sphere(3.2, subdivisions=2)
    nose.apply_scale([0.7, 1.1, 0.9])
    nose.apply_translation([0, HEAD_R * 0.78, HEAD_R * 0.5])
    head = head.union(nose)

    # Eyes (recessed)
    for side in (-1, 1):
        eye = sphere(2.4, subdivisions=2)
        eye.apply_translation([side * 6.5, HEAD_R * 0.82, HEAD_R * 0.62])
        head = head.difference(eye)
        pupil = sphere(1.1, subdivisions=1)
        pupil.apply_translation([side * 6.5, HEAD_R * 0.88, HEAD_R * 0.62])
        head = head.union(pupil)

    # Smile groove
    smile = cyl(6.0, 1.4, sections=24)
    smile.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(90), [0, 1, 0]))
    smile.apply_translation([0, HEAD_R * 0.72, HEAD_R * 0.32])
    # Only front bite
    smile_mask = box(14, 8, 4, y=HEAD_R * 0.7, z=HEAD_R * 0.25)
    # Use a shallow torus-like cut via small cylinder arc approximation
    for a in (-25, -10, 5, 20):
        rad = np.deg2rad(a)
        bit = cyl(1.0, 2.2, sections=12)
        bit.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(90), [1, 0, 0]))
        bit.apply_translation([np.sin(rad) * 7.0, HEAD_R * 0.86, HEAD_R * 0.34 + np.cos(rad) * 1.5])
        head = head.difference(bit)

    # Socket under head for spring peg
    socket = cyl(SOCKET_R, 7.0, z=-0.5)
    socket.apply_translation([0, 0, HEAD_R * 0.35 - 1.0])
    # Wider counterbore
    counter = cyl(SOCKET_R + 1.2, 2.5, z=-0.5)
    counter.apply_translation([0, 0, HEAD_R * 0.35 - 1.0])
    head = head.difference(socket.union(counter))

    head.merge_vertices()
    head.remove_unreferenced_vertices()
    try:
        head.fix_normals()
    except Exception:
        pass
    return head


def make_spring() -> trimesh.Trimesh:
    """Plastic coil spring — print standing; needs supports under overhanging coils."""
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

    # Sweep approximate: union of spheres/cylinders along path
    parts = []
    step = 3
    for i in range(0, len(path) - 1, step):
        p0 = path[i]
        p1 = path[min(i + step, len(path) - 1)]
        mid = (p0 + p1) / 2.0
        seg = sphere(tube_r, subdivisions=1)
        seg.apply_translation(mid)
        parts.append(seg)
    spring = trimesh.util.concatenate(parts)
    # Caps with sockets for pegs
    bottom_cap = cyl(PEG_R + 0.15, 3.0, z=-1.5)
    bottom_hole = cyl(PEG_R + 0.05, 3.4, z=-1.7)
    bottom_cap = bottom_cap.difference(bottom_hole)
    top_cap = cyl(PEG_R + 0.15, 3.0, z=SPRING_H - 1.5)
    top_hole = cyl(PEG_R + 0.05, 3.4, z=SPRING_H - 1.7)
    top_cap = top_cap.difference(top_hole)
    spring = trimesh.util.concatenate([spring, bottom_cap, top_cap])
    return spring


def make_plate(body, head, spring) -> trimesh.Trimesh:
    b, h, s = settle(body), settle(head), settle(spring)
    # Lay out on bed: body | head | spring
    gap = 12.0
    b.apply_translation([0, 0, 0])
    # place head to the right of body
    bx = b.extents[0]
    h.apply_translation([bx / 2 + gap + h.extents[0] / 2, 0, 0])
    s.apply_translation([bx / 2 + gap + h.extents[0] + gap + s.extents[0] / 2, 0, 0])
    # recenter
    plate = trimesh.util.concatenate([b, h, s])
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
    plate = make_plate(body, head, spring)

    report("jesus_body", body)
    report("jesus_head", head)
    report("jesus_spring", spring)
    report("plate", plate)

    body.export(OUT / "jesus_body.stl")
    head.export(OUT / "jesus_head.stl")
    spring.export(OUT / "jesus_spring.stl")
    plate.export(OUT / "jesus_bobblehead_plate_kobra_x.stl")
    print(f"Wrote STLs to {OUT}")


if __name__ == "__main__":
    main()
