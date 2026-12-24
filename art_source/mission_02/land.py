"""Makes the ground of mission 2: the land as a model, and the picture that says what covers it.
Run from the project folder:

    blender -b --factory-startup -P art_source/mission_02/land.py

Everything here uses Godot's axes: X is east, Z is south. The channels of the picture are
explained in assets/materials/ground.gdshader."""
import math, os
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SIZE, METRES, CENTRE = 2048, 100.0, (-12.0, -4.0)
rng = np.random.default_rng(12)

# --- Land ---

# The coast from north to south, with the sea in the east. The submarine pen brings its own floor.
NORTH = [(-6, -80), (3, -66), (8, -58), (13, -51), (16, -45.4)]
SOUTH = [(17.2, 22.4), (15.4, 24.3), (13.4, 26.0), (11.6, 27.0), (10, 28)]
FAR_SOUTH = [(10, 37), (12.2, 39), (11, 44), (13, 52), (10, 62), (13, 80)]
QUAY = [(18, -30.6), (18, 21)]
PEN = [(4.6, -45.4), (4.6, -30.6)]
# A beach where a swimmer can enter the water: a slope and a level strip just above the sea.
SLOPE, BEACH_END, BEACH_HEIGHT = (4.0, 10.0), 14.5, -1.5


def outline(west, north, south):
    """The level part of the land."""
    clip = lambda points: [(x, min(max(z, north), south)) for x, z in points if north - 12 < z < south + 12]
    return clip(NORTH) + PEN + QUAY + clip(SOUTH) + [(SLOPE[0], 28), (SLOPE[0], 37)] + clip(FAR_SOUTH) + [(west, south), (west, north)]


def to_blender(x, y, z):
    return (x, -z, y)


def add(name, quads):
    mesh = bpy.data.meshes.new(name)
    vertices, faces = [], []
    for points in quads:
        p = [V(to_blender(*q)) for q in points]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        if n.z < 0:
            p.reverse()
        faces.append(range(len(vertices), len(vertices) + len(p)))
        vertices += p
    mesh.from_pydata(vertices, [], faces)
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    return o


def flat(points):
    ring = [V((x, z, 0)) for x, z in points]
    return [[(points[i][0], 0.0, points[i][1]) for i in t] for t in tessellate_polygon([ring])]


def beach():
    a, b = SLOPE
    return [[(a, 0, 28), (b, BEACH_HEIGHT, 28), (b, BEACH_HEIGHT, 37), (a, 0, 37)], [(b, BEACH_HEIGHT, 28), (BEACH_END, BEACH_HEIGHT, 28), (BEACH_END, BEACH_HEIGHT, 37), (b, BEACH_HEIGHT, 37)]]


def smooth(a, b, v):
    t = min(max((v - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def shore(xs, zs, line, with_beach):
    """The visible ground along the sea. Its edge wanders, and it falls below the waves. People
    walk on the plain shapes above, so it never lies lower than those."""
    line = sorted(line, key=lambda p: p[1])
    rough = lambda x, z: math.sin(x * 2.1 + z * .9) * .5 + math.sin(z * 2.7 - x * 1.3 + 1) * .35 + math.sin(z * 5.9 + x * 4.1) * .15
    def height(x, z):
        edge = np.interp(z, [p[1] for p in line], [p[0] for p in line]) + (.7 + .7 * rough(0, z * .62)) * smooth(21, 23, abs(z - 0) if z > 0 else 23)
        out = x - edge
        h = 0 if out < 0 else -(1.55 * smooth(0, 1.5, out) + 2.2 * smooth(1.0, 6, out)) + .16 * rough(x, z) * smooth(0, .8, out)
        if with_beach:
            sides = smooth(27.6, 28.7, z + .12 * rough(x, z)) * (1 - smooth(36.3, 37.4, z + .12 * rough(x, z)))
            a, b = SLOPE
            end = BEACH_END + .5 + .6 * rough(1, z * .7)
            sand = BEACH_HEIGHT * smooth(a - .6, b + .6, x) * .97 - 1.9 * smooth(end, end + 6, x) + .05 * rough(x, z) * smooth(a, b, x)
            h = h * (1 - sides) + sand * sides if x < edge + 1.5 else max(h, h * (1 - sides) + sand * sides)
        return h
    p = lambda x, z: (x, height(x, z), z)
    return [[p(a, c), p(b, c), p(b, d), p(a, d)] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])]


def hills():
    """Rising ground in the west, outside the level."""
    xs, zs = np.linspace(-34, -110, 30), np.linspace(-80, 80, 56)
    bump = lambda x, z: 1.5 * math.sin(x * .13 + z * .05) + 1.2 * math.sin(z * .16 - x * .04)
    def height(x, z):
        t = min(max((-36 - x) / 40, 0), 1)
        return t * t * (3 - 2 * t) * (8 + bump(x, z))
    p = lambda x, z: (x, height(x, z), z)
    return [[p(a, c), p(b, c), p(b, d), p(a, d)] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])]


bpy.ops.wm.read_factory_settings(use_empty=True)
ground = bpy.data.materials.new("harbour_ground")
INLAND = [(-34, -80), (-10, -80), (-10, -45.4)] + PEN + QUAY + [(3, 21), (3, 80), (-34, 80)]
top = add("Land", flat(INLAND))
south = add("SouthShore", shore(np.arange(3, 24.1, .35), np.concatenate([np.arange(21, 46, .35), np.arange(46, 80.5, 1.2)]), SOUTH + FAR_SOUTH, True))
north = add("NorthShore", shore(np.arange(-10, 24.1, .7), np.append(np.arange(-80, -45.4, .7), -45.4), NORTH, False))
west = add("Hills", hills())
for o in (south, north, west):
    merge = o.modifiers.new("weld", "WELD")          # one smooth surface
    merge.merge_threshold = .001
    for polygon in o.data.polygons:
        polygon.use_smooth = True
for o in (top, south, north, west):
    o.data.materials.append(ground)
# People can only stand inside the level.
add("Land-colonly", flat(outline(-34, -49, 41)) + beach())
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "levels", "mission_02", "land.glb"), export_format="GLB", export_yup=True, export_apply=True)

# --- Picture ---

axis = (np.arange(SIZE) + .5) / SIZE * METRES - METRES / 2
X, Z = np.meshgrid(axis + CENTRE[0], axis + CENTRE[1])
X, Z = X.astype(np.float32), Z.astype(np.float32)


def noise(cells):
    """Smooth random values between -1 and 1."""
    grid = rng.uniform(-1, 1, (cells + 1, cells + 1)).astype(np.float32)
    t = np.linspace(0, cells, SIZE, endpoint=False)
    i, f = t.astype(int), (t % 1).astype(np.float32)
    f = f * f * (3 - 2 * f)
    rows = grid[i] * (1 - f)[:, None] + grid[i + 1] * f[:, None]
    return rows[:, i] * (1 - f) + rows[:, i + 1] * f


def curve(points, steps=9):
    """A smooth line through the points."""
    p = [np.array(q, float) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    line = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(steps):
            t = i / steps
            line.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return line + [p[-2]]


def to_line(points, reach):
    """Distance to a smooth line, up to the given reach."""
    far = np.full((SIZE, SIZE), reach, np.float32)
    line = curve(points)
    scale = SIZE / METRES
    for a, b in zip(line, line[1:]):
        lo = np.minimum(a, b) - reach
        hi = np.maximum(a, b) + reach
        i0, i1 = [int(np.clip((v - CENTRE[0] + METRES / 2) * scale, 0, SIZE)) for v in (lo[0], hi[0])]
        k0, k1 = [int(np.clip((v - CENTRE[1] + METRES / 2) * scale, 0, SIZE)) for v in (lo[1], hi[1])]
        if i0 >= i1 or k0 >= k1:
            continue
        x, z = X[k0:k1, i0:i1], Z[k0:k1, i0:i1]
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
        far[k0:k1, i0:i1] = np.minimum(far[k0:k1, i0:i1], np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
    return far


def to_box(cx, cz, hx, hz):
    return np.hypot(np.maximum(np.abs(X - cx) - hx, 0), np.maximum(np.abs(Z - cz) - hz, 0))


wild = noise(18) * .5 + noise(50) * .35 + noise(140) * .2
WEST_ROAD = [(-62, 8), (-46, 3), (-30, 0), (-18, -1.5), (-12, -1.5)]
MAIN = [(-12, -1.5), (-5, -.5), (2, 2), (6, 8), (6.6, 14), (6.5, 20), (5, 27), (0, 35), (-8, 46)]
NORTHERN = [(-5, -.5), (0, -4), (1.6, -10), (2.4, -18), (4, -25), (6.6, -30)]
QUAYSIDE = [(1.5, 1), (7, -1), (12, -3), (15.5, -8)]

bare = np.full((SIZE, SIZE), 9, np.float32)      # metres from the nearest bare ground
for line, half in ((WEST_ROAD, 2.6), (MAIN, 3.4), (NORTHERN, 3.2), (QUAYSIDE, 3.2)):
    bare = np.minimum(bare, to_line(line, 9) - half)
# The courtyard, the northern yard, the quay, gun nests, the beach and the ground beside buildings.
for box in ((2, 3, 9.5, 8.5), (10, 3, 4, 6), (3.2, -20, 4.8, 10), (16, -4, 2.6, 26), (-2, -5.5, 3, 2.6), (13, 12, 4.5, 4.5), (9.5, 32.5, 5.2, 5), (-7, 14, 7.3, 5.2), (-9, -9.5, 5.6, 5.3), (-7.5, -21.5, 6.2, 6.2),
            (11.5, -18, 4.2, 9.8), (-10.8, 5, 1.8, 2), (17, -38, 14, 9)):
    bare = np.minimum(bare, to_box(*box))
red = np.clip(.60 - (bare + wild * 1.7) * .42, 0, 1)
# Thin patches in the grass everywhere.
red = np.maximum(red, np.clip(noise(26) * .5 + noise(80) * .3 - .05, 0, .5))

stones = np.full((SIZE, SIZE), 9, np.float32)
for line, half in ((MAIN, 2.3), (NORTHERN, 2.6), (QUAYSIDE, 3.0), (WEST_ROAD, 1.2)):
    stones = np.minimum(stones, to_line(line, 9) - half)
for box in ((3.4, -20, 4.4, 9.4), (11, 2, 2.6, 13)):
    stones = np.minimum(stones, to_box(*box))
green = np.clip(.66 - (stones + wild * 1.3) * .5, 0, 1) * np.clip(.80 + noise(22) * .55 + noise(9) * .35, 0, 1)

# Wheel tracks: two grooves each, with treads, cutting through the dirt on the stones.
wet = np.zeros((SIZE, SIZE), np.float32)
TRACKS = [WEST_ROAD[1:] + MAIN[1:7], [(-30, 1), (-18, -.6), (-11, -.4), (-3, 1.6), (3, 6), (5.4, 13), (5.6, 22), (3, 30)], [(-26, -1), (-12, -2.4), (-4, -2.2), (.6, -7), (1, -14), (0, -20)],
          [(6.8, 20), (7.6, 12), (5.6, 4), (2, -2), (1.8, -10), (3.6, -18), (5.4, -26)], [(1, 6), (5, 0), (9.6, -2.8), (15.6, -3.4)], [(2.6, 18), (1.6, 10), (3, 4), (8.6, 1.2), (14, 3)],
          [(-10, -1), (-3, 3), (1.4, 9), (2.6, 14)], [(5.6, -12), (5.2, -18), (1.4, -21)], [(6.5, 16), (9.5, 9), (11.6, 2), (15.8, -2), (16.6, -12), (16.4, -24)]]
tread = .72 + .28 * np.sign(np.sin((X + Z) * 34))
for line in TRACKS:
    path = curve(line)
    for side in (-.72, .72):
        shifted = []
        for i, p in enumerate(path[::3]):
            q = path[min(i * 3 + 1, len(path) - 1)] - path[max(i * 3 - 1, 0)]
            shifted.append(p + np.array([-q[1], q[0]]) / max(np.hypot(*q), 1e-6) * side)
        d = to_line(shifted, .5)
        groove = np.clip((.17 - d) / .06, 0, 1) * tread * np.clip(.75 + wild * .9, .15, 1)
        wet = np.maximum(wet, groove * .42)
        red = np.maximum(red, np.clip((.35 - d) / .2, 0, 1) * .8)
        green *= 1 - np.clip((.22 - d) / .10, 0, 1) * .45
# Puddles, mostly in the tracks and where the road is lowest.
PUDDLES = [(-1.5, 1.5, 1.3), (3.4, 7.4, 1.2), (4.6, 5.2, .8), (-6, .8, 1.0), (1.2, -3, .9), (7.4, .4, 1.1), (8.6, 6.8, .9), (5.4, 11.8, 1.0), (2.2, 11.6, .7), (12.4, -1.8, 1.0), (15.6, 6.8, .8), (15.4, -10.5, 1.0), (1.4, -12.6, .9),
           (4.6, -16.4, 1.2), (.2, -22.6, .9), (6.0, -24, 1.0), (-15.4, -1.2, .9), (-21, -1.2, 1.2), (-28, 1.0, 1.0), (6.0, 22.6, 1.0), (3.6, 29.4, 1.1), (-9.6, 2.6, .8), (10.2, 13.2, .8), (16.2, 15, .7), (9.2, -4.2, .8), (.6, 33.6, .8)]
shape = noise(60) * .30 + noise(150) * .16
for x, z, r in PUDDLES:
    long, turned = rng.uniform(1.2, 2.0), rng.uniform(0, math.pi)
    dx, dz = X - x, Z - z
    a, b = dx * math.cos(turned) + dz * math.sin(turned), -dx * math.sin(turned) + dz * math.cos(turned)
    d = np.hypot(a / long, b * long ** .3) / r + shape
    wet = np.maximum(wet, np.clip(1.15 - d * .62, 0, 1) * (d < 1.8))
wet = np.maximum(wet, np.clip(noise(30) * .30 + noise(90) * .14 + .02, 0, .30) * (red > .5))

# The beach is wet where the waves reach it.
wet = np.maximum(wet, np.clip((X - 7.5) / 5 + wild * .25, 0, .30) * np.clip(4.8 - np.abs(Z - 32.5), 0, 1))

quay = np.minimum(to_box(16.2, -4.8, 1.8, 26), to_box(16.8, -4.8, 1.2, 26) )
quay = np.minimum(quay, to_box(13, 12, 3.7, 3.7))
alpha = np.clip(.10 + (quay + wild * .8) * .75 + np.clip(noise(40) * .5 + noise(120) * .35, -.2, .6) * .5, 0, 1)
red = np.maximum(red, 1 - np.clip(quay - .4, 0, 1))

# No grass grows indoors: the round bunker, the warehouse, the submarine pen, and the command bunker.
for x, z, half_x, half_z in ((-9, -9.5, 4.8, 4.5), (11.5, -18, 3.6, 9.1), (17, -38, 13, 8), (-7, 14, 5, 6)):
    red = np.maximum(red, to_box(x, z, half_x, half_z) <= 0)

# No grass grows on the sea.
coast = np.interp(Z, [z for _, z in NORTH[1:] + QUAY + SOUTH + FAR_SOUTH], [x for x, _ in NORTH[1:] + QUAY + SOUTH + FAR_SOUTH])
red = np.maximum(red, np.clip((X - coast + .6) * 2, 0, 1))

picture = np.dstack([red, green, wet, alpha]).astype(np.float32)[::-1]
image = bpy.data.images.new("earth_map", SIZE, SIZE, alpha=True)
image.colorspace_settings.name = "Non-Color"
image.alpha_mode = "CHANNEL_PACKED"
image.pixels.foreach_set(picture.ravel())
image.filepath_raw = os.path.join(ROOT, "levels", "mission_02", "earth_map.png")
image.file_format = "PNG"
image.save()
