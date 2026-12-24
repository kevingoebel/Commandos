"""Builds every prop and exports it to assets/models/props/. Run from the project folder:

    blender -b --factory-startup -P art_source/props/build.py -- [preview folder]

Units are metres, the front faces -Y and the origin is on the ground, as described in
docs/ASSET_GUIDELINES.md. Materials only have a name here. On import, Godot replaces those that
also exist in assets/materials/; see core/import_materials.gd."""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models", "props")
TEXTURES = os.path.join(ROOT, "assets", "textures")
# Materials without a file in assets/materials/ keep these colours.
COLOURS = {"iron": (.09, .09, .10), "brass": (.55, .40, .16), "black": (.03, .03, .03), "paper": (.82, .77, .62), "canvas": (.42, .40, .28),
           "cream": (.75, .70, .55), "white_paint": (.72, .72, .68), "shutter": (.16, .27, .24), "red": (.45, .08, .05), "rope": (.5, .42, .28)}


class Prop:
    """Collects polygons with a material and UVs in metres."""

    def __init__(self, seed=1):
        self.verts, self.faces, self.uvs, self.mats, self.normals, self.names = [], [], [], [], [], []
        self.smooth = []
        self.rng = random.Random(seed)

    def poly(self, points, material, uvs=None, normals=None, smooth=False):
        if material not in self.names:
            self.names.append(material)
        points = [V(p) for p in points]
        n = (points[1] - points[0]).cross(points[-1] - points[0])
        n = n.normalized() if n.length > 1e-9 else V((0, 0, 1))
        if uvs is None:
            uvs = [box_uv(p, n) for p in points]
        start = len(self.verts)
        self.verts += points
        self.faces.append(tuple(range(start, start + len(points))))
        self.uvs.append(uvs)
        self.normals.append(normals or [n] * len(points))
        self.mats.append(self.names.index(material))
        self.smooth.append(smooth)

    def box(self, material, centre, size, turn=None, jitter=0.0, grain=None):
        """grain: the axis (0-2) the planks run along, so the texture follows them."""
        c, h, turn = V(centre), V(size) / 2, turn or Matrix()
        j = lambda: V([self.rng.uniform(-jitter, jitter) for _ in range(3)])
        corners = {(x, y, z): V((x * h.x, y * h.y, z * h.z)) + j() for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)}
        shift = V([self.rng.uniform(0, 2) for _ in range(2)])
        for axis in range(3):
            a, b = [i for i in range(3) if i != axis]
            for s in (-1, 1):
                ring = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = [0, 0, 0]
                    k[axis], k[a], k[b] = s, u, v
                    ring.append(corners[tuple(k)])
                if (ring[1] - ring[0]).cross(ring[-1] - ring[0])[axis] * s < 0:
                    ring.reverse()
                across, up = a, b
                if grain == b:
                    across, up = b, a
                self.poly([c + turn @ p for p in ring], material, [(p[across] + shift.x, p[up] + shift.y) for p in ring])

    def tube(self, material, points, radii, sides=10, caps=True):
        points = [V(p) for p in points]
        radii = radii if isinstance(radii, (list, tuple)) else [radii] * len(points)
        rings, along = [], 0.0
        side = None
        for i, p in enumerate(points):
            d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            side = d.orthogonal().normalized() if side is None else (side - d * side.dot(d)).normalized()
            up = d.cross(side)
            if i:
                along += (p - points[i - 1]).length
            rings.append([(p + (side * math.cos(t) + up * math.sin(t)) * radii[i], side * math.cos(t) + up * math.sin(t), (t / math.tau * max(radii) * 6.28, along))
                          for t in [math.tau * k / sides for k in range(sides + 1)]])
        for r0, r1 in zip(rings, rings[1:]):
            for k in range(sides):
                q = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
                self.poly([x[0] for x in q], material, [x[2] for x in q], [x[1] for x in q], True)
        if caps:
            self.poly([x[0] for x in rings[0][:-1]][::-1], material)
            self.poly([x[0] for x in rings[-1][:-1]], material)

    def grid(self, material, rows, closed=False, flip=False, scale=1.0, start=0.0):
        """A smooth surface through rows of points."""
        rows = [[V(p) for p in r] for r in rows]
        n, m = len(rows), len(rows[0])
        at = lambda i, k: rows[min(max(i, 0), n - 1)][k % (m - 1) if closed else min(max(k, 0), m - 1)]
        def normal(i, k):
            x = (at(i, k + 1) - at(i, k - 1)).cross(at(i + 1, k) - at(i - 1, k))
            x = x.normalized() if x.length > 1e-9 else V((0, 0, 1))
            return -x if flip else x
        u = [[0.0] * m for _ in rows]
        v = [[start] * m for _ in rows]
        for i in range(n):
            for k in range(m):
                if k: u[i][k] = u[i][k - 1] + (rows[n // 2][k] - rows[n // 2][k - 1]).length * scale
                if i: v[i][k] = v[i - 1][k] + (rows[i][k] - rows[i - 1][k]).length * scale
        for i in range(n - 1):
            for k in range(m - 1):
                q = [(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)]
                if flip: q.reverse()
                self.poly([rows[a][b] for a, b in q], material, [(u[a][b], v[a][b]) for a, b in q], [normal(a, b) for a, b in q], True)

    def leaf(self, points, material, normal):
        """A picture seen from both sides, and lit the same on both."""
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        self.poly(points, material, uvs, [normal] * 4, True)
        self.poly(points[::-1], material, uvs[::-1], [normal] * 4, True)

    def card(self, centre, facing, size, material="leaves", normal=None):
        """A square with a cluster of leaves, turned at random around the direction it faces."""
        f = V(facing).normalized()
        a = f.orthogonal().normalized()
        a = Matrix.Rotation(self.rng.uniform(0, math.tau), 3, f) @ a
        b = f.cross(a)
        h = size / 2
        n = V(normal or f).normalized()
        self.leaf([V(centre) - a * h - b * h, V(centre) + a * h - b * h, V(centre) + a * h + b * h, V(centre) - a * h + b * h], material, n)

    def finish(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for n in self.names:
            mesh.materials.append(material(n))
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for f in self.uvs for uv in f for c in uv])
        mesh.update()
        mesh.normals_split_custom_set([tuple(n) for f in self.normals for n in f])
        o = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(o)
        return o


def box_uv(p, n):
    a = max(range(3), key=lambda i: abs(n[i]))
    return ((p.y, p.z), (p.x, p.z), (p.x, p.y))[a]


def material(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = COLOURS.get(name, (.5, .5, .5))
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = .4 if name in ("iron", "brass", "black") else .8
        b.inputs["Metallic"].default_value = .6 if name in ("iron", "brass") else 0
        m.diffuse_color = (*(SKETCH.get(name) or c), 1)
        m.use_backface_culling = True
    return m


# Rough colours of textured materials, only for the preview.
SKETCH = {"wood": (.42, .28, .16), "wood_dark": (.25, .20, .16), "stone": (.5, .48, .42), "hay": (.62, .5, .24), "metal_green": (.18, .25, .17), "bark": (.27, .22, .16),
          "leaves": (.17, .28, .10), "grass": (.25, .35, .12), "roof_tiles": (.42, .18, .10), "slates": (.35, .33, .30), "lit_glass": (1, .75, .35), "plaster": (.6, .58, .52)}
Z = V((0, 0, 1))
turn = lambda degrees, axis="Z": Matrix.Rotation(math.radians(degrees), 3, axis)


# --- Props ---

def crate(b, size, at=(0, 0, 0), angle=0.0, material="wood"):
    """Planks inside a frame of battens."""
    w, d, h = size
    t, m, c, board = .035, turn(angle), V(at), min(.11, h / 5)
    put = lambda centre, s, grain: b.box(material, c + m @ V(centre), s, m, .002, grain)
    b.box("wood_dark", c + V((0, 0, h / 2)), (w - 2 * t, d - 2 * t, h - 2 * t), m)
    rows = max(2, round(h / .28))
    for i in range(rows):
        z, high = h * (i + .5) / rows, h / rows - .012
        for s in (-1, 1):
            put((0, s * (d / 2 - t), z), (w - .02, .024, high), 0)
            put((s * (w / 2 - t), 0, z), (.024, d - .02, high), 1)
    lids = max(2, round(d / .28))
    for i in range(lids):
        put((0, d * ((i + .5) / lids - .5), h - .014), (w, d / lids - .012, .028), 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            put((sx * (w / 2 - board / 2), sy * (d / 2 - .009), h / 2 - .014), (board, .022, h - .03), 2)
            put((sx * (w / 2 - .009), sy * (d / 2 - board / 2), h / 2 - .014), (.022, board, h - .03), 2)
        for z in (board / 2, h - board / 2 - .03):
            put((0, sx * (d / 2 - .008), z), (w - 2 * board, .020, board), 0)
            put((sx * (w / 2 - .008), 0, z), (.020, d - 2 * board, board), 1)
    return b


def crate_stack():
    b = Prop(2)
    for x, y, a in ((-.5, -.5, 1), (.5, -.5, -2), (-.5, .5, -1), (.5, .5, 2)):
        crate(b, (.97, .97, 1.0), (x, y, 0), a)
    crate(b, (1.95, .95, .98), (0, -.5, 1.0), 1)
    crate(b, (.95, .95, .98), (-.5, .5, 1.0), -3)
    crate(b, (.95, .95, .98), (.5, .5, 1.0), 2)
    return b


def crate_row():
    b = Prop(3)
    for x in (-.75, .75):
        crate(b, (1.46, 1.46, 1.0), (x, 0, 0), x)
    crate(b, (1.46, 1.46, .98), (-.75, 0, 1.0), -1)
    crate(b, (1.46, 1.46, .98), (.75, 0, 1.0), 1.5)
    return b


def crate_single(): return crate(Prop(4), (1.38, 1.38, 1.2))


def chest():
    b = crate(Prop(5), (1.0, .6, .58))
    for x in (-.3, .3):
        b.box("iron", (x, 0, .3), (.05, .625, .60))
    b.box("brass", (0, -.31, .44), (.10, .03, .12))
    return b


def stone_wall(length):
    """A dry stone wall: rough sides, and a row of loose stones on top."""
    b = Prop(int(length))
    rng, high, thick = b.rng, 1.08, .19
    n = int(length / .25)
    for s in (-1, 1):
        rows = [[(-length / 2 + length * k / n, s * (thick * (1.06 - .1 * i / 5) + (rng.uniform(-.018, .018) if 0 < k < n else 0)), high * i / 5) for k in range(n + 1)] for i in range(6)]
        b.grid("stone", rows, flip=s > 0)
        b.box("stone", (s * (length / 2 - .02), 0, high / 2), (.05, thick * 2.05, high))
    b.box("stone", (0, 0, high - .04), (length, thick * 1.9, .08))
    x = -length / 2
    while x < length / 2 - .1:
        w = min(rng.uniform(.18, .38), length / 2 - x)
        b.box("stone", (x + w / 2, rng.uniform(-.015, .015), high + .05), (w - .015, thick * 2 + rng.uniform(-.02, .05), rng.uniform(.11, .15)), turn(rng.uniform(-4, 4)), .015)
        x += w
    return b


def foliage(b, points, size, inner=None):
    """Leaf cards at (position, outward direction). Lit as one round shape."""
    for p, n in points:
        n = V(n).normalized()
        facing = (n + V([b.rng.uniform(-.7, .7) for _ in range(3)])).normalized()
        b.card(p, facing, size * b.rng.uniform(.75, 1.25), "leaves", (n + Z * .35).normalized())


def hedge():
    b = Prop(7)
    length, deep, high = 10.0, .40, 1.95
    b.box("leaves_dark", (0, 0, high / 2 - .06), (length - .16, deep * 2 - .22, high - .12))
    points, r = [], b.rng
    for i in range(880):
        face, x, z = r.random(), r.uniform(-length / 2 + .05, length / 2 - .05), r.uniform(.05, high)
        if face < .74:
            s = r.choice((-1, 1))
            points.append(((x, s * (deep - .07 + r.uniform(-.04, .03)), z), (0, s, .15)))
        elif face < .94:
            points.append(((x, r.uniform(-deep + .05, deep - .05), high - .04 + r.uniform(-.05, .05)), (0, 0, 1)))
        else:
            s = r.choice((-1, 1))
            points.append(((s * (length / 2 - .06), r.uniform(-deep, deep), z), (s, 0, .15)))
    foliage(b, points, .42)
    return b


def ivy():
    """One metre of a climbing plant, repeated upwards. Grows on the plane y = 0.06."""
    b = Prop(8)
    points = [((b.rng.uniform(-.55, .55), b.rng.uniform(-.05, .03), b.rng.uniform(0, 1)), (0, -1, .1)) for _ in range(62)]
    foliage(b, points, .30)
    for x in (-.35, .05, .4):
        b.tube("bark", [(x, .04, 0), (x + .05, .03, .35), (x - .05, .03, .7), (x, .04, 1.0)], .018, 5, False)
    return b


def ladder():
    """One metre of a ladder, repeated upwards."""
    b = Prop(9)
    for s in (-1, 1):
        b.box("wood", (s * .27, 0, .5), (.055, .075, 1.0), grain=2)
    for i in range(3):
        b.tube("wood", [(-.27, 0, (i + .5) / 3), (.27, 0, (i + .5) / 3)], .019, 7, False)
    return b


def haystack():
    b = Prop(10)
    r, rows = b.rng, []
    profile = ((.93, 0), (.97, .18), (.93, .45), (.82, .75), (.60, 1.05), (.34, 1.27), (.10, 1.38), (.01, 1.40))
    for radius, z in profile:
        row = [(math.cos(t) * radius * (1 + .05 * math.sin(3 * t + z * 4)), math.sin(t) * radius * (1 + .05 * math.sin(3 * t + z * 4)), z) for t in [math.tau * k / 22 for k in range(23)]]
        rows.append(row)
    # Only the even part of the texture, without the ridge of the thatched roof it was made for.
    b.grid("hay", rows, closed=True, scale=.45, start=1.1)
    for _ in range(150):       # loose stalks
        t, k = r.uniform(0, math.tau), r.uniform(0, 1)
        i = min(int(k * 6), 5)
        radius = profile[i][0] + (profile[i + 1][0] - profile[i][0]) * (k * 6 - i)
        z = profile[i][1] + (profile[i + 1][1] - profile[i][1]) * (k * 6 - i)
        out = V((math.cos(t), math.sin(t), 0))
        p = out * radius * .97 + Z * z
        d = (out * r.uniform(.3, 1) + V((-out.y, out.x, 0)) * r.uniform(-1, 1) - Z * r.uniform(.2, 1.4)).normalized() * r.uniform(.12, .3)
        w = d.cross(out).normalized() * .008
        b.poly([p - w, p + w, p + d + w, p + d - w], "hay", None, [out + Z * .3] * 4, True)
        b.poly([p + d - w, p + d + w, p + w, p - w], "hay", None, [out + Z * .3] * 4, True)
    b.tube("bark", [(0, 0, 1.2), (.02, 0, 1.75)], .03, 7)
    return b


def boat():
    """A rowing boat, 3.6 m long, with its bow towards the front."""
    b = Prop(11)
    outer, inner = [], []
    stations = [(-1.80, .03, .80, .30), (-1.45, .34, .72, .16), (-.9, .62, .66, .07), (-.2, .74, .62, .04), (.6, .72, .62, .05), (1.25, .60, .65, .10), (1.72, .46, .70, .18)]
    for y, half, top, keel in stations:
        def ring(inset):
            out = []
            for k in range(9):
                a = math.pi * k / 8
                x, dip = -math.cos(a), math.sin(a) ** .6
                out.append((x * max(half - inset, .01), y, top - (top - keel - inset) * dip))
            return out
        outer.append(ring(0))
        inner.append(ring(.045))
    b.grid("wood_dark", outer, flip=False)
    b.grid("wood", inner, flip=True)
    for i in range(len(stations) - 1):    # the edge on top
        for k in (0, 8):
            q = [outer[i][k], outer[i + 1][k], inner[i + 1][k], inner[i][k]]
            n = (V(q[1]) - V(q[0])).cross(V(q[-1]) - V(q[0]))
            b.poly(q if n.z > 0 else q[::-1], "wood")
    b.poly(outer[-1], "wood_dark")
    b.poly(inner[-1][::-1], "wood")
    for y, w in ((-.85, 1.1), (.1, 1.42), (1.15, 1.12)):
        b.box("wood", (0, y, .47), (w, .26, .035), grain=0)
    for s in (-1, 1):
        b.tube("wood", [(s * .30, -1.0, .56), (s * .42, 1.5, .60)], .022, 7)
        b.box("wood", (s * .28, -1.2, .555), (.13, .5, .02), turn(-s * 3), grain=1)
        b.box("iron", (s * .72, -.1, .66), (.03, .10, .08))
    b.tube("rope", [(0, -1.75, .80), (.05, -1.95, .45), (.25, -2.15, .03), (.5, -2.2, .02), (.45, -2.5, .02)], .014, 6)
    return b


def table(b, w, d, h):
    b.box("wood", (0, 0, h - .02), (w, d, .04), grain=0)
    for x in (-1, 1):
        for y in (-1, 1):
            b.box("wood", (x * (w / 2 - .05), y * (d / 2 - .05), h / 2 - .02), (.06, .06, h - .04), grain=2)


def radio():
    """A field transmitter on a table."""
    b = Prop(12)
    table(b, .95, .6, .72)
    b.box("metal_green", (-.12, .06, .93), (.58, .32, .42))
    b.box("black", (-.12, -.108, .93), (.53, .012, .37))
    for x, z, r in ((-.29, 1.03, .055), (-.12, 1.03, .055)):
        b.tube("cream", [(x, -.112, z), (x, -.122, z)], r, 16)
        b.box("red", (x + .01, -.126, z + .01), (.004, .003, .07), turn(35, "Y"))
    for x, z, r in ((.07, 1.03, .042), (-.30, .87, .03), (-.18, .87, .03), (-.06, .87, .03), (.08, .87, .045)):
        b.tube("iron", [(x, -.112, z), (x, -.145, z)], [r, r * .85], 12)
    b.box("metal_green", (.33, .08, .84), (.24, .28, .24))
    b.box("brass", (.30, -.16, .735), (.09, .14, .02))           # morse key
    b.tube("black", [(.30, -.23, .77), (.30, -.23, .755)], .022, 10)
    b.box("paper", (-.28, -.21, .724), (.20, .14, .004), turn(12))
    b.tube("black", [(.42, -.12, .73), (.44, -.05, .74), (.40, 0, .74), (.33, -.06, .75)], .006, 5)
    for x in (-.33, .09):
        b.tube("iron", [(x, .06, 1.14), (x, .06, 1.20)], .012, 6)
    b.tube("iron", [(-.33, .06, 1.20), (.09, .06, 1.20)], .012, 6)
    return b


def generator():
    """An engine and a dynamo on a sledge."""
    b = Prop(13)
    for y in (-.22, .22):
        b.box("iron", (0, y, .06), (1.05, .07, .12))
    b.box("metal_green", (-.24, 0, .36), (.40, .40, .46))
    for i in range(6):
        b.box("iron", (-.24, 0, .62 + i * .032), (.36, .34, .012))
    b.tube("metal_green", [(-.02, 0, .40), (.44, 0, .40)], .21, 20)
    b.tube("iron", [(.44, 0, .40), (.49, 0, .40)], [.17, .13], 20)
    b.tube("iron", [(-.50, 0, .38), (-.46, 0, .38)], .20, 20)
    b.tube("metal_green", [(-.16, .04, .95), (.36, .04, .95)], .125, 16)
    for x in (-.05, .26):
        b.box("iron", (x, .04, .73), (.03, .22, .24))
    b.box("black", (.22, -.20, .66), (.28, .08, .20))
    for x in (.14, .30):
        b.tube("cream", [(x, -.24, .69), (x, -.25, .69)], .045, 14)
    b.tube("iron", [(-.36, .14, .74), (-.38, .20, .98), (-.52, .22, 1.06)], .032, 8)
    b.tube("black", [(.46, -.15, .55), (.60, -.22, .20), (.75, -.30, .02), (1.1, -.35, .02)], .016, 6)
    return b


def antenna():
    """A mast with guy ropes, and a junction box to cut."""
    b = Prop(14)
    b.box("metal_green", (0, -.05, .55), (.40, .24, .55))
    b.box("black", (0, -.175, .60), (.30, .012, .34))
    b.box("wood_dark", (0, .02, .06), (.9, .55, .12), grain=0)
    b.box("wood", (0, .10, .45), (.10, .08, .85), grain=2)
    high = 5.2
    for a in range(3):
        t = math.tau * a / 3 + .5
        b.tube("iron", [(math.cos(t) * .11, .14 + math.sin(t) * .11, 0), (math.cos(t) * .02, .14 + math.sin(t) * .02, high)], .012, 5)
        b.tube("rope", [(math.cos(t) * 1.3, .14 + math.sin(t) * 1.3, 0), (0, .14, 3.6)], .006, 4)
    for i in range(17):
        z = .3 + i * .28
        r = .11 - .09 * z / high
        for a in range(3):
            t, u = math.tau * a / 3 + .5, math.tau * ((a + 1) % 3) / 3 + .5
            b.tube("iron", [(math.cos(t) * r, .14 + math.sin(t) * r, z), (math.cos(u) * r, .14 + math.sin(u) * r, z + .24)], .006, 4, False)
    b.tube("iron", [(-.9, .14, 4.5), (.9, .14, 4.5)], .010, 6)
    b.tube("iron", [(-.65, .14, 4.9), (.65, .14, 4.9)], .010, 6)
    b.tube("black", [(.12, -.05, .80), (.25, .05, 1.3), (.06, .12, 2.0), (.03, .13, 4.4)], .012, 6)
    return b


def door():
    """Hinge at the origin, leaf towards +X."""
    b = Prop(15)
    n = 7
    for i in range(n):
        b.box("wood_dark", (1.3 * (i + .5) / n, 0, 1.1), (1.3 / n - .008, .044, 2.19), jitter=.002, grain=2)
    for y in (-.030, .030):
        for z in (.30, 1.90):
            b.box("wood_dark", (.65, y, z), (1.22, .022, .15), grain=0)
        b.box("wood_dark", (.65, y, 1.1), (1.80, .020, .12), turn(-54 if y < 0 else 54, "Y"), grain=0)
        s = 1 if y > 0 else -1
        for z in (.30, 1.90):
            b.box("iron", (.26, y + s * .014, z), (.50, .008, .045))
        b.box("iron", (1.18, y + s * .012, 1.05), (.06, .010, .22))
        b.tube("iron", [(1.18, y + s * .010, 1.08), (1.18, y + s * .06, 1.08), (1.07, y + s * .06, 1.08)], .011, 7)
    return b


def window_frame(b, w=1.2, h=1.0, z=1.5, depth=.34):
    for s in (-1, 1):
        b.box("white_paint", (s * (w / 2 - .02), 0, z), (.07, depth, h))
    b.box("white_paint", (0, 0, z + h / 2), (w + .12, depth, .08))
    b.box("white_paint", (0, -.03, z - h / 2), (w + .24, depth + .12, .08))


def shutters(b, w=1.2, h=1.0, z=1.5):
    for s in (-1, 1):
        c = s * (w / 2 + .33)
        for x in (-1, 1):
            b.box("shutter", (c + x * .25, -.185, z), (.07, .035, h + .06))
        for y in (-1, 0, 1):
            b.box("shutter", (c, -.185, z + y * h * .47), (.45, .034, .08))
        for i in range(12):
            b.box("shutter", (c, -.182, z + h * ((i + .5) / 12 - .5) * .92), (.44, .012, .065), turn(28, "X"))


def window():
    """Open, to climb through. The outside is at the front."""
    b = Prop(16)
    window_frame(b)
    shutters(b)
    return b


def window_closed():
    """Light behind glass. Centred on the opening, so it can be placed inside a wall."""
    b = Prop(17)
    window_frame(b, z=0)
    shutters(b, z=0)
    b.box("lit_glass", (0, .02, 0), (1.1, .012, .94))
    for x, y in ((0, .05), (0, -.01)):
        b.box("white_paint", (x, y, 0), (.06, .02, .94))
        for z in (-.16, .16):
            b.box("white_paint", (0, y, z), (1.1, .018, .03))
    return b


def lamp():
    """Hangs from the ceiling; the origin is the bulb."""
    b = Prop(18)
    b.tube("black", [(0, 0, .10), (0, 0, .40)], .008, 5)
    rows = [[(math.cos(t) * r, math.sin(t) * r, z) for t in [math.tau * k / 18 for k in range(19)]] for r, z in ((.21, .02), (.15, .08), (.04, .12))]
    b.grid("iron", rows, closed=True)
    b.grid("cream", rows, closed=True, flip=True)
    b.tube("lit_glass", [(0, 0, -.02), (0, 0, .02), (0, 0, .07)], [.015, .04, .02], 10)
    return b


def wall_lamp():
    """Fixed to the outside of a wall at the origin, sticking out to the front."""
    b = Prop(19)
    b.box("iron", (0, -.01, 0), (.10, .02, .16))
    b.tube("iron", [(0, -.02, 0), (0, -.18, .10), (0, -.32, .08)], .012, 6)
    rows = [[(math.cos(t) * r, -.32 + math.sin(t) * r, z) for t in [math.tau * k / 16 for k in range(17)]] for r, z in ((.15, -.02), (.10, .04), (.02, .08))]
    b.grid("iron", rows, closed=True)
    b.grid("cream", rows, closed=True, flip=True)
    b.tube("lit_glass", [(0, -.32, -.05), (0, -.32, -.01), (0, -.32, .04)], [.015, .04, .02], 10)
    return b


def documents():
    b = Prop(20)
    b.box("canvas", (0, 0, .012), (.34, .25, .016), turn(8))
    b.box("paper", (.01, -.01, .024), (.29, .21, .010), turn(3))
    b.box("paper", (-.02, .01, .032), (.29, .21, .006), turn(-9))
    b.box("red", (.09, -.05, .037), (.05, .05, .003), turn(-9))
    return b


def stairs():
    """Covers a ramp 4.5 m long and 3 m high, climbing towards +X, on the side where y is positive."""
    b = Prop(21)
    n, w = 16, 1.4
    for i in range(n):
        x, z = 4.5 * i / n, 3.0 * (i + .75) / n
        b.box("wood", (x + 2.25 / n, w / 2, z - .02), (4.5 / n + .04, w + .02, .045), grain=1)
        b.box("wood_dark", (x + .012, w / 2, z - .11), (.024, w, .19), grain=1)
    for y in (-.005, w + .005):
        b.poly([(0, y, 0), (4.5, y, 0), (4.5, y, 2.96), (0, y, .06)] if y < 0 else [(0, y, .06), (4.5, y, 2.96), (4.5, y, 0), (0, y, 0)], "wood_dark")
    return b


def tiled_slope(b, name, a, c, d, e):
    """A roof surface from eave a-c to ridge e-d; the texture runs down the slope."""
    a, c, d, e = V(a), V(c), V(d), V(e)
    along, up = (c - a).normalized(), None
    n = (c - a).cross(e - a).normalized()
    up = n.cross(along)
    b.poly([a, c, d, e], name, [((p - a).dot(along), (p - a).dot(up)) for p in (a, c, d, e)])


def eaves():
    """Tiles sloping outwards around a flat roof terrace of 10.6 x 8.6 m, with a gap for the ladder."""
    b = Prop(22)
    x, y, out, low, high = 5.3, 4.3, .62, -.32, .16
    gap = (1.55, 2.45)      # on the west side
    # Corners of each stretch along the terrace, and how far its ends reach outwards along it.
    stretches = [((-x, -y), (x, -y), out, out), ((x, -y), (x, y), out, out), ((x, y), (-x, y), out, out),
                 ((-x, y), (-x, gap[1]), out, 0), ((-x, gap[0]), (-x, -y), 0, out)]
    for p, q, before, after in stretches:
        p, q = V((*p, 0)), V((*q, 0))
        along = (q - p).normalized()
        n = V((along.y, -along.x, 0))
        a, c = p + n * out - along * before + Z * low, q + n * out + along * after + Z * low
        tiled_slope(b, "roof_tiles", a, c, q + Z * high, p + Z * high)
        b.poly([p + Z * (low + .04), q + Z * (low + .04), c, a], "wood_dark")
        for end, tip in ((p, a), (q, c)):
            b.poly([end + Z * low, tip, end + Z * high], "wood_dark")
            b.poly([end + Z * high, tip, end + Z * low], "wood_dark")
        size = V([abs(k) for k in q - p]) + V([.14 if abs(k) < .5 else 0 for k in along])
        b.box("stone", (p + q) / 2 - n * .06 + Z * .09, (size.x, size.y, .18))
    return b


def barn_roof():
    """A gabled roof over 8.6 x 6.6 m, with the ridge along X."""
    b = Prop(23)
    x, y, high = 4.45, 3.5, 2.2
    eave = -.08
    for s in (-1, 1):
        a, c, d, e = (-x * s * -1, s * y, eave), (x * s * -1, s * y, eave), (x * s * -1, 0, high), (-x * s * -1, 0, high)
        tiled_slope(b, "slates", a, c, d, e)
        low = V((0, 0, -.07))
        b.poly([V(e) + low, V(d) + low, V(c) + low, V(a) + low], "wood_dark")
        edge = [V(a), V(a) + low, V(c) + low, V(c)]
        b.poly(edge, "wood_dark")
        slope = math.degrees(math.atan2(high - eave, y))
        for side in (-1, 1):
            length = math.hypot(y, high - eave)
            b.box("wood", (side * (x + .01), s * y / 2, (high + eave) / 2 - .02), (.04, length + .02, .20), turn(-s * slope, "X"), grain=1)
        # Gable walls.
        gx, gy, gz = 4.0 * s, 3.0, high - .06 - (high - eave) * 0
        b.poly([(gx, -gy * s, 0), (gx, gy * s, 0), (gx, 0, high - .22)], "wood_dark", [(-gy, 0), (gy, 0), (0, high)])
        b.box("lit_glass", (gx + s * .005, 0, .85), (.02, .55, .55))
        for o, size in (((0, 0), (.05, .05, .6)), ((0, .29), (.05, .06, .66)), ((0, -.29), (.05, .06, .66))):
            b.box("white_paint", (gx + s * .012, o[1], .85), size)
        for z in (-.29, 0, .29):
            b.box("white_paint", (gx + s * .012, 0, .85 + z), (.05, .6, .05))
    b.tube("slates", [(-x, 0, high + .01), (x, 0, high + .01)], .09, 8)
    return b


def chimney():
    b = Prop(24)
    b.box("stone", (0, 0, .75), (.86, .86, 1.5))
    b.box("stone", (0, 0, 1.52), (1.0, 1.0, .12), jitter=.01)
    for x in (-.2, .2):
        b.tube("roof_tiles", [(x, 0, 1.55), (x, 0, 1.95)], [.13, .11], 12)
    return b


def tree(seed, high, spread, lean=0.0):
    """A broad-leaved tree: a trunk, a few branches, and clouds of leaf cards around their tips."""
    b = Prop(seed)
    r = b.rng
    fork = high * .36
    trunk = [V((0, 0, -.2)), V((lean * .2, 0, fork * .5)), V((lean * .5, .05, fork)), V((lean, 0, high * .7))]
    b.tube("bark", trunk, [high * .040, high * .030, high * .025, high * .008], 9, False)
    clouds = [(trunk[-1] + Z * high * .12, spread * .62)]
    for i in range(6):
        t = math.tau * i / 6 + r.uniform(-.3, .3)
        tip = V((math.cos(t) * spread * .62 + lean, math.sin(t) * spread * .62, high * r.uniform(.50, .72)))
        start = trunk[2].lerp(trunk[3], r.uniform(0, .4))
        b.tube("bark", [start, start.lerp(tip, .5) + Z * .15, tip], [high * .013, high * .009, high * .003], 6, False)
        clouds.append((tip, spread * r.uniform(.42, .55)))
    middle = V((lean, 0, high * .55))
    for c, radius in clouds:
        for i in range(34):
            d = V([r.gauss(0, 1) for _ in range(3)]).normalized()
            d.z = d.z * .75 + .1
            p = c + d * radius * r.uniform(.72, 1.0)
            foliage(b, [(p, (p - middle).normalized() * .7 + d * .5)], high * .16)
    return b


def bush():
    b = Prop(31)
    points = []
    for _ in range(90):
        d = V([b.rng.gauss(0, 1) for _ in range(3)]).normalized()
        d.z = abs(d.z)
        points.append((V((d.x * .8, d.y * .7, .1 + d.z * .75)) * b.rng.uniform(.7, 1), d))
    foliage(b, points, .5)
    return b


def blades(b, count, spread, high):
    """Single blades of grass that bend outwards, so they also look right from above."""
    for _ in range(count):
        t = b.rng.uniform(0, math.tau)
        out = V((math.cos(t), math.sin(t), 0))
        root = out * spread * b.rng.random()
        h = high * b.rng.uniform(.6, 1.1)
        side = V((-out.y, out.x, 0)) * (.010 + h * .012)
        middle, tip = root + out * h * .18 + Z * h * .6, root + out * h * b.rng.uniform(.4, .8) + Z * h
        for q in ([root - side, root + side, middle + side * .7, middle - side * .7], [middle - side * .7, middle + side * .7, tip]):
            b.poly(q, "grass", None, [Z] * len(q), True)
            b.poly(q[::-1], "grass", None, [Z] * len(q), True)


def grass_tuft():
    b = Prop(32)
    blades(b, 9, .16, .20)
    return b


def reeds():
    b = Prop(33)
    blades(b, 34, .35, 1.1)
    return b


PROPS = {"crate_single": crate_single, "crate_stack": crate_stack, "crate_row": crate_row, "chest": chest, "stone_wall_5m": lambda: stone_wall(5.0), "stone_wall_6m": lambda: stone_wall(6.0),
         "hedge_10m": hedge, "ivy": ivy, "ladder": ladder, "haystack": haystack, "boat": boat, "radio": radio, "generator": generator, "antenna": antenna, "door": door,
         "window": window, "window_closed": window_closed, "lamp": lamp, "wall_lamp": wall_lamp, "documents": documents, "stairs": stairs, "farmhouse_eaves": eaves, "barn_roof": barn_roof, "chimney": chimney,
         "tree_01": lambda: tree(41, 7.5, 2.9, .3), "tree_02": lambda: tree(42, 6.0, 2.4, -.4), "bush": bush, "grass_tuft": grass_tuft, "reeds": reeds}


# Solid props: width, depth and height of the box that blocks walking and sight.
SOLID = {"crate_single": (1.4, 1.4, 1.2), "crate_stack": (2, 2, 2), "crate_row": (3, 1.5, 2), "stone_wall_5m": (5, .4, 1.2), "stone_wall_6m": (6, .4, 1.2),
         "hedge_10m": (10, .8, 2), "boat": (1.6, 3.6, .8), "chimney": (.9, .9, 1.5)}


# --- Leaves ---

def stamp(image, x, y, length, width, angle, colour):
    """Draws one leaf, over what is there already."""
    size = image.shape[0]
    reach = int(length) + 2
    x0, x1, y0, y1 = max(int(x) - reach, 0), min(int(x) + reach, size), max(int(y) - reach, 0), min(int(y) + reach, size)
    if x0 >= x1 or y0 >= y1:
        return
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = ((gx - x) * math.cos(angle) + (gy - y) * math.sin(angle)) / length
    v = (-(gx - x) * math.sin(angle) + (gy - y) * math.cos(angle)) / width
    shape = np.clip(1 - np.abs(2 * u - 1) ** 2.2, 0, 1) ** .8 * (u > 0) * (u < 1)
    inside = np.abs(v) < shape
    shade = .80 + .25 * v + .15 * u
    shade = np.where(np.abs(v) < .08, shade * 1.35, shade)
    part = image[y0:y1, x0:x1]
    for c in range(3):
        part[..., c] = np.where(inside, np.clip(colour[c] * shade, 0, 1), part[..., c])
    part[..., 3] = np.where(inside, 1.0, part[..., 3])


def save(image, name):
    size = image.shape[0]
    solid = image[..., 3] > 0
    image[~solid, :3] = image[solid, :3].mean(axis=0)     # no dark edges when the picture is scaled down
    picture = bpy.data.images.new(name, size, size, alpha=True)
    picture.pixels.foreach_set(image.astype(np.float32).ravel())
    picture.filepath_raw = os.path.join(TEXTURES, name + ".png")
    picture.file_format = "PNG"
    picture.save()


def leaf_texture():
    rng = random.Random(5)
    size = 512
    leaves = np.zeros((size, size, 4), np.float32)
    for i in range(170):
        k = i / 170
        r, t = size * .40 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        x, y = size / 2 + r * math.cos(t), size / 2 + r * math.sin(t)
        g = .55 + .45 * k + rng.uniform(-.1, .1)
        stamp(leaves, x, y, rng.uniform(46, 74), rng.uniform(13, 20), t + rng.uniform(-1.1, 1.1), (.34 * g + rng.uniform(0, .06), .47 * g, .17 * g))
    save(leaves, "leaves")


def preview(objects, path):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type, shading.show_cavity, shading.show_shadows = "STUDIO", "MATERIAL", True, True
    shading.show_specular_highlight = False
    shading.background_type, shading.background_color = "VIEWPORT", (.55, .57, .6)
    scene.view_settings.view_transform = "Standard"
    columns = 7
    for i, o in enumerate(objects):
        s = 1.7 / max(max(o.dimensions), .1)
        c = sum((V(p) for p in o.bound_box), V()) / 8
        o.scale = (s, s, s)
        o.rotation_euler.z = math.radians(-35)
        o.location = V((i % columns * 2.1, 0, -(i // columns) * 2.1)) - o.rotation_euler.to_matrix() @ (c * s)
    rows = (len(objects) + columns - 1) // columns
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    camera.data.type, camera.data.ortho_scale = "ORTHO", columns * 2.1
    camera.rotation_euler = (math.radians(62), 0, 0)
    camera.location = V(((columns - 1) * 1.05, 0, -(rows - 1) * 1.05)) + camera.rotation_euler.to_matrix() @ V((0, 0, 40))
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 1700, int(1700 * rows / columns)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TEXTURES, exist_ok=True)
    leaf_texture()
    objects = []
    for name, make in PROPS.items():
        o = make().finish(name)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        if name in SOLID:
            w, d, h = SOLID[name]
            block = Prop()
            block.box("black", (0, 0, h / 2), (w, d, h))
            block = block.finish(name + "-convcolonly")
            block.select_set(True)
            block.hide_render = True
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), use_selection=True, export_format="GLB", export_yup=True, export_tangents=False)
        objects.append(o)
        print("built", name, len(o.data.polygons), "faces")
    if arguments:
        preview(objects, os.path.join(arguments[0], "props.png"))


main()
