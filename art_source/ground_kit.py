"""Shared by the scripts that make the ground of a level: ground as a model, and the picture that
says what covers it. Everything uses Godot's axes: X is east, Z is south. The channels of the
picture are explained in assets/materials/terrain.gdshader."""
import math, os
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


# --- Model ---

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


def smooth(a, b, v):
    t = min(max((v - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def step(a, b, v):
    """The same as smooth, for a whole picture."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def export_land(path, height, metres, xs, zs, material):
    """Saves uneven ground with collision as a model. height is a picture in metres, centred on zero,
    and the ground goes on level outside it. xs and zs are the lines of the grid."""
    size = len(height)
    pixel = lambda v: int(np.clip((v / metres + .5) * size, 0, size - 1))
    point = lambda x, z: (float(x), float(height[pixel(z), pixel(x)]), float(z))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    land = add("Land-col", [[point(a, c), point(b, c), point(b, d), point(a, d)] for a, b in zip(xs, xs[1:]) for c, d in zip(zs, zs[1:])])
    weld = land.modifiers.new("weld", "WELD")
    weld.merge_threshold = .001
    for polygon in land.data.polygons:
        polygon.use_smooth = True
    land.data.materials.append(bpy.data.materials.new(material))
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True)


def save_height(path, height, low, high, pixels=512):
    """Saves a small picture of the height for Scatter: low is black and high is white."""
    k = len(height) // pixels
    small = np.clip((height.reshape(pixels, k, pixels, k).mean((1, 3)) - low) / (high - low), 0, 1)
    image = bpy.data.images.new("height", pixels, pixels)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.dstack([small, small, small, np.ones_like(small)]).astype(np.float32)[::-1].ravel())
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()


# --- Picture ---

class Picture:
    """A square seen from above, in metres. X and Z hold the place of every pixel."""

    def __init__(self, size, metres, centre, rng):
        self.size, self.metres, self.centre, self.rng = size, metres, centre, rng
        axis = (np.arange(size) + .5) / size * metres - metres / 2
        x, z = np.meshgrid(axis + centre[0], axis + centre[1])
        self.X, self.Z = x.astype(np.float32), z.astype(np.float32)

    def noise(self, cells):
        """Smooth random values between -1 and 1."""
        grid = self.rng.uniform(-1, 1, (cells + 1, cells + 1)).astype(np.float32)
        t = np.linspace(0, cells, self.size, endpoint=False)
        i, f = t.astype(int), (t % 1).astype(np.float32)
        f = f * f * (3 - 2 * f)
        rows = grid[i] * (1 - f)[:, None] + grid[i + 1] * f[:, None]
        return rows[:, i] * (1 - f) + rows[:, i + 1] * f

    def to_line(self, points, reach):
        """Distance to a smooth line, up to the given reach."""
        far = np.full((self.size, self.size), reach, np.float32)
        line = curve(points)
        scale = self.size / self.metres
        for a, b in zip(line, line[1:]):
            lo = np.minimum(a, b) - reach
            hi = np.maximum(a, b) + reach
            i0, i1 = [int(np.clip((v - self.centre[0] + self.metres / 2) * scale, 0, self.size)) for v in (lo[0], hi[0])]
            k0, k1 = [int(np.clip((v - self.centre[1] + self.metres / 2) * scale, 0, self.size)) for v in (lo[1], hi[1])]
            if i0 >= i1 or k0 >= k1:
                continue
            x, z = self.X[k0:k1, i0:i1], self.Z[k0:k1, i0:i1]
            d = b - a
            t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
            far[k0:k1, i0:i1] = np.minimum(far[k0:k1, i0:i1], np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
        return far

    def to_box(self, cx, cz, hx, hz):
        return np.hypot(np.maximum(np.abs(self.X - cx) - hx, 0), np.maximum(np.abs(self.Z - cz) - hz, 0))

    def wheel_tracks(self, line, wild):
        """Two grooves with treads along a line: their depth, how much grass they wear away, and how
        far they cut into cobblestones."""
        tread = .72 + .28 * np.sign(np.sin((self.X + self.Z) * 34))
        groove, worn, cut = [np.zeros((self.size, self.size), np.float32) for _ in range(3)]
        path = curve(line)
        for side in (-.72, .72):
            shifted = []
            for i, p in enumerate(path[::3]):
                q = path[min(i * 3 + 1, len(path) - 1)] - path[max(i * 3 - 1, 0)]
                shifted.append(p + np.array([-q[1], q[0]]) / max(np.hypot(*q), 1e-6) * side)
            d = self.to_line(shifted, .5)
            groove = np.maximum(groove, np.clip((.17 - d) / .06, 0, 1) * tread * np.clip(.75 + wild * .9, .15, 1) * .42)
            worn = np.maximum(worn, np.clip((.35 - d) / .2, 0, 1) * .8)
            cut = 1 - (1 - cut) * (1 - np.clip((.22 - d) / .10, 0, 1) * .45)
        return groove, worn, cut

    def puddle(self, x, z, r, shape):
        long, turned = self.rng.uniform(1.2, 2.0), self.rng.uniform(0, math.pi)
        dx, dz = self.X - x, self.Z - z
        a, b = dx * math.cos(turned) + dz * math.sin(turned), -dx * math.sin(turned) + dz * math.cos(turned)
        d = np.hypot(a / long, b * long ** .3) / r + shape
        return np.clip(1.15 - d * .62, 0, 1) * (d < 1.8)

    def save(self, path, red, green, blue, alpha):
        image = bpy.data.images.new("earth_map", self.size, self.size, alpha=True)
        image.colorspace_settings.name = "Non-Color"
        image.alpha_mode = "CHANNEL_PACKED"
        image.pixels.foreach_set(np.dstack([red, green, blue, alpha]).astype(np.float32)[::-1].ravel())
        image.filepath_raw = path
        image.file_format = "PNG"
        image.save()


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
