"""Makes the pictures of twigs that all trees and bushes are covered with. Every leaf is modelled
and lit by an even white sky, so the picture holds its colour and the shade between the leaves.
Each picture has four different twigs that grow upwards from the middle of their lower edge.

    blender -b --factory-startup -P art_source/nature/twigs.py -- [names]"""
import math, os, random, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector as V

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SIZE = 1024
Z = V((0, 0, 1))
# Sizes are fractions of the width of one twig. Colours are linear: old leaves, young leaves, stems.
KINDS = {
    "oak": dict(leaf=.150, wide=.30, lobes=3.5, stems=9, leaves=9, old=(.085, .150, .028), young=(.190, .270, .050), stem=(.10, .07, .045), spread=1.0, seed=1),
    "birch": dict(leaf=.095, wide=.36, lobes=0, stems=12, leaves=11, old=(.140, .200, .035), young=(.300, .350, .070), stem=(.12, .08, .06), spread=.85, seed=2),
    "hazel": dict(leaf=.190, wide=.42, lobes=0, stems=7, leaves=7, old=(.075, .150, .035), young=(.170, .270, .060), stem=(.12, .09, .06), spread=1.0, seed=3),
    "privet": dict(leaf=.090, wide=.26, lobes=0, stems=15, leaves=13, old=(.050, .105, .030), young=(.130, .215, .050), stem=(.10, .08, .05), spread=1.0, seed=4),
    "hawthorn": dict(leaf=.095, wide=.36, lobes=2.5, stems=12, leaves=10, old=(.065, .125, .030), young=(.140, .210, .050), stem=(.10, .07, .05), spread=1.0, seed=5, flowers=((.78, .76, .66), 46, .030)),
    "broom": dict(leaf=.060, wide=.16, lobes=0, stems=26, leaves=15, old=(.070, .125, .035), young=(.150, .210, .055), stem=(.08, .12, .04), spread=.62, seed=6, flowers=((.62, .40, .035), 60, .026)),
    "beech": dict(leaf=.125, wide=.34, lobes=0, stems=10, leaves=10, old=(.095, .165, .030), young=(.230, .320, .060), stem=(.11, .09, .07), spread=1.0, seed=8),
    "poplar": dict(leaf=.085, wide=.46, lobes=0, stems=13, leaves=11, old=(.100, .165, .040), young=(.220, .300, .080), stem=(.13, .11, .08), spread=.60, seed=9),
    "apple": dict(leaf=.105, wide=.32, lobes=0, stems=10, leaves=10, old=(.075, .130, .040), young=(.160, .225, .075), stem=(.10, .07, .05), spread=1.0, seed=10, flowers=((.42, .070, .035), 3, .024)),
    "bramble": dict(leaf=.140, wide=.36, lobes=2, stems=9, leaves=8, old=(.045, .090, .025), young=(.130, .180, .045), stem=(.16, .06, .05), spread=1.0, seed=11, flowers=((.045, .010, .030), 22, .022)),
    "dry": dict(leaf=.120, wide=.30, lobes=2.5, stems=9, leaves=7, old=(.110, .078, .042), young=(.255, .185, .100), stem=(.10, .075, .05), spread=1.0, seed=12),
    "fern": dict(leaf=.052, wide=.30, lobes=0, stems=30, leaves=15, old=(.070, .140, .030), young=(.190, .290, .060), stem=(.14, .11, .05), spread=1.45, seed=13, frond=True),
    "pine": dict(needles=.125, stems=6, old=(.040, .080, .040), young=(.110, .165, .070), stem=(.16, .09, .05), seed=14, tufts=True),
    "fir": dict(needles=.060, stems=13, old=(.030, .068, .034), young=(.085, .150, .060), stem=(.13, .085, .05), seed=7),
    # The jungle.
    "palm": dict(leaflets=44, wide=.0085, reach=.47, old=(.055, .115, .022), young=(.170, .240, .050), stem=(.24, .22, .08), seed=21),
    "sword_fern": dict(leaflets=27, wide=.0150, reach=.30, old=(.050, .125, .025), young=(.150, .260, .050), stem=(.12, .11, .04), seed=22),
    "bamboo": dict(leaf=.250, wide=.085, lobes=0, stems=9, leaves=7, old=(.100, .160, .030), young=(.250, .300, .070), stem=(.16, .17, .06), spread=.9, seed=23),
    "banana": dict(blade=.44, tears=11, old=(.075, .165, .025), young=(.190, .300, .050), stem=(.30, .34, .12), seed=24),
    "taro": dict(heart=.66, old=(.045, .125, .030), young=(.120, .230, .050), stem=(.16, .24, .09), seed=25),
    "rainforest": dict(leaf=.210, wide=.30, lobes=0, stems=8, leaves=7, old=(.040, .095, .022), young=(.130, .210, .040), stem=(.11, .09, .05), spread=1.0, seed=26),
    "fig": dict(leaf=.130, wide=.34, lobes=0, stems=12, leaves=9, old=(.050, .105, .026), young=(.165, .230, .050), stem=(.11, .09, .06), spread=1.0, seed=27),
}


class Mesh:
    def __init__(self):
        self.verts, self.faces, self.colours = [], [], []

    def add(self, points, faces, colours):
        n = len(self.verts)
        self.verts += [tuple(p) for p in points]
        self.faces += [tuple(n + i for i in f) for f in faces]
        self.colours += [(*c, 1.0) for c in colours]

    def finish(self):
        mesh = bpy.data.meshes.new("twigs")
        mesh.from_pydata(self.verts, [], self.faces)
        layer = mesh.color_attributes.new("Colour", "FLOAT_COLOR", "POINT")
        layer.data.foreach_set("color", np.array(self.colours, np.float32).ravel())
        o = bpy.data.objects.new("twigs", mesh)
        bpy.context.scene.collection.objects.link(o)
        m = bpy.data.materials.new("leaf")
        m.use_nodes = True
        shader = m.node_tree.nodes["Principled BSDF"]
        paint = m.node_tree.nodes.new("ShaderNodeVertexColor")
        paint.layer_name = "Colour"
        m.node_tree.links.new(paint.outputs[0], shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value = 1
        shader.inputs["Specular IOR Level"].default_value = 0
        mesh.materials.append(m)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def leaf(mesh, r, base, along, facing, length, k, colour):
    """A folded, drooping blade with a pale midrib."""
    side = along.cross(facing).normalized()
    facing = side.cross(along).normalized()
    fold, droop = r.uniform(.15, .45), r.uniform(.05, .35)
    points, colours, faces, n = [], [], [], 8
    for i in range(n + 1):
        t = i / n
        half = k["wide"] * length * math.sin(math.pi * min(t * .97 + .03, 1) ** .8) ** .75
        if k["lobes"]:
            half *= .80 + .26 * math.sin(t * k["lobes"] * math.tau)
        p = base + along * length * t - facing * droop * length * t * t
        edge = facing * fold * half
        points += [p - side * half + edge, p, p + side * half + edge]
        shade = r.uniform(.92, 1.06)
        colours += [mix(colour, (0, 0, 0), .06), mix(colour, (.45, .48, .22), .22), tuple(c * shade * .93 for c in colour)]
        if i:
            a = (i - 1) * 3
            faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    mesh.add(points, faces, colours)


def stick(mesh, a, b, ra, rb, colour):
    d = (b - a).normalized()
    s = d.cross(Z).normalized()
    u = s.cross(d)
    ring = lambda p, q: [p + (s * math.cos(t) + u * math.sin(t)) * q for t in (0, 1.57, 3.14, 4.71)]
    mesh.add(ring(a, ra) + ring(b, rb), [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], [colour] * 8)


def flower(mesh, r, p, size, colour):
    for i in range(5):
        a = math.tau * i / 5 + r.random()
        d = V((math.cos(a), math.sin(a), .25))
        s = V((-math.sin(a), math.cos(a), 0)) * size * .42
        c = tuple(v * r.uniform(.85, 1.05) for v in colour)
        mesh.add([p, p + d * size * .6 - s, p + d * size, p + d * size * .6 + s], [(0, 1, 2, 3)], [mix(c, (.35, .30, .08), .4), c, c, c])


def leafy(mesh, r, k, corner):
    """One twig in a square of one by one."""
    root = corner + V((.5, .02, 0))
    top = V((r.uniform(-.05, .05), .80, 0))
    main = lambda t: root + top * t + V((math.sin(t * 5 + k["seed"]) * .02, 0, .04 * t))
    for i in range(8):
        stick(mesh, main(i / 8), main((i + 1) / 8), .010 * (1 - i / 10), .010 * (1 - (i + 1) / 10), k["stem"])
    tips = []
    for i in range(k["stems"]):
        t = .10 + .90 * i / max(k["stems"] - 1, 1)
        side = 1 if i % 2 else -1
        angle = side * math.radians(r.uniform(38, 66)) * (1 - .8 * t ** 3) * k["spread"]
        length = (.46 - .26 * t) * r.uniform(.8, 1.1) * (.75 + .5 * math.sin(math.pi * min(t + .2, 1)))
        if k.get("frond"):          # shorter and shorter towards the tip
            length = .40 * (1 - t) ** .75 * min(1, .45 + t * 4) + .02
        a = main(t)
        d = V((math.sin(angle), math.cos(angle), r.uniform(-.15, .25)))
        b = a + d * length
        stick(mesh, a, b, .006, .003, k["stem"])
        tips.append((a, b, d))
    blades = []
    for a, b, d in tips:
        for i in range(k["leaves"]):
            t = .15 + .85 * i / max(k["leaves"] - 1, 1)
            swing = (1 if i % 2 else -1) * math.radians(r.uniform(25, 75)) * (1 - .7 * t ** 4)
            if k.get("frond"):
                swing = (1 if i % 2 else -1) * math.radians(62) * (1 - .8 * t ** 6)
            way = Matrix.Rotation(swing, 3, "Z") @ d
            way.z = r.uniform(-.35, .35)
            size = k["leaf"] * r.uniform(.7, 1.1)
            if k.get("frond"):
                size *= 1.25 - .75 * t
            blades.append((a.lerp(b, t) + Z * r.uniform(-.05, .08), way.normalized(), size, min(max(t * .55 + r.uniform(-.25, .45), 0), 1)))
    for p, way, size, young in blades:
        end = p + way * size
        if not (corner.x + .02 < end.x < corner.x + .98 and corner.y + .01 < end.y < corner.y + .98 and corner.x + .03 < p.x < corner.x + .97):
            continue
        facing = (Z + V((r.uniform(-.55, .55), r.uniform(-.55, .55), 0))).normalized()
        c = mix(k["old"], k["young"], young)
        leaf(mesh, r, p, way, facing, size, k, tuple(v * r.uniform(.88, 1.12) for v in c))
    if "flowers" in k:
        colour, count, size = k["flowers"]
        for _ in range(count):
            a, b, d = r.choice(tips)
            p = a.lerp(b, r.uniform(.3, 1)) + V((r.uniform(-.05, .05), r.uniform(-.04, .04), .12))
            if corner.x + .05 < p.x < corner.x + .95 and corner.y + .05 < p.y < corner.y + .95:
                flower(mesh, r, p, size * r.uniform(.8, 1.2), colour)


def needled(mesh, r, k, corner):
    """A flat branch of a fir, with side shoots that hang a little."""
    root = corner + V((.5, .01, 0))
    shoots = [(root, root + V((r.uniform(-.02, .02), .95, 0)), .012)]
    for i in range(k["stems"] * 2):
        t = .05 + .87 * (i // 2) / k["stems"]
        side = 1 if i % 2 else -1
        a = shoots[0][0].lerp(shoots[0][1], t + r.uniform(0, .03))
        length = min(.44, (1.02 - t) * .60) * r.uniform(.82, 1.05)
        angle = side * math.radians(r.uniform(48, 60))
        b = a + V((math.sin(angle), math.cos(angle), r.uniform(-.12, .05))) * length
        shoots.append((a, b, .006))
        for j in range(4):
            u = .22 + .20 * j
            c = a.lerp(b, u)
            turn = angle + (1 if j % 2 else -1) * math.radians(r.uniform(34, 48))
            shoots.append((c, c + V((math.sin(turn), math.cos(turn), r.uniform(-.1, .1))) * length * (.50 - .32 * u) , .004))
    for a, b, width in shoots:
        stick(mesh, a, b, width, width * .4, k["stem"])
        d = b - a
        count = int(d.length / .0055)
        for i in range(count):
            t = i / count
            way = math.radians(r.uniform(28, 62)) * (1 if i % 2 else -1) * (1 - .6 * t ** 6)
            w = Matrix.Rotation(way, 3, "Z") @ d.normalized()
            w.z = r.uniform(-.1, .45)
            p, size = a + d * t, k["needles"] * r.uniform(.7, 1.05) * (.62 if width < .005 else .85)
            q = p + w * size
            if not (corner.x + .01 < q.x < corner.x + .99 and corner.y < q.y < corner.y + .99):
                continue
            s = V((-w.y, w.x, 0)).normalized() * .0042
            c = tuple(v * r.uniform(.8, 1.2) for v in mix(k["old"], k["young"], min(max((t - .45) * 1.3 + r.uniform(-.2, .2), 0), 1)))
            mesh.add([p - s, p + s, q + s * .4, q - s * .4], [(0, 1, 2, 3)], [tuple(v * .7 for v in c)] * 2 + [c] * 2)


def tufted(mesh, r, k, corner):
    """A branch of a pine: bare below, with bundles of long needles at the ends of its shoots."""
    root = corner + V((.5, .01, 0))
    top = root + V((r.uniform(-.04, .04), .80, 0))
    stick(mesh, root, top, .013, .006, k["stem"])
    shoots = [(root.lerp(top, .55), top)]
    for i in range(k["stems"] * 2):
        t = .12 + .80 * (i // 2) / k["stems"]
        angle = (1 if i % 2 else -1) * math.radians(r.uniform(35, 62))
        a = root.lerp(top, t)
        b = a + V((math.sin(angle), math.cos(angle), r.uniform(-.1, .1))) * (.46 - .26 * t) * r.uniform(.8, 1.1)
        stick(mesh, a, b, .006, .004, k["stem"])
        shoots.append((a.lerp(b, .35), b))
    for a, b in shoots:
        d = (b - a).normalized()
        for i in range(95):
            t = r.random() ** .6
            way = Matrix.Rotation(math.radians(r.gauss(0, 50)), 3, "Z") @ d
            way.z = r.uniform(-.2, .6)
            p, size = a.lerp(b, t), k["needles"] * r.uniform(.7, 1.1)
            q = p + way * size
            if not (corner.x + .01 < q.x < corner.x + .99 and corner.y < q.y < corner.y + .99):
                continue
            s = V((-way.y, way.x, 0)).normalized() * .0042
            c = tuple(v * r.uniform(.75, 1.25) for v in mix(k["old"], k["young"], min(max(t - .3 + r.uniform(-.3, .3), 0), 1)))
            mesh.add([p - s, p + s, q + s * .4, q - s * .4], [(0, 1, 2, 3)], [tuple(v * .6 for v in c)] * 2 + [c] * 2)


def feathered(mesh, r, k, corner):
    """A whole leaf of a palm or fern: a ridge with leaflets on both sides."""
    root = corner + V((.5, .005, 0))
    main = lambda t: root + V((0, .955 * t, 0))
    for i in range(12):
        stick(mesh, main(i / 12), main((i + 1) / 12), .011 * (1 - i / 13), .011 * (1 - (i + 1) / 13), k["stem"])
    n = k["leaflets"]
    for i in range(n * 2):
        side, t = 1 if i % 2 else -1, .06 + .93 * (i // 2 + r.uniform(-.25, .25)) / n
        length = k["reach"] * (math.sin(math.pi * min(t * .80 + .17, 1)) ** .55) * r.uniform(.88, 1.04)
        angle = side * math.radians(78 - 46 * t ** 1.6 + r.uniform(-7, 7))
        way = V((math.sin(angle), math.cos(angle), 0))
        length = min(length, (.975 - .955 * t) / (way.y + .12) + .01)      # stays in its own picture
        across = V((way.y, -way.x, 0))
        colour = mix(k["old"], k["young"], min(max(t * .7 + r.uniform(-.25, .35), 0), 1))
        if r.random() < .05:
            colour = (.24, .17, .06)                # withered
        points, colours = [], []
        for u, w in ((0, .55), (.3, 1), (.7, .75), (1, .06)):
            p = main(t) + way * length * u + V((0, length * .12 * u * u, .03 * math.sin(u * 2.4) + r.uniform(0, .012)))
            wide = across * k["wide"] * w
            points += [p - wide, p + V((0, 0, .006)), p + wide]
            shade = .80 + .3 * u
            colours += [tuple(c * shade for c in colour), tuple(c * shade * 1.25 for c in colour), tuple(c * shade * .88 for c in colour)]
        mesh.add(points, [f for q in range(0, 9, 3) for f in ((q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4))], colours)


def bladed(mesh, r, k, corner):
    """One big leaf that fills the picture. Wind tears the leaves of bananas between their veins."""
    root = corner + V((.5, .01, 0))
    n, high = 72, .96
    half = lambda t: k["blade"] * math.sin(math.pi * min(t * .90 + .08, 1) ** .9) ** .42
    for side in (-1, 1):
        cuts = sorted(r.uniform(.10, .96) for _ in range(k["tears"]))
        for a, c in zip([0.0] + cuts, cuts + [1.0]):
            hang, tone, points, colours = r.uniform(-.03, .03), r.uniform(.88, 1.10), [], []
            rows = max(int((c - a) * n), 2)
            for i in range(rows + 1):
                t = a + (c - a) * i / rows
                # Strips get narrower towards the edge, so gaps open between them.
                squeeze = .05 * (abs(i / rows - .5) * 2) ** 3
                for j in range(6):
                    u = j / 5
                    slope = .16 * u * (1 - .4 * t)
                    y = min(max(t * high + slope * (1 - t) + hang * u * u, 0), .975)
                    x = side * half(t) * u * (1 - squeeze * 3 * u)
                    vein = .90 + .14 * (math.sin(t * 150) * .5 + .5) * u ** .3
                    colour = mix(k["old"], k["young"], min(max(.15 + .55 * u + r.uniform(-.04, .04), 0), 1))
                    if u == 1 and r.random() < .5:
                        colour = (.20, .15, .05)
                    points.append(root + V((x, y, .05 * u)))
                    colours.append(tuple(v * vein * tone for v in colour))
            faces = [(i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6) for i in range(rows) for j in range(5)]
            mesh.add(points, faces if side > 0 else [f[::-1] for f in faces], colours)
    for i in range(12):
        stick(mesh, root + V((0, high * i / 12, .02)), root + V((0, high * (i + 1) / 12, .02)), .013 * (1 - i / 13), .013 * (1 - (i + 1) / 13), k["stem"])


def heart(mesh, r, k, corner):
    """A heart-shaped leaf. Its stalk is fixed at 0.3 of the height."""
    middle = corner + V((.5, .30, 0))
    outline = [(0, k["heart"]), (12, .56), (30, .47), (60, .43), (90, .42), (120, .39), (145, .33), (162, .25), (174, .12), (180, .04)]
    rays, rings = 48, 7
    for side in (-1, 1):
        points, colours = [], []
        for i in range(rays + 1):
            a = 180 * i / rays
            reach = float(np.interp(a, *zip(*outline))) * r.uniform(.985, 1.0)
            way = V((side * math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            for j in range(rings):
                u = j / (rings - 1)
                vein = max(0, 1 - abs((a / 26) % 1 - .5) * 14) * (1 - u * .6)
                colour = mix(mix(k["old"], k["young"], min(max(.15 + .5 * u + r.uniform(-.05, .05), 0), 1)), k["stem"], vein * .55)
                points.append(middle + way * reach * u + Z * (.10 * u * (1 - u) + .015 * math.sin(a * .24) * u))
                colours.append(colour)
        faces = [(i * rings + j, i * rings + j + 1, (i + 1) * rings + j + 1, (i + 1) * rings + j) for i in range(rays) for j in range(rings - 1)]
        mesh.add(points, faces if side < 0 else [f[::-1] for f in faces], colours)
    stick(mesh, middle, middle + V((0, k["heart"] * .95, .03)), .011, .003, k["stem"])


def spread_colour(image):
    """Gives the empty parts the colour of the nearest leaves, so scaled-down pictures get no dark rims."""
    levels = [np.concatenate([image[..., :3] * image[..., 3:], image[..., 3:]], -1)]
    while levels[-1].shape[0] > 1:
        a = levels[-1]
        levels.append((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4)
    result = levels[-1][..., :3] / np.maximum(levels[-1][..., 3:], 1e-6)
    for a in levels[-2::-1]:
        coarse = result.repeat(2, 0).repeat(2, 1)
        weight = np.clip(a[..., 3:], 0, 1)
        result = a[..., :3] + coarse * (1 - weight)
    return np.concatenate([result, image[..., 3:]], -1)


def paint(name):
    k = KINDS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = Mesh()
    for i in range(4):
        r = random.Random(k["seed"] * 10 + i)
        (tufted if "tufts" in k else needled if "needles" in k else feathered if "leaflets" in k else bladed if "blade" in k else heart if "heart" in k else leafy)(mesh, r, k, V((i % 2, i // 2, 0)))
    mesh.finish()
    scene = bpy.context.scene
    world = scene.world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.type, camera.data.ortho_scale, camera.location = "ORTHO", 2, (1, 1, 5)
    scene.collection.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 48, False
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    path = os.path.join(ROOT, "assets", "textures", f"twigs_{name}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(path)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.empty(SIZE * SIZE * 4, np.float32)
    image.pixels.foreach_get(pixels)
    pixels = spread_colour(pixels.reshape(SIZE, SIZE, 4))
    image.pixels.foreach_set(pixels.astype(np.float32).ravel())
    image.save()
    print("painted", name, "covers", round(float((pixels[..., 3] > .5).mean()), 2))


if __name__ == "__main__":
    for name in [a for a in sys.argv[sys.argv.index("--") + 1:] if a in KINDS] or KINDS:
        paint(name)
