"""Makes the ground of mission 1: land with a river as a model, a picture of its height for the
grass, and the picture that says what covers it. Run from the project folder:

    blender -b --factory-startup -P art_source/mission_01/land.py

After changing it, let Godot import the files and bake the navigation mesh of the level again."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.dont_write_bytecode = True
from ground_kit import *

SIZE, METRES, CENTRE = 2048, 100.0, (0.0, 0.0)
LOW, HIGH = -1.0, 4.0           # black and white in the picture of heights
OUT = os.path.join(ROOT, "levels", "mission_01")
picture = Picture(SIZE, METRES, CENTRE, np.random.default_rng(3))
X, Z, noise, to_line, to_box = picture.X, picture.Z, picture.noise, picture.to_line, picture.to_box

ROAD = [(62, -8), (44, -4), (33, -1.5), (24, -.6), (18.5, 1.9), (15.4, 6.6), (11.6, 5.8), (8, 3.4), (0, 3.4), (-8, 4), (-16, 4), (-24, 3), (-32, 0), (-46, -5), (-62, -6)]
# Where people walk: half a width, and points.
PATHS = [(.9, [(27, 27), (20, 24), (14.5, 21), (13.5, 14), (14, 8.5)]), (1.0, [(16.2, 8), (13.8, 7.6)]), (1.0, [(2.5, -2), (3, 2)]),
         (.8, [(-16, 4), (-19, -4), (-18.5, -14), (-17.5, -26)]), (.7, [(10.5, 2), (10.6, -12), (2.5, -12.4), (-3, -12), (-3, 2)]),
         (.6, [(10, 18.5), (0, 19), (-7, 18.5), (-7, 6)]), (.55, [(-7.5, 3), (-7.7, -10), (-7.5, -26)])]
# Bare ground around things: centre x, z and half sizes.
WORN = [(12.5, -3.5, .7, .7), (17, 13.5, .5, .5), (12, 16, .7, .7), (-2, -19, 1.2, .5), (-6, 7, .4, .4), (25.5, 14, .6, .6), (-1, 18, .6, .6), (12, -14, .6, .6), (-15.6, -26.5, .6, 1.4), (15.2, 10.2, .5, 1.5)]
BUILDINGS = [(4, -6, 5.5, 4.5), (20, 8, 4.5, 3.5)]
# Level ground for places that people use, and on both sides of cover: on a slope, guards would
# look over it.
LEVEL = BUILDINGS + [(21, 20, 5.2, 2), (4, 22, 5.2, 2), (18, -6, 2, 5.2), (3, 6, 3.1, 2), (13, 3, 2, 2.6), (-4, 14, 3.1, 2), (5, -16, 3.1, 2), (-5, -10, 2, 2.6), (12.5, -3.5, 2, 2),
                     (17, 13.5, .8, .8), (12, 16, 2, 2), (-2, -19, 2, 2), (-6, 7, .8, .8), (-6.4, -4.6, .5, 1.3), (-18, -24, 3, 3), (23.4, -1.2, 3.5, 1.4), (26.5, 26.5, 1.5, 1.5)]

road = to_line(ROAD, 9)
ways = np.full((SIZE, SIZE), 9, np.float32)
for half, points in PATHS:
    ways = np.minimum(ways, to_line(points, 9) - half)
level = np.full((SIZE, SIZE), 99, np.float32)
for box in LEVEL:
    level = np.minimum(level, to_box(*box))
pads = np.minimum(to_box(*BUILDINGS[0]), to_box(*BUILDINGS[1]))

# --- Heights ---
# Between the edges of the level, the river is a rectangle of water 4 m wide, with a bridge from
# z = 2 to z = 6. Its banks slope outside this rectangle. Beyond the level the river winds.
middle = -12 - 8 * step(32, 50, np.abs(Z)) * np.where(Z < 0, 1, .8)
shore = np.abs(X - middle) - 2.32 - (noise(26) * .16 + noise(70) * .10)
hills = noise(9) * .55 + noise(21) * .28 + noise(55) * .07
outside = step(31, 52, np.maximum(np.abs(X), np.abs(Z)))
height = hills * .62 * step(0, 3.5, level) * (.3 + .7 * step(0, 4, np.minimum(road - 1.5, ways)))
height += outside * (1.6 + noise(7) * 1.2)
height = height * step(1.2, 5, road) + (height * .3 - .05) * (1 - step(1.2, 5, road)) * step(0, 1, level)
# Near the water the land lies just above it, and nowhere else below it.
height = height * step(.8, 5, shore) + .02 * (1 - step(.8, 5, shore))
height = np.where(shore > .8, np.maximum(height, -.06), height)
bank = np.where(shore > 0, -.1 + .12 * step(0, .9, shore), -.1 + .55 * shore + np.minimum(shore + .5, 0) * 1.4)
height = np.where(shore < .9, np.minimum(height, bank), height)
bridge = np.maximum(np.abs(Z - 4) - 1.9, 0)
height = np.where(np.abs(X - middle) < 3.2, np.maximum(height, -bridge * 8), height)
height = np.clip(height, LOW, HIGH)

near, far = np.arange(-32, 32.1, .5), np.arange(-50, -32, 1.0)
xs = np.unique(np.round(np.concatenate([[-110], far, near, -far, [110], np.arange(-22, -6, .25)]), 3))
zs = np.unique(np.round(np.concatenate([[-110], far, near, -far, [110], (1.9, 2.1, 2.2, 5.8, 5.9, 6.1)]), 3))
export_land(os.path.join(OUT, "land.glb"), height, METRES, xs, zs, "mission_01_ground")
save_height(os.path.join(OUT, "height.png"), height, LOW, HIGH)

# --- Cover ---
wild = noise(18) * .5 + noise(50) * .35 + noise(140) * .2
bare = np.minimum(np.minimum(road - 1.75, ways - .1), pads - .25)
for box in WORN:
    bare = np.minimum(bare, to_box(*box))
red = np.clip(.62 - (bare + wild * 1.3) * .46, 0, 1)
# A strip of grass between the wheels, where the road leaves the farm.
red *= 1 - .75 * np.clip(1 - road / .45, 0, 1) * step(13, 21, np.abs(X - 4)) * np.clip(.7 + wild, 0, 1)
red = np.maximum(red, np.clip(noise(30) * .5 + noise(90) * .35 - .22, 0, .42))
muddy = np.clip(.80 - (shore - .1 + wild * .8) * .9, 0, 1)
red = np.maximum(red, muddy)

# An old cobbled yard in front of the house, half buried in dirt.
stones = to_box(4.5, 1.9, 5.6, 1.6)
green = np.clip(.72 - (stones + wild * .9) * .60, 0, 1) * np.clip(.92 + noise(22) * .4 + noise(9) * .3, 0, 1)
crossing = np.clip(1.1 - np.maximum(np.abs(Z - 4) - 1.6, np.abs(X + 12) - 2.4) * 1.6, 0, 1) * np.clip(.80 + noise(40) * .5, 0, 1)
green = np.maximum(green, crossing)
red = np.maximum(red, np.clip(green * 1.3, 0, 1) * (green > .3))

wet = np.clip(.42 - shore * .55, 0, .42)
for line in (ROAD[2:-2], [(24, -.6), (18, 3), (14.5, 9.5)]):
    groove, worn, cut = picture.wheel_tracks(line, wild)
    wet, red = np.maximum(wet, groove * .75), np.maximum(red, worn)
    green *= 1 - cut
shape = noise(60) * .30 + noise(150) * .16
for x, z, r in ((17.4, 3.4, .8), (-20.5, 3.6, .8), (10.9, -7.0, .5), (-6.6, 12.2, .5), (14.0, 11.6, .6)):
    wet = np.maximum(wet, picture.puddle(x, z, r, shape))
picture.save(os.path.join(OUT, "earth_map.png"), red, green, wet, np.ones_like(red))
print("land done", round(height.min(), 2), round(height.max(), 2), len(xs) * len(zs))
