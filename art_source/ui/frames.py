"""Draws the metal frames and buttons of the interface to assets/ui/. Run from the project folder:

    blender -b --factory-startup -P art_source/ui/frames.py

Every shape is a height map that is lit from the top left, over a worn painted surface."""
import os
import bpy
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui")
rng = np.random.default_rng(3)


def noise(h, w, cell):
    a, b = np.arange(h) / cell, np.arange(w) / cell
    grid = rng.uniform(-1, 1, (int(h / cell) + 3, int(w / cell) + 3))
    i, j = a.astype(int), b.astype(int)
    f, g = (a - i)[:, None], (b - j)[None]
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (grid[i][:, j] * (1 - f) + grid[i + 1][:, j] * f) * (1 - g) + (grid[i][:, j + 1] * (1 - f) + grid[i + 1][:, j + 1] * f) * g


def box(size, inset, radius):
    """Distance in pixels to the edge of a rounded square: positive inside."""
    c = (np.arange(size) + .5) - size / 2
    x, y = np.meshgrid(c, c)
    half = size / 2 - inset - radius
    qx, qy = np.abs(x) - half, np.abs(y) - half
    return radius - np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) - np.minimum(np.maximum(qx, qy), 0)


def step(d, soft=1.0):
    return np.clip(d / soft + .5, 0, 1)


def light(height, colour, alpha, gloss=.25, worn=.5):
    """Colour of a surface with this height in pixels."""
    h, w = height.shape
    dy, dx = np.gradient(height)
    n = np.stack([-dx, -dy, np.ones_like(dx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    lamp = np.array([-.50, -.62, .62]) / np.linalg.norm([-.50, -.62, .62])
    lit = np.clip(n @ lamp, 0, 1) / lamp[2]
    shine = np.clip(n @ ((lamp + [0, 0, 1]) / np.linalg.norm(lamp + [0, 0, 1])), 0, 1) ** 30 * gloss
    grain = 1 + worn * (.10 * noise(h, w, 9) + .12 * noise(h, w, 31) + .05 * rng.uniform(-1, 1, (h, w)))
    edge = np.clip(np.hypot(dx, dy) * 1.2, 0, 1) * np.clip(noise(h, w, 5) + .25, 0, 1) * worn
    rgb = np.asarray(colour) * (grain * lit)[..., None]
    rgb = rgb * (1 - .45 * edge[..., None]) + np.array([.42, .40, .32]) * (.45 * edge)[..., None] + (shine - gloss * .35)[..., None] * .35
    return np.dstack([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)])


def save(image, name):
    h, w = image.shape[:2]
    picture = bpy.data.images.new(name, w, h, alpha=True)
    picture.alpha_mode = "STRAIGHT"
    picture.pixels.foreach_set(image[::-1].astype(np.float32).ravel())
    picture.filepath_raw = os.path.abspath(os.path.join(OUT, name + ".png"))
    picture.file_format = "PNG"
    picture.save()


def panel():
    s = 128
    d = box(s, 1, 9)
    height = 3 * step(d - 2, 3) - 2.2 * step(d - 9, 2.5)
    c = np.arange(s) + .5
    x, y = np.meshgrid(c, c)
    for px in (13, s - 13):
        for py in (13, s - 13):
            r = np.hypot(x - px, y - py)
            height += 2.2 * np.clip(1 - (r / 4.6) ** 2, 0, 1) ** .5
    colour = np.array([.165, .170, .135]) * np.where(d > 9, .72, 1.25)[..., None]
    save(light(height, colour, step(d)), "panel")


def button(name, colour, raised, glow=0.0):
    s = 96
    d = box(s, 1, 10)
    y = (np.arange(s) / s)[:, None]
    height = raised * (3.4 * step(d - 5, 5)) - 1.8 * step(d - 2.5, 1.5) + .8 * step(d - 12, 2) * raised
    shade = np.where(d > 4, 1.12 - .34 * y, .35)
    image = light(height, np.array(colour) * shade[..., None], step(d), .18, .4)
    if glow:
        rim = np.exp(-((d - 5) / 3.0) ** 2) * glow
        image[..., :3] = np.clip(image[..., :3] + rim[..., None] * np.array([.30, .85, .25]), 0, 1)
    save(image, name)


def slot():
    s = 64
    d = box(s, 0, 6)
    height = -4 * step(d - 3, 3)
    save(light(height, np.array([.075, .080, .066]) * np.where(d > 3, 1, 2.1)[..., None], step(d), .1, .35), "slot")


def selected():
    """The bright frame of the selected operative."""
    s = 96
    d = box(s, 7, 8)
    line = np.exp(-(d / 1.9) ** 2)
    glow = np.exp(-np.abs(d) / 3.6) * .55
    rgb = np.array([.36, .95, .26]) + line[..., None] * np.array([.35, .05, .30])
    save(np.dstack([np.clip(rgb, 0, 1), np.clip(line + glow, 0, 1)]), "selected")


def compass():
    """The ring around the map, with a mark for every ten degrees and an arrow for north."""
    s = 640
    c = (np.arange(s) + .5) - s / 2
    x, y = np.meshgrid(c, c)
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 360
    outer, inner = 296, 246
    ring = np.minimum(outer - r, r - inner)
    height = 7 * step(ring - 5, 9) - 4 * step(np.minimum(outer - 13 - r, r - inner - 12), 3)
    off = np.abs((a + 5) % 10 - 5) * np.pi / 180 * r
    big = np.abs((a + 45) % 90 - 45) * np.pi / 180 * r
    mark = np.maximum(step(1.6 - off, 1.2) * step(np.minimum(outer - 18 - r, r - inner - 17), 1), step(3.4 - big, 1.2) * step(np.minimum(outer - 15 - r, r - inner - 14), 1))
    height -= 2 * mark
    colour = np.array([.36, .315, .205]) * np.where(ring > 14, .62, 1.05)[..., None]
    colour = colour * (1 - mark[..., None]) + np.array([.80, .74, .52]) * mark[..., None]
    image = light(height, colour, step(ring), .55, .8)
    for turned in (0, 90, 180, 270):             # points at the four quarters
        t = np.radians(turned)
        u, v = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t)
        north = turned == 0
        size = 27 if north else 19
        tip = np.minimum((v + outer + (20 if north else 9)) * .42 - np.abs(u), -(v + outer - size))
        bump = light(np.clip(tip, 0, 8) * .9, np.array([.86, .78, .50] if north else [.50, .44, .28]), step(tip), .6, .6)
        m = bump[..., 3:]
        image[..., :3] = image[..., :3] * (1 - m) + bump[..., :3] * m
        image[..., 3:] = np.maximum(image[..., 3:], m)
    shadow = np.clip(1 - np.abs(r - inner) / 16, 0, 1) * (r < inner) * .55      # falls on the map
    image[..., 3] = np.maximum(image[..., 3], shadow)
    image[..., :3] *= np.where(r < inner - .5, 0, 1)[..., None]
    save(image, "compass")


panel()
button("button", (.255, .260, .200), 1.0)
button("button_hover", (.330, .340, .255), 1.0)
button("button_pressed", (.215, .260, .165), -.55, .55)
button("button_disabled", (.150, .152, .128), .55)
slot()
selected()
compass()
