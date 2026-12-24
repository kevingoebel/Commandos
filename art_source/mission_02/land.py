"""Makes the ground of mission 2: the land as a model, and the picture that says what covers it.
Run from the project folder:

    blender -b --factory-startup -P art_source/mission_02/land.py

The channels of the picture are explained in assets/materials/terrain.gdshader."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from ground_kit import *

SIZE, METRES, CENTRE = 2048, 100.0, (-12.0, -4.0)
rng = np.random.default_rng(12)

# Roads: the ground is level there, and the picture shows them.
WEST_ROAD = [(-62, 8), (-46, 3), (-30, 0), (-18, -1.5), (-12, -1.5)]
MAIN = [(-12, -1.5), (-5, -.5), (2, 2), (6, 8), (6.6, 14), (6.5, 20), (5, 27), (0, 35), (-8, 46)]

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


def beach():
    a, b = SLOPE
    return [[(a, 0, 28), (b, BEACH_HEIGHT, 28), (b, BEACH_HEIGHT, 37), (a, 0, 37)], [(b, BEACH_HEIGHT, 28), (BEACH_END, BEACH_HEIGHT, 28), (BEACH_END, BEACH_HEIGHT, 37), (b, BEACH_HEIGHT, 37)]]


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


def hills(x, z):
    """How high the ground rises in the west, outside the level."""
    t = min(max((-36 - x) / 40, 0), 1)
    return t * t * (3 - 2 * t) * (8 + 1.5 * math.sin(x * .13 + z * .05) + 1.2 * math.sin(z * .16 - x * .04))


def woods():
    """A picture of the height of the woods. They lie on top of the level land, never below it."""
    p = Picture(512, METRES, CENTRE, np.random.default_rng(5))
    x, z = p.X, p.Z
    inside = np.maximum(-15.2 - x, np.minimum(np.maximum(z - 21.3, -31.5 - z), 1.5 - x))
    road = np.minimum(p.to_line(WEST_ROAD, 9), p.to_line(MAIN, 9))
    used = np.minimum(p.to_box(-7, 39.5, 1.5, 1.5), p.to_box(-17.4, 6.6, 1.8, 1.5))
    bumps = np.clip(p.noise(9) * .55 + p.noise(20) * .28 + p.noise(48) * .08 + .30, 0, None)
    return bumps * .75 * step(0, 4, inside) * step(2.6, 6, road) * step(0, 3, used)


def height(x, z):
    pixel = lambda v, middle: int(np.clip(((v - middle) / METRES + .5) * 512, 0, 511))
    return float(WOODS[pixel(z, CENTRE[1]), pixel(x, CENTRE[0])]) + hills(x, z)


def uneven(xs, zs):
    """The ground of the woods and hills, where it is higher than the level land."""
    p = lambda x, z: (float(x), height(x, z), float(z))
    quads = [[p(a, c), p(b, c), p(b, d), p(a, d)] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])]
    return [q for q in quads if max(v[1] for v in q) > .004]


bpy.ops.wm.read_factory_settings(use_empty=True)
ground = bpy.data.materials.new("harbour_ground")
WOODS = woods()
INLAND = [(-110, -80), (-10, -80), (-10, -45.4)] + PEN + QUAY + [(3, 21), (3, 80), (-110, 80)]
top = add("Land", flat(INLAND))
south = add("SouthShore", shore(np.arange(3, 24.1, .35), np.concatenate([np.arange(21, 46, .35), np.arange(46, 80.5, 1.2)]), SOUTH + FAR_SOUTH, True))
north = add("NorthShore", shore(np.arange(-10, 24.1, .7), np.append(np.arange(-80, -45.4, .7), -45.4), NORTH, False))
rows = np.concatenate([np.arange(-80, -49, 2), np.arange(-49, 41, .5), np.arange(41, 80.1, 1.5)])
west = add("Woods", uneven(np.concatenate([np.linspace(-110, -36, 26), np.arange(-34, 2.1, .5)]), rows))
for o in (south, north, west):
    merge = o.modifiers.new("weld", "WELD")          # one smooth surface
    merge.merge_threshold = .001
    for polygon in o.data.polygons:
        polygon.use_smooth = True
for o in (top, south, north, west):
    o.data.materials.append(ground)
# People can only stand inside the level.
add("Land-colonly", flat(outline(-34, -49, 41)) + beach())
add("Woods-colonly", uneven(np.arange(-34, 2.1, .5), np.arange(-49, 41.1, .5)))
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "levels", "mission_02", "land.glb"), export_format="GLB", export_yup=True, export_apply=True)
rows, columns = np.arange(512) / 512 * METRES - METRES / 2 + CENTRE[1], np.arange(512) / 512 * METRES - METRES / 2 + CENTRE[0]
save_height(os.path.join(ROOT, "levels", "mission_02", "height.png"), np.array([[height(x, z) for x in columns] for z in rows], np.float32), 0.0, 8.0)

# --- Picture ---

picture = Picture(SIZE, METRES, CENTRE, rng)
X, Z, noise, to_line, to_box = picture.X, picture.Z, picture.noise, picture.to_line, picture.to_box
wild = noise(18) * .5 + noise(50) * .35 + noise(140) * .2
NORTHERN = [(-5, -.5), (0, -4), (1.6, -10), (2.4, -18), (4, -25), (6.6, -30)]
QUAYSIDE = [(1.5, 1), (7, -1), (12, -3), (15.5, -8)]

# Where guards and visitors walk in the woods.
TRODDEN = [[(-15, 1), (-16.4, 8.6), (-17.2, 20.6), (-7.4, 22.6), (-1.5, 25.2), (4, 26)], [(-7, 39), (-5, 32), (-1.5, 25.2)]]
bare = np.full((SIZE, SIZE), 9, np.float32)      # metres from the nearest bare ground
for line, half in ((WEST_ROAD, 2.6), (MAIN, 3.4), (NORTHERN, 3.2), (QUAYSIDE, 3.2), *((line, .55) for line in TRODDEN)):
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
for line in TRACKS:
    groove, worn, cut = picture.wheel_tracks(line, wild)
    wet, red = np.maximum(wet, groove), np.maximum(red, worn)
    green *= 1 - cut
# Puddles, mostly in the tracks and where the road is lowest.
PUDDLES = [(-1.5, 1.5, 1.3), (3.4, 7.4, 1.2), (4.6, 5.2, .8), (-6, .8, 1.0), (1.2, -3, .9), (7.4, .4, 1.1), (8.6, 6.8, .9), (5.4, 11.8, 1.0), (2.2, 11.6, .7), (12.4, -1.8, 1.0), (15.6, 6.8, .8), (15.4, -10.5, 1.0), (1.4, -12.6, .9),
           (4.6, -16.4, 1.2), (.2, -22.6, .9), (6.0, -24, 1.0), (-15.4, -1.2, .9), (-21, -1.2, 1.2), (-28, 1.0, 1.0), (6.0, 22.6, 1.0), (3.6, 29.4, 1.1), (-9.6, 2.6, .8), (10.2, 13.2, .8), (16.2, 15, .7), (9.2, -4.2, .8), (.6, 33.6, .8)]
shape = noise(60) * .30 + noise(150) * .16
for x, z, r in PUDDLES:
    wet = np.maximum(wet, picture.puddle(x, z, r, shape))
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

picture.save(os.path.join(ROOT, "levels", "mission_02", "earth_map.png"), red, green, wet, alpha)
