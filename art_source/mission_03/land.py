"""Makes the ground of mission 3: a camp in the bend of a river, as a model and as the picture that
says what covers it. Run from the project folder:

    blender -b --factory-startup -P art_source/mission_03/land.py

The channels of the picture are explained in assets/materials/terrain.gdshader."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from ground_kit import *

SIZE, METRES, CENTRE = 2048, 100.0, (-2.0, -6.0)
rng = np.random.default_rng(33)

# --- Land ---

# The river comes from the north, east of the camp, and turns west, south of it.
CAMP_EAST, CAMP_SOUTH, FAR_EAST, FAR_SOUTH = 17.0, 12.0, 30.0, 25.0
WEST, NORTH, EAST, SOUTH = -47.0, -40.0, 45.0, 16.0            # as far as people can walk
BRIDGE = 1.5                                                     # its place on the Z axis
WATER = -1.5                                                     # just above the surface of the river
# Places where a swimmer can climb out: across the slope from, to; top, foot and edge of the slope.
SOUTH_LANDINGS = [(-38.0, -34.0), (9.0, 12.6)]                   # x from, to, on the camp's south bank
SOUTH_SLOPE = (7.0, 10.6)
EAST_LANDINGS = [(-34.8, -31.2)]                                # z from, to, on the camp's east bank
EAST_SLOPE = (12.0, 15.6)
FAR_LANDING, FAR_SLOPE = (8.2, 11.8), (35.0, 31.4)              # on the east side of the river

# Where the ground is bare. It is level there, too.
NORTH_ROAD = [(-14, -62), (-9, -46), (-3, -34), (1, -25), (-.5, -16), (-1, -8), (1, -2), (7, 1), (15, 1.5), (18, 1.5)]
WEST_ROAD = [(-62, -6), (-48, -4), (-36, -5.5), (-26, -4), (-18, -4), (-9, -3), (-1, -4)]
CAMP = (-1.0, -10.0, 21.0, 21.0)                                 # middle and half size


def woods():
    """A picture of the bumps in the jungle west and north of the camp. They lie on top of the level
    land that people walk on, never below it."""
    p = Picture(512, METRES, CENTRE, np.random.default_rng(6))
    inside = np.minimum(np.minimum(9.0 - p.Z, 14.0 - p.X), np.minimum(p.to_box(*CAMP), p.to_box(-43.7, 9, 2, 2)))
    road = np.minimum(p.to_line(NORTH_ROAD, 9), p.to_line(WEST_ROAD, 9))
    landing = np.minimum(p.to_box(-36, 9, 2.6, 4), p.to_box(12, -33, 4, 2.6))
    bumps = np.clip(p.noise(9) * .55 + p.noise(20) * .28 + p.noise(48) * .08 + .32, 0, None)
    return bumps * .75 * step(0, 4, inside) * step(2.4, 5.5, road) * step(0, 3, landing)


WOODS = woods()
pixel = lambda v, middle: int(np.clip(((v - middle) / METRES + .5) * 512, 0, 511))
bump = lambda x, z: float(WOODS[pixel(z, CENTRE[1]), pixel(x, CENTRE[0])]) if WEST - 4 < x < EAST and NORTH - 9 < z < SOUTH else 0.0
rough = lambda x, z: math.sin(x * 2.1 + z * .9) * .5 + math.sin(z * 2.7 - x * 1.3 + 1) * .35 + math.sin(z * 5.9 + x * 4.1) * .15
wander = lambda v, k: .75 + .45 * math.sin(v * .55 + k) + .30 * math.sin(v * 1.35 + k * 2)


def height(x, z):
    """The ground that can be seen. Its banks wander, but only towards the river: people walk on
    the plain shapes below, so it never lies lower than those."""
    straight = smooth(1.0, 3.0, abs(z - BRIDGE))        # the planks begin right at the edge
    camp = max(x - CAMP_EAST - wander(z, 1) * straight, z - CAMP_SOUTH - wander(x, 3))
    out = min(camp, FAR_SOUTH - wander(x, 5) - z, FAR_EAST - wander(z, 7) * straight - x)
    h = 0 if out < 0 else -(1.55 * smooth(0, .95, out + .22 * rough(x, z)) + 2.0 * smooth(1.0, 5, out)) + .10 * rough(x, z) * smooth(0, .6, out)
    def landing(across, a, b, along, top, foot):
        nonlocal h
        t = across + .18 * rough(x, z)
        side = smooth(a - .5, a + .4, t) * (1 - smooth(b - .4, b + .5, t))
        s = 1 if foot > top else -1
        d = (along - top) * s
        length = (foot - top) * s
        mud = WATER * .97 * smooth(-.5, length + .5, d) - 2.4 * smooth(length + 1.5, length + 6, d) + .04 * rough(x, z) * smooth(0, 1, d)
        h = h * (1 - side) + mud * side
    if -9 < z - 8 < 14:
        for a, b in SOUTH_LANDINGS:
            landing(x, a, b, z, *SOUTH_SLOPE)
    if x < 24:
        for a, b in EAST_LANDINGS:
            landing(z, a, b, x, *EAST_SLOPE)
    if x > 24:
        landing(z, *FAR_LANDING, x, *FAR_SLOPE)
    # Hills around the level.
    away = max(WEST - 3 - x, NORTH - 6 - z, x - EAST - 1)
    if away > 0 and out < 0:
        h += smooth(0, 38, away) * (9 + 1.8 * math.sin(x * .13 + z * .05) + 1.5 * math.sin(z * .16 - x * .04))
    return h + (bump(x, z) if out < 0 else 0)


axis_x = np.concatenate([np.linspace(-120, -53, 17)[:-1], np.arange(-53, 48.1, .55), np.linspace(49, 100, 14)])
axis_z = np.concatenate([np.linspace(-120, -57, 16)[:-1], np.arange(-57, 30, .55), np.linspace(30.5, 80, 14)])
bpy.ops.wm.read_factory_settings(use_empty=True)
points = [to_blender(x, height(x, z), z) for z in axis_z for x in axis_x]
n = len(axis_x)
quads = [(k * n + i, (k + 1) * n + i, (k + 1) * n + i + 1, k * n + i + 1) for k in range(len(axis_z) - 1) for i in range(n - 1)]
mesh = bpy.data.meshes.new("Land")
mesh.from_pydata(points, [], quads)
mesh.polygons.foreach_set("use_smooth", [True] * len(quads))
mesh.materials.append(bpy.data.materials.new("jungle_ground"))
bpy.context.scene.collection.objects.link(bpy.data.objects.new("Land", mesh))

# What people stand on.
camp = [(WEST, NORTH), (CAMP_EAST, NORTH)]
floors = []
for a, b in EAST_LANDINGS:
    top, foot = EAST_SLOPE
    camp += [(CAMP_EAST, a), (top, a), (top, b), (CAMP_EAST, b)]
    floors += [[(top, 0, a), (foot, WATER, a), (foot, WATER, b), (top, 0, b)], [(foot, WATER, a), (CAMP_EAST, WATER, a), (CAMP_EAST, WATER, b), (foot, WATER, b)]]
camp.append((CAMP_EAST, CAMP_SOUTH))
for a, b in reversed(SOUTH_LANDINGS):
    top, foot = SOUTH_SLOPE
    camp += [(b, CAMP_SOUTH), (b, top), (a, top), (a, CAMP_SOUTH)]
    floors += [[(a, 0, top), (a, WATER, foot), (b, WATER, foot), (b, 0, top)], [(a, WATER, foot), (a, WATER, CAMP_SOUTH), (b, WATER, CAMP_SOUTH), (b, WATER, foot)]]
camp.append((WEST, CAMP_SOUTH))
(a, b), (top, foot) = FAR_LANDING, FAR_SLOPE
far = [(FAR_EAST, -16), (EAST, -16), (EAST, SOUTH), (FAR_EAST, SOUTH), (FAR_EAST, b), (top, b), (top, a), (FAR_EAST, a)]
floors += [[(top, 0, a), (top, 0, b), (foot, WATER, b), (foot, WATER, a)], [(foot, WATER, a), (foot, WATER, b), (FAR_EAST, WATER, b), (FAR_EAST, WATER, a)]]
add("Land-colonly", flat(camp) + flat(far) + floors)
bumpy = [[(x, bump(x, z), z) for x, z in ((a, c), (b, c), (b, d), (a, d))] for a, b in zip(axis_x, axis_x[1:]) for c, d in zip(axis_z, axis_z[1:]) if WEST <= a and b <= CAMP_EAST and NORTH <= c and d <= CAMP_SOUTH]
add("Woods-colonly", [q for q in bumpy if max(v[1] for v in q) > .004])
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "levels", "mission_03", "land.glb"), export_format="GLB", export_yup=True, export_apply=True)
places = lambda middle: np.arange(512) / 512 * METRES - METRES / 2 + middle
save_height(os.path.join(ROOT, "levels", "mission_03", "height.png"), np.array([[height(x, z) for x in places(CENTRE[0])] for z in places(CENTRE[1])], np.float32), -2.0, 2.0)

# --- Picture ---

picture = Picture(SIZE, METRES, CENTRE, rng)
X, Z, noise, to_line, to_box = picture.X, picture.Z, picture.noise, picture.to_line, picture.to_box
wild = noise(18) * .5 + noise(50) * .35 + noise(140) * .2
TO_JETTY = [(-1, -3), (-3, 2), (-4, 7), (-4, 12)]
TO_SHACK = [(1, -20), (6, -21), (11, -22)]
EAST_PATH = [(29, 1.5), (33, 1.0), (38, -2.5), (44, -5), (56, -8)]
STEPS = [(-3, -17), (-1, -14)]

bare = np.full((SIZE, SIZE), 9, np.float32)      # metres from the nearest bare ground
for line, half in ((NORTH_ROAD, 2.7), (WEST_ROAD, 1.9), (TO_JETTY, 1.9), (TO_SHACK, 2.2), (EAST_PATH, 1.4), (STEPS, 1.5)):
    bare = np.minimum(bare, to_line(line, 9) - half)
for box in ((2.5, -11, 5, 8), (11.5, -17, 3.2, 3.6), (12, -26, 3.4, 2.4), (-10, 3.5, 4.4, 2.4), (-10, -15, 2.4, 4.2), (13, -7, 1.6, 2), (-19, .5, 1.6, 1.6), (6.5, -32, 1.6, 1.6), (-13.5, -6.5, 1.8, 1.4), (4, 2.5, 3, 1.4)):
    bare = np.minimum(bare, to_box(*box))
red = np.clip(.60 - (bare + wild * 1.6) * .42, 0, 1)
red = np.maximum(red, np.clip(noise(26) * .5 + noise(80) * .3 - .05, 0, .5))         # thin patches everywhere

wet = np.zeros((SIZE, SIZE), np.float32)
TRACKS = [NORTH_ROAD[:-1], WEST_ROAD, [(-9, -46), (-2.4, -35), (2.2, -24), (2.4, -17)], [(1, -25), (4.6, -20.6), (8, -21.4)], [(-1, -8), (1.6, -11), (2.4, -16)], [(-18, -4.6), (-8, -4.4), (-1.6, -9), (-.8, -18)],
          [(-10, -2.6), (-3.4, -1.4), (3, 1.4), (12, 2.2)]]
for line in TRACKS:
    groove, worn, _ = picture.wheel_tracks(line, wild)
    wet, red = np.maximum(wet, groove), np.maximum(red, worn)
PUDDLES = [(-.6, -21, .8), (1.2, -8.4, .8), (-2.8, -5.4, .9), (2.2, -1.6, .55), (-5.4, -3.4, .7), (-11, -3.6, .55), (-2.2, .8, .5), (6.6, .2, .6), (-3.6, -33, .7), (4.2, -20.8, .5), (-22, -4.4, .6), (-30, -4.8, .8), (-41, -4.6, .6),
           (9.4, -20.4, .45), (35, 0, .4)]
shape = noise(60) * .30 + noise(150) * .16
for x, z, r in PUDDLES:
    wet = np.maximum(wet, picture.puddle(x, z, r, shape))
wet = np.maximum(wet, np.clip(noise(30) * .30 + noise(90) * .14 + .06, 0, .30) * (red > .5))

# The banks are wet mud, and nothing grows in the river.
out = np.minimum(np.minimum(np.maximum(X - CAMP_EAST, Z - CAMP_SOUTH), FAR_SOUTH - Z), FAR_EAST - X)
red = np.maximum(red, np.clip((out - .35 + wild * .5) * 1.6, 0, 1))
wet = np.maximum(wet, np.clip((out - .2) * .5, 0, .33))
for a, b in SOUTH_LANDINGS:
    red = np.maximum(red, np.clip(1.1 - (to_box((a + b) / 2, 11.5, 1.4, 3.6) + wild * .6), 0, 1))
for a, b in EAST_LANDINGS:
    red = np.maximum(red, np.clip(1.1 - (to_box(16.5, (a + b) / 2, 3.6, 1.3) + wild * .6), 0, 1))
red = np.maximum(red, np.clip(1.1 - (to_box(30.6, sum(FAR_LANDING) / 2, 3.6, 1.4) + wild * .6), 0, 1))
# No grass grows indoors or under the hut.
for x, z, half_x, half_z in ((12, -26, 2.9, 2.0), (-10, -15, 2.4, 4.3), (-14.5, -7.2, 1.2, 1.2)):
    red = np.maximum(red, to_box(x, z, half_x, half_z) <= 0)
green = np.zeros_like(red)
picture.save(os.path.join(ROOT, "levels", "mission_03", "earth_map.png"), red, green, wet, np.ones_like(red))
