"""Rocks from a seed and a few numbers: a ball, flattened by random cuts and roughened."""
import math, os, sys
import bmesh
from mathutils import Vector as V, noise

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "props"))
from kit import Prop, Z, box_uv


def rock(seed, size=(1.0, .8, .7), cuts=14, detail=4, rough=.06, tone=1.0, b=None, place=(0, 0, 0)):
    """size: width, depth and height above the ground in metres. cuts: fewer make it more angular.
    detail: 3 for small rocks, 4 for large ones."""
    b = b or Prop(seed)
    r, place = b.rng, V(place)
    planes = []
    for _ in range(cuts):
        n = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))).normalized()
        planes.append((n, r.uniform(.62, .88)))
    shift = V((seed * 7.3, seed * 3.1, seed * 1.7)) + place
    ball = bmesh.new()
    bmesh.ops.create_icosphere(ball, subdivisions=detail, radius=1)
    points = []
    for v in ball.verts:
        n = v.co.normalized()
        far = min([1.0] + [d / n.dot(m) for m, d in planes if n.dot(m) > .05])
        far *= 1 + rough * noise.noise(n * 2.3 + shift) * 2 + rough * noise.noise(n * 6 + shift)
        p = n * far
        points.append(V((p.x * size[0] * .62, p.y * size[1] * .62, (p.z + .42) * size[2] * .82)))
    faces = [[v.index for v in f.verts] for f in ball.faces if max(points[v.index].z for v in f.verts) > -.06]
    ball.free()
    # Soft where the surface is nearly flat, hard at the edges.
    flat = [(points[c] - points[a]).cross(points[e] - points[a]).normalized() * -1 for a, e, c in faces]
    around = [[] for _ in points]
    for f, n in zip(faces, flat):
        for i in f:
            around[i].append(n)
    value = r.uniform(.88, 1.1) * tone
    for f, n in zip(faces, flat):
        normals = [sum([m for m in around[i] if m.dot(n) > .80], V((0, 0, 0))).normalized() for i in f]
        shades = [value * (.72 + .34 * min(max(points[i].z / size[2], 0), 1)) for i in f]
        b.poly([points[i] + place for i in f], "rock", [box_uv(points[i], n) for i in f], normals, True, [(s, s, s) for s in shades])
    return b


def rocks(seed, count=5, spread=1.1, size=(.25, .7), detail=3):
    """A group: one large rock with smaller ones around it."""
    b = Prop(seed)
    r = b.rng
    for i in range(count):
        s = size[1] if i == 0 else r.uniform(size[0], size[1] * .6)
        a, d = i * 2.4 + r.uniform(-.4, .4), 0 if i == 0 else spread * r.uniform(.65, 1.0)
        rock(seed * 10 + i, (s * r.uniform(1.0, 1.4), s * r.uniform(.8, 1.1), s * r.uniform(.6, .9)), detail=detail, b=b, place=(math.cos(a) * d, math.sin(a) * d, 0))
    return b


ROCKS = {
    "rock_small_01": (rock, dict(seed=81, size=(.60, .50, .38), detail=3)),
    "rock_small_02": (rock, dict(seed=82, size=(.75, .45, .30), detail=3, cuts=9)),
    "rock_medium_01": (rock, dict(seed=83, size=(1.30, 1.0, .85), detail=3)),
    "rock_medium_02": (rock, dict(seed=84, size=(1.60, 1.0, .65), cuts=9, detail=3)),
    "rock_large_01": (rock, dict(seed=85, size=(2.40, 1.80, 1.60))),
    "rock_large_02": (rock, dict(seed=86, size=(3.10, 1.70, 1.25), cuts=10)),
    "rock_group_01": (rocks, dict(seed=87, count=4)),
}
