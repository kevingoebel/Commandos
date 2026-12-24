"""Shared by the scripts that make buildings. A wall runs along X with its outside at the front
(-Y in Blender, +Z in Godot), like the walls of the scenes in levels/buildings/."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "props"))
from kit import *

GREY = lambda v: (v, v, v)


def shaded(b, low=.8, high=1.15, warm=.04):
    """The next pieces get a slightly different colour."""
    v, w = b.rng.uniform(low, high), b.rng.uniform(-warm, warm)
    b.tint = (v * (1 + w), v, v * (1 - w))


def corner_stones(b, x, face, high, low=0.0, wide=(.36, .54), depth=.36, material="cut_stone"):
    """Alternating long and short stones up the end of a wall. x: the end, face: the outside."""
    z, i, s = low, 0, math.copysign(1, x)
    while z < high - .05:
        h = min(b.rng.uniform(.25, .33), high - z)
        w = wide[i % 2] * b.rng.uniform(.92, 1.08)
        shaded(b, .78, 1.12)
        b.box(material, (x + s * .03 - s * w / 2, face - .03 + depth / 2, z + h / 2), (w, depth, h - .012), jitter=.006)
        z, i = z + h, i + 1
    b.tint = GREY(1.0)


def beam(b, material, a, c, wide, high, low=.75, bright=1.1, jitter=.008):
    """A squared piece of timber between two points."""
    a, c = V(a), V(c)
    d = (c - a).normalized()
    side = Z.cross(d).normalized() if abs(d.z) < .95 else V((0, 1, 0))
    m = Matrix((d, side, d.cross(side))).transposed()
    shaded(b, low, bright)
    b.box(material, (a + c) / 2, ((c - a).length, wide, high), m, jitter, grain=0)
    b.tint = GREY(1.0)


def planks(b, material, x0, x1, bottom, top, face, openings=(), wide=(.17, .27), thick=.03, low=.65, bright=1.2):
    """Upright planks along X. bottom and top may be functions of x. Openings are (x0, x1, z0, z1)."""
    x = x0
    value = lambda f, at: f(at) if callable(f) else f
    while x < x1 - .02:
        w = min(b.rng.uniform(*wide), x1 - x)
        if x1 - x - w < .08:
            w = x1 - x
        a, c = x + .004, x + w - .004
        y = face - thick * b.rng.uniform(.6, 1.4)
        shift = b.rng.uniform(0, 3)
        spans, middle = [(value(bottom, (a + c) / 2), None)], (a + c) / 2
        cut = next((o for o in openings if o[0] < middle < o[1]), None)
        spans = [(None, cut[2]), (cut[3], None)] if cut else [(None, None)]
        shaded(b, low, bright, .06)
        for z0, z1 in spans:
            q = [(a, z0 if z0 is not None else value(bottom, a)), (c, z0 if z0 is not None else value(bottom, c)),
                 (c, z1 if z1 is not None else value(top, c)), (a, z1 if z1 is not None else value(top, a))]
            if min(q[2][1] - q[1][1], q[3][1] - q[0][1]) < .02:
                continue
            uv = lambda p: (p[1] + shift, p[0] + shift)
            b.poly([(px, y, pz) for px, pz in q], material, [uv(p) for p in q])
            for (px, z_low), (_, z_high) in ((q[0], q[3]), (q[1], q[2])):
                s = -1 if px == a else 1
                side = [(px, face, z_low), (px, y, z_low), (px, y, z_high), (px, face, z_high)]
                b.poly(side if s < 0 else side[::-1], material, [(p[2] + shift, p[1]) for p in (side if s < 0 else side[::-1])])
            b.poly([(a, face, q[0][1]), (c, face, q[1][1]), (c, y, q[1][1]), (a, y, q[0][1])], material)
        x += w
    b.tint = GREY(1.0)


CLAY = ((1.00, .62, .42), (.92, .54, .36), (1.08, .72, .50), (.80, .48, .35), (1.0, .66, .47), (.70, .47, .37), (1.12, .82, .60))


def tiles(b, eave, along, up, width, length, keep=lambda x, y: True, wide=.25, step=.34):
    """Curved clay tiles, one by one. keep: whether the tile at this place is there."""
    along, up = V(along).normalized(), V(up).normalized()
    out = along.cross(up).normalized()
    r = b.rng
    columns, rows = round(width / wide), math.ceil(length / step)
    wide = width / columns
    arc = [(-.5, .012), (-.30, .058), (0, .078), (.30, .058), (.5, .012)]
    for row in range(rows):
        for column in range(columns):
            x, y = (column + .5) * wide, row * step
            if not keep(x, y + step / 2):
                continue
            colour, v = r.choice(CLAY), r.uniform(.80, 1.12) * (.62 if r.random() < .07 else 1)
            b.tint = tuple(c * v for c in colour)
            turned, low = r.gauss(0, .022), r.uniform(-.022, .022)
            place = lambda s, d, h: V(eave) + along * (x + s * wide - turned * d) + up * (y + d) + out * h
            end = min(step + .06, length - y + .04)
            front = [place(s, low, h + .035) for s, h in arc]
            back = [place(s, end, h) for s, h in arc]
            lower = [place(s, low, max(h - .012, .0)) for s, h in arc]
            normals = [(along * s * .9 + out).normalized() for s, _ in arc]
            shift = V((r.random(), r.random()))
            for i in range(4):
                uv = lambda k, d: (arc[k][0] * wide + shift.x, d + shift.y)
                b.poly([front[i], front[i + 1], back[i + 1], back[i]], "clay", [uv(i, 0), uv(i + 1, 0), uv(i + 1, end), uv(i, end)],
                       [normals[i], normals[i + 1], normals[i + 1], normals[i]], True)
                b.poly([lower[i], lower[i + 1], front[i + 1], front[i]], "clay")
    b.tint = GREY(1.0)


def ridge(b, a, c, radius=.13, step=.36):
    """Half-round tiles along a ridge."""
    a, c = V(a), V(c)
    count = round((c - a).length / step)
    d = (c - a) / count
    side = d.normalized().cross(Z).normalized()
    for i in range(count):
        colour, v = b.rng.choice(CLAY), b.rng.uniform(.8, 1.1)
        b.tint = tuple(k * v for k in colour)
        rows = [[a + d * (i + e) + (side * math.cos(t) * 1.1 + Z * math.sin(t)) * (radius + g) for t in [math.pi * (k - .5) / 6 for k in range(8)]] for e, g in ((0, .018), (1.08, 0))]
        b.grid("clay", rows, flip=True)
    b.tint = GREY(1.0)


def export(folder, name, parts):
    """parts: (name, model, place, degrees around the vertical axis)."""
    out = os.path.join(ROOT, "assets", "models", folder)
    os.makedirs(out, exist_ok=True)
    count = 0
    for part, b, place, angle in parts:
        o = b.finish(part)
        o.location, o.rotation_euler.z = place, math.radians(angle)
        count += sum(len(p.vertices) - 2 for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    print("built", name, count, "triangles")
