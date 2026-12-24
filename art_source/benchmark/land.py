"""Makes the ground of the benchmark scene: gentle land as a model, a picture of its height for the
grass, and the picture that says what covers it. Run from the project folder:

    blender -b --factory-startup -P art_source/benchmark/land.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from ground_kit import *

SIZE, METRES, CENTRE = 2048, 100.0, (0.0, 0.0)
# Heights between these two become black and white in the picture of heights.
LOW, HIGH, HEIGHT_PIXELS = -1.0, 4.0, 512
OUT = os.path.join(ROOT, "levels", "benchmark")
picture = Picture(SIZE, METRES, CENTRE, np.random.default_rng(14))
X, Z, noise, to_line, to_box = picture.X, picture.Z, picture.noise, picture.to_line, picture.to_box

ROAD = [(-60, 20), (-40, 15), (-26, 12.5), (-13, 8.6), (-2, 7.2), (8, 4.6), (17, -1), (28, -9), (42, -14), (60, -16)]
YARD = [(-3, 7), (-1.6, 2), (-.6, -4), (-.4, -11), (-3, -17)]
BARN_WAY = [(-1, -1), (2, -2.2), (6, -3)]
PADS = ((-8, -4, 5.4, 4.4), (6, -9, 3.4, 4.4))           # under the buildings

step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
road = to_line(ROAD, 9)
ways = np.minimum(to_line(YARD, 9), to_line(BARN_WAY, 9))
pads = np.minimum(to_box(*PADS[0]), to_box(*PADS[1]))

# --- Heights ---
hills = noise(9) * .55 + noise(21) * .28 + noise(55) * .07
outside = step(26, 50, np.maximum(np.abs(X), np.abs(Z)))
height = hills * .62 * step(0, 6, pads) * (.35 + .65 * step(1.5, 6, np.minimum(road, ways + .8)))
height += outside * (1.6 + noise(7) * 1.2)
height = height * step(1.2, 5, road) + (height * .35 - .13) * (1 - step(1.2, 5, road))
height += .10 * np.exp(-((road - 3.1) / .7) ** 2)             # a low bank beside the road
height = np.clip(height, LOW, HIGH)

at = lambda x, z: float(height[int(np.clip((z / METRES + .5) * SIZE, 0, SIZE - 1)), int(np.clip((x / METRES + .5) * SIZE, 0, SIZE - 1))])
bpy.ops.wm.read_factory_settings(use_empty=True)
near, far = np.arange(-30, 30.1, .5), np.arange(-50, -30, 2.0)
xs = np.concatenate([[-110], far, near, -far[::-1], [110]])
point = lambda x, z: (float(x), at(x, z), float(z))
land = add("Land-col", [[point(a, c), point(b, c), point(b, d), point(a, d)] for a, b in zip(xs, xs[1:]) for c, d in zip(xs, xs[1:])])
weld = land.modifiers.new("weld", "WELD")
weld.merge_threshold = .001
for polygon in land.data.polygons:
    polygon.use_smooth = True
land.data.materials.append(bpy.data.materials.new("benchmark_ground"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "land.glb"), export_format="GLB", export_yup=True, export_apply=True)

step_size = SIZE // HEIGHT_PIXELS
small = np.clip((height.reshape(HEIGHT_PIXELS, step_size, HEIGHT_PIXELS, step_size).mean((1, 3)) - LOW) / (HIGH - LOW), 0, 1)
image = bpy.data.images.new("height", HEIGHT_PIXELS, HEIGHT_PIXELS)
image.colorspace_settings.name = "Non-Color"
image.pixels.foreach_set(np.dstack([small, small, small, np.ones_like(small)]).astype(np.float32)[::-1].ravel())
image.filepath_raw, image.file_format = os.path.join(OUT, "height.png"), "PNG"
image.save()

# --- Cover ---
wild = noise(18) * .5 + noise(50) * .35 + noise(140) * .2
bare = np.minimum(road - 2.0, ways - 1.35)
for box in ((-4.6, 3, 2.6, 2.2), (6, -3.6, 2.2, 1.2), (11.3, -8, .9, 2.4), (-13.6, -3, .5, 2.6)):
    bare = np.minimum(bare, to_box(*box))
bare = np.minimum(bare, pads - .25)
red = np.clip(.62 - (bare + wild * 1.3) * .46, 0, 1)
# A strip of grass between the wheels, where the road leaves the farm.
red *= 1 - .75 * np.clip(1 - road / .45, 0, 1) * step(9, 16, np.abs(X - 1)) * np.clip(.7 + wild, 0, 1)
red = np.maximum(red, np.clip(noise(30) * .5 + noise(90) * .35 - .22, 0, .42))

stones = np.minimum(to_box(-9.4, 1.9, 2.9, 1.6), to_box(-4.4, 1.6, 2.0, .8))
green = np.clip(.72 - (stones + wild * .9) * .60, 0, 1) * np.clip(.92 + noise(22) * .4 + noise(9) * .3, 0, 1)
red = np.maximum(red, np.clip(green * 1.3, 0, 1) * (green > .3))

wet = np.zeros((SIZE, SIZE), np.float32)
for line in (ROAD, [(-20, 11), (-9, 8.2), (-3, 6), (-1.4, 1), (-.4, -5), (-.5, -12)]):
    groove, worn, cut = picture.wheel_tracks(line, wild)
    wet, red = np.maximum(wet, groove * .75), np.maximum(red, worn)
    green *= 1 - cut
shape = noise(60) * .30 + noise(150) * .16
for x, z, r in ((-13.4, 9.6, .8), (6.4, 5.6, .7), (-1.6, -7.4, .8)):
    wet = np.maximum(wet, picture.puddle(x, z, r, shape))
picture.save(os.path.join(OUT, "earth_map.png"), red, green, wet, np.ones_like(red))
print("land done", land.name, round(height.min(), 2), round(height.max(), 2))
