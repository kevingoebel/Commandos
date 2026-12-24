"""Shared by the scripts that build props: polygons with materials and UVs in metres."""
import math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models", "props")
TEXTURES = os.path.join(ROOT, "assets", "textures")
# Materials without a file in assets/materials/ keep these colours.
COLOURS = {"iron": (.09, .09, .10), "brass": (.55, .40, .16), "black": (.03, .03, .03), "paper": (.82, .77, .62), "canvas_light": (.42, .40, .28),
           "cream": (.75, .70, .55), "white_paint": (.72, .72, .68), "shutter": (.16, .27, .24), "red": (.45, .08, .05), "rope": (.17, .14, .09),
           "rubber": (.035, .035, .037), "dark": (.012, .013, .014), "wire": (.10, .09, .08), "dark_glass": (.03, .045, .05), "steel_bare": (.30, .31, .32), "chalk": (.55, .54, .50)}
# Sharp outer edges of these are bevelled, at most this wide in metres. The bevel has no alpha in its
# vertex colour, which weathered.gdshader shows as wear.
EDGED = {"iron": .012, "black": .010, "brass": .010, "steel_bare": .014, "metal_green": .014, "paint_olive": .018, "paint_grey": .020, "camo_paint": .018, "steel_paint": .014,
         "white_paint": .012, "rust": .012, "concrete": .035}
# The grain of these runs along U, so round and curved pieces need their UVs the other way round.
GRAINED = ("wood", "wood_dark", "planks_grey", "planks_old", "hull_blue")


class Prop:
    """Collects polygons with a material and UVs in metres."""

    def __init__(self, seed=1):
        self.verts, self.faces, self.uvs, self.mats, self.normals, self.names = [], [], [], [], [], []
        self.smooth = []
        # Multiplies the colour of what is added next. Materials in Godot have to use vertex colours.
        self.tint, self.colours = (1.0, 1.0, 1.0), []
        self.rng = random.Random(seed)
        # Makes bevels wider, for the pressed steel of vehicles.
        self.round = 1.0
        # Pieces that are repeated along X meet here, on both sides, so there are no bevels.
        self.joint = None

    def poly(self, points, material, uvs=None, normals=None, smooth=False, colours=None):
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
        self.colours.append(colours or [self.tint] * len(points))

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
        # Ribs and rims need the slope of the surface in their normals. Gentle tapers look smoother without.
        ribbed = any(abs(r1 - r0) > .35 * (q - p).length for p, q, r0, r1 in zip(points, points[1:], radii, radii[1:]))
        way = (points[-1] - points[0]).normalized() if (points[-1] - points[0]).length > 1e-4 else None
        for i, p in enumerate(points):
            d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            if ribbed and way and (d.dot(way) < 0 or d.length < .5):
                d = way if d.length < .5 else -d        # an outline that turns back, such as the inside of a rim
            way = d
            side = d.orthogonal().normalized() if side is None else (side - d * side.dot(d)).normalized()
            up = d.cross(side)
            if i:
                along += (p - points[i - 1]).length
            rings.append([(p + (side * math.cos(t) + up * math.sin(t)) * radii[i], side * math.cos(t) + up * math.sin(t), (t / math.tau * max(radii) * 6.28, along))
                          for t in [math.tau * k / sides for k in range(sides + 1)]])
        for r0, r1, p, q, wide0, wide1 in zip(rings, rings[1:], points, points[1:], radii, radii[1:]):
            a = r0[0][1].cross(r0[sides // 4][1]).normalized()
            out, back = ((q - p).dot(a), a * (wide0 - wide1)) if ribbed else (1, V())
            for k in range(sides):
                q = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
                self.poly([x[0] for x in q], material, [x[2][::-1] if material in GRAINED else x[2] for x in q], [(x[1] * out + back).normalized() for x in q], True)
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
                self.poly([rows[a][b] for a, b in q], material, [(v[a][b], u[a][b]) if material in GRAINED else (u[a][b], v[a][b]) for a, b in q], [normal(a, b) for a, b in q], True)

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

    def bevel(self):
        """Replaces the sharp edges of flat faces by narrow slopes, see EDGED."""
        flat_ones = [i for i in range(len(self.faces)) if not self.smooth[i] and self.names[self.mats[i]] in EDGED]
        # Faces that share corners are one piece. A sheet with two sides has no edges to bevel.
        key = lambda v: (self.mats[i], *(round(c, 4) for c in self.verts[v]))
        owner, corners, sheets = {}, {}, set()
        def root(k):
            while owner[k] != k:
                owner[k] = owner[owner[k]]
                k = owner[k]
            return k
        for i in flat_ones:
            corners[i] = [key(v) for v in self.faces[i]]
            for k in corners[i]:
                owner.setdefault(k, k)
                owner[root(k)] = root(corners[i][0])
        pieces, seen = {}, set()
        for i in flat_ones:
            start = root(corners[i][0])
            pieces.setdefault(start, []).append(i)
            outline = frozenset(corners[i])
            if outline in seen or len(outline) != len(corners[i]):
                sheets.add(start)
            seen.add(outline)
        gone = set()
        for start, piece in pieces.items():
            points = [self.verts[v] for i in piece for v in self.faces[i]]
            thin = min(max(p[a] for p in points) - min(p[a] for p in points) for a in range(3))
            shortest = min((self.verts[f[k]] - self.verts[f[k - 1]]).length for f in (self.faces[i] for i in piece) for k in range(len(f)))
            width = min(EDGED[self.names[self.mats[piece[0]]]] * self.round, shortest * .3)
            if start in sheets or thin < .03 or width < .003:
                continue
            bm = bmesh.new()
            uv, tint = bm.loops.layers.uv.new(), bm.loops.layers.float_color.new("tint")
            points = {}
            for i in piece:
                for v, k in zip(self.faces[i], corners[i]):
                    if k not in points:
                        points[k] = bm.verts.new(self.verts[v])
                face = bm.faces.new([points[k] for k in corners[i]])
                for loop, at, colour in zip(face.loops, self.uvs[i], self.colours[i]):
                    loop[uv].uv, loop[tint] = at, (*colour, 1.0)[:4]
            bm.normal_update()
            sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > math.radians(28)
                     and not (self.joint and all(abs(abs(v.co.x) - self.joint) < .01 for v in e.verts))]
            new = set(bmesh.ops.bevel(bm, geom=sharp, offset=width, offset_type="OFFSET", segments=2 if width > .025 else 1, profile=.5, affect="EDGES", clamp_overlap=True, loop_slide=True)["faces"])
            bm.normal_update()
            material = self.names[self.mats[piece[0]]]
            for face in bm.faces:
                normals = []
                for v in face.verts:
                    whole = [f.normal for f in v.link_faces if f not in new] if face in new else []
                    normals.append(sum(whole, V()).normalized() if whole and sum(whole, V()).length > 1e-6 else (v.normal if face in new else face.normal).copy())
                self.poly([v.co.copy() for v in face.verts], material, [tuple(l[uv].uv) for l in face.loops], normals, False,
                          [(*l[tint][:3], 0.0 if face in new else 1.0) for l in face.loops])
            bm.free()
            gone.update(piece)
        if not gone:
            return
        for name in ("faces", "uvs", "mats", "normals", "smooth", "colours"):
            setattr(self, name, [x for i, x in enumerate(getattr(self, name)) if i not in gone])
        # Corners of the replaced faces.
        used = sorted({v for f in self.faces for v in f})
        place = {v: i for i, v in enumerate(used)}
        self.verts, self.faces = [self.verts[v] for v in used], [tuple(place[v] for v in f) for f in self.faces]

    def finish(self, name):
        self.bevel()
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for n in self.names:
            mesh.materials.append(material(n))
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", [c for f in self.uvs for uv in f for c in uv])
        if any(c != (1.0, 1.0, 1.0) for f in self.colours for c in f):
            layer = mesh.color_attributes.new("Colour", "FLOAT_COLOR", "CORNER")
            layer.data.foreach_set("color", [v for f in self.colours for c in f for v in (*c, 1.0)[:4]])
        mesh.update()
        mesh.normals_split_custom_set([tuple(n) for f in self.normals for n in f])
        o = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(o)
        return o


def face_uv(points):
    """Metres along the bottom and up the slope of a flat face, whichever way it leans."""
    n = (points[1] - points[0]).cross(points[-1] - points[0]).normalized()
    along = Z.cross(n).normalized() if abs(n.z) < .95 else V((1, 0, 0))
    up = n.cross(along)
    return [(p.dot(along), p.dot(up)) for p in points]


def flat(b, material, points, both=False):
    points = [V(p) for p in points]
    uvs = face_uv(points)
    b.poly(points, material, uvs)
    if both:
        b.poly(points[::-1], material, uvs[::-1])


def rect(w, d, z, x=0.0, y=0.0, cut=0.0):
    """The corners of a rectangle at height z, counterclockwise from above, with its corners cut off."""
    a, c = w / 2, d / 2
    points = [(-a + cut, -c), (a - cut, -c), (a, -c + cut), (a, c - cut), (a - cut, c), (-a + cut, c), (-a, c - cut), (-a, -c + cut)] if cut else [(-a, -c), (a, -c), (a, c), (-a, c)]
    return [(x + p, y + q, z) for p, q in points]


def shell(b, material, rows, centre, under="dark", thick=.02):
    """A curved sheet with two sides, through rows of points that bulge away from a centre."""
    rows = [[V(p) for p in r] for r in rows]
    i, k, c = len(rows) // 2, len(rows[0]) // 2, V(centre)
    n = (rows[i][k] - rows[i][k - 1]).cross(rows[i][k] - rows[i - 1][k])
    flip = n.dot(rows[i][k] - c) < 0
    b.grid(material, rows, flip=flip)
    b.grid(under, [[p + (c - p).normalized() * thick for p in r] for r in rows], flip=not flip)


def solid(b, material, *rings, top=True, bottom=False, top_material=None):
    """Flat sides between outlines of equally many points, lowest first."""
    for low, high in zip(rings, rings[1:]):
        for i in range(len(low)):
            j = (i + 1) % len(low)
            flat(b, material, [low[i], low[j], high[j], high[i]])
    if top:
        flat(b, top_material or material, rings[-1])
    if bottom:
        flat(b, material, rings[0][::-1])


def wall(b, material, length, high, thick, openings=(), low=0.0, inside=None):
    """An upright wall along X with its outside at the front. Openings are (x0, x1, z0, z1)."""
    cuts = sorted({-length / 2, length / 2, *[x for o in openings for x in o[:2]]})
    y = thick / 2
    columns = []               # the heights between which each stretch is solid
    for a, c in zip(cuts, cuts[1:]):
        z, parts = low, []
        for z0, z1 in sorted((o[2], o[3]) for o in openings if o[0] < c - 1e-6 and o[1] > a + 1e-6) + [(high, high)]:
            if z0 > z + 1e-6:
                parts.append((z, z0))
            z = max(z, z1)
        columns.append(parts)
    def bare(part, beside):    # what of a side does not touch the next stretch
        left = [part]
        for p, q in beside:
            left = [s for z, z0 in left for s in ((z, min(z0, p)), (max(z, q), z0)) if s[1] > s[0] + 1e-6]
        return left
    for i, (a, c) in enumerate(zip(cuts, cuts[1:])):
        for z, z0 in columns[i]:
            flat(b, material, [(a, -y, z), (c, -y, z), (c, -y, z0), (a, -y, z0)])
            flat(b, inside or material, [(c, y, z), (a, y, z), (a, y, z0), (c, y, z0)])
            for p, q in bare((z, z0), columns[i + 1] if i + 1 < len(columns) else ()):
                flat(b, material, [(c, -y, p), (c, y, p), (c, y, q), (c, -y, q)])
            for p, q in bare((z, z0), columns[i - 1] if i else ()):
                flat(b, material, [(a, y, p), (a, -y, p), (a, -y, q), (a, y, q)])
            flat(b, material, [(a, -y, z0), (c, -y, z0), (c, y, z0), (a, y, z0)])
            flat(b, material, [(a, y, z), (c, y, z), (c, -y, z), (a, -y, z)])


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
          "leaves": (.17, .28, .10), "grass": (.25, .35, .12), "roof_tiles": (.42, .18, .10), "slates": (.35, .33, .30), "lit_glass": (1, .75, .35), "plaster": (.6, .58, .52),
          "concrete": (.50, .48, .43), "concrete_floor": (.42, .41, .38), "brick": (.42, .20, .14), "corrugated": (.38, .33, .30), "planks_grey": (.36, .31, .26), "sandbag": (.55, .47, .33),
          "canvas_olive": (.36, .35, .24), "camo_net": (.34, .34, .20), "paint_olive": (.27, .29, .20), "paint_grey": (.42, .45, .47), "deck": (.40, .35, .29), "rust": (.35, .17, .09), "spruce": (.12, .20, .12), "whitewash": (.6, .58, .52)}
Z = V((0, 0, 1))
turn = lambda degrees, axis="Z": Matrix.Rotation(math.radians(degrees), 3, axis)


# --- Pictures ---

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
