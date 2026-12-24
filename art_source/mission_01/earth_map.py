"""Draws where mission 1 has bare earth (red), cobblestones (green) and puddles (blue) instead of
grass (black). The channels are explained in assets/materials/ground.gdshader. Run from the project folder:

    blender -b --factory-startup -P art_source/mission_01/earth_map.py

The picture covers the level's 60 x 60 m. North (-Z in Godot) is at the top."""
import os
import bpy
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "levels", "mission_01", "earth_map.png")
SIZE, METRES = 512, 60.0
# Paths as (half width, points as x, z in metres).
PATHS = [(1.5, [(13.5, 6), (17, 1.5), (23.4, -1.2)]), (1.0, [(27, 27), (20, 24), (14.5, 21), (13.5, 14), (13.5, 9), (10, 4)]), (1.3, [(16.2, 8), (13.5, 8), (9, 3), (2.5, -.5), (2.5, -2)]),
         (1.3, [(8, 3), (0, 3.5), (-8, 4), (-16, 4)]), (.9, [(-16, 4), (-19, -4), (-18.5, -14), (-17.5, -26)]), (.8, [(10.5, 2), (10.5, -12), (2.5, -12.5), (-3, -12), (-3, 2)]),
         (.7, [(10, 18.5), (0, 19), (-7, 18.5), (-7, 6)]), (.7, [(-7.5, 3), (-7.6, -10), (-7.5, -26)])]
# Rectangles of earth as centre x, z and half sizes.
YARDS = [(4, -6, 5.2, 4.2), (20, 8, 4.4, 3.4), (12.5, -3.5, 1.6, 1.6), (17, 13.5, 1.2, 1.2), (12, 16, 1.6, 1.6), (-2, -19, 2.0, 1.2), (-6, 7, 1.2, 1.2), (25.5, 14, 1.4, 1.4), (-1, 18, 1.4, 1.4), (12, -14, 1.4, 1.4),
         (-12, 0, 2.3, 30), (-15.6, -26.5, 1.4, 2.2)]

rng = np.random.default_rng(3)


def noise(cells):
    """Smooth random values between -1 and 1."""
    grid = rng.uniform(-1, 1, (cells + 1, cells + 1))
    t = np.linspace(0, cells, SIZE, endpoint=False)
    i, f = t.astype(int), t % 1
    f = f * f * (3 - 2 * f)
    rows = grid[i] * (1 - f)[:, None] + grid[i + 1] * f[:, None]
    return rows[:, i] * (1 - f) + rows[:, i + 1] * f


axis = (np.arange(SIZE) + .5) / SIZE * METRES - METRES / 2
x, z = np.meshgrid(axis, axis)
far = np.full((SIZE, SIZE), 1e9)       # distance to the nearest earth, in metres
for half, points in PATHS:
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        dx, dz = bx - ax, bz - az
        t = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
        far = np.minimum(far, np.hypot(x - ax - t * dx, z - az - t * dz) - half)
for cx, cz, hx, hz in YARDS:
    outside = np.hypot(np.maximum(np.abs(x - cx) - hx, 0), np.maximum(np.abs(z - cz) - hz, 0))
    far = np.minimum(far, np.where(outside > 0, outside, -1))
ragged = far + noise(24) * .35 + noise(70) * .25
value = np.clip(.62 - ragged * .55, 0, 1)
# Thin patches in the open field.
value = np.maximum(value, np.clip(noise(9) * .5 + noise(30) * .25 - .12, 0, .42))
# The land around the level continues the colours at its edge, so paths must end before it.
border = METRES / 2 - np.maximum(np.abs(x), np.abs(z))
value *= np.clip(border / 1.5, 0, 1)
# An old cobbled yard in front of the house, half buried in dirt.
yard = np.hypot(np.maximum(np.abs(x - 4.5) - 6.5, 0), np.maximum(np.abs(z - 2.0) - 2.0, 0))
stones = np.clip(.74 - (yard + noise(24) * .6 + noise(70) * .3) * .5, 0, 1) * np.clip(.82 + noise(15) * .5, 0, 1)
value = np.maximum(value, stones * 1.1)
# Damp earth, with water in the deepest places of the paths. No concrete slabs.
wet = np.clip((noise(20) * .5 + noise(60) * .25) * 1.5 - .25, 0, 1) * np.clip((value - .55) * 4, 0, 1)
picture = np.ones((SIZE, SIZE, 4), np.float32)
picture[..., 0], picture[..., 1], picture[..., 2] = np.clip(value[::-1], 0, 1), stones[::-1], wet[::-1]
image = bpy.data.images.new("earth_map", SIZE, SIZE)
image.colorspace_settings.name = "Non-Color"
image.pixels.foreach_set(picture.ravel())
image.filepath_raw = os.path.abspath(OUT)
image.file_format = "PNG"
image.save()
