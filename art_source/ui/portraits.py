"""Renders the portraits of the operatives to assets/ui/portrait_<name>.png. The clothes and hats
are those of the characters in the game, with a face in much more detail. Run from the project
folder:

    blender -b --factory-startup -P art_source/ui/portraits.py [-- <folder for a test> [names]]"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.dont_write_bytecode = True
import build

EYES = V((0, .006, 1.683))       # the middle between the eyes, in metres
# Differences between the faces. Sizes in centimetres, colours as linear RGB.
FACES = {"green_beret": dict(seed=1, jaw=1.10, thin=0.0, nose=1.05, brow=1.25, skin=(.47, .27, .185), stubble=.85, brows=(.045, .026, .016), iris=(.035, .062, .072), moustache=0, turn=14, tilt=0),
         "spy": dict(seed=5, jaw=.93, thin=.45, nose=1.15, brow=.95, skin=(.50, .31, .225), stubble=.25, brows=(.025, .017, .012), iris=(.07, .038, .016), moustache=1, turn=-15, tilt=1),
         "informant": dict(seed=9, jaw=1.0, thin=.55, nose=.90, brow=.85, skin=(.36, .195, .115), stubble=.12, brows=(.012, .010, .010), iris=(.030, .016, .009), moustache=0, turn=10, tilt=0)}

SCARVES = {"green_beret": (.20, .185, .115), "informant": (.21, .035, .022)}


def noise(rng, a, b, size):
    """Smooth random values between -1 and 1 at the given coordinates, with details of this size."""
    grid = rng.uniform(-1, 1, (256, 256))
    a, b = np.asarray(a) / size + 100, np.asarray(b) / size + 100
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    f, g = a - i, b - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    at = lambda p, q: grid[p % 256, q % 256]
    return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g


def bell(x, z, cx, cz, sx, sz):
    return np.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)


def face(o):
    """The head without hair or ears, as a grid of points around an upright axis."""
    rng = np.random.default_rng(o["seed"])
    n, m = 420, 420
    # Most points go to the front of the face.
    t = np.linspace(-1, 1, n)
    angle = np.pi * (.55 * t + .45 * t ** 3)
    heights = np.linspace(-12.2, 11.4, m)
    A, H = np.meshgrid(angle, heights)
    j = o["jaw"]
    keys = np.array([(-12.2, .6, 3.2, 2), (-11.6, 2.3 * j, 6.2, 4), (-10.6, 3.9 * j, 7.9, 5), (-8.6, 5.35 * j, 8.4, 6.5), (-6, 6.5 * j ** .6, 8.75, 8), (-3, 7.15, 8.95, 9), (0, 7.45, 8.95, 9.6), (2.5, 7.55, 9.35, 9.9), (5.5, 7.35, 9.05, 9.8), (8.5, 6.0, 7.2, 8.2), (10.6, 3.4, 4.0, 4.8), (11.4, .5, .5, .6)])
    from_keys = lambda c: np.interp(H, np.linspace(-12.2, 11.4, 200), np.convolve(np.pad(np.interp(np.linspace(-12.2, 11.4, 200), keys[:, 0], keys[:, c]), 7, mode="edge"), np.hanning(15) / np.hanning(15).sum(), "valid"))
    wide, front, back = from_keys(1), from_keys(2), from_keys(3)
    s, c = np.sin(A), np.cos(A)          # an angle of zero looks forward
    deep = np.where(c > 0, front, back)
    p = 2.35
    r = (np.abs(s / wide) ** p + np.abs(c / deep) ** p) ** (-1 / p)
    x, y, z = r * s, -r * c, H.copy()
    ahead = np.clip(c, 0, 1) ** .5
    ax = np.abs(x)
    push = np.zeros_like(x)
    k = o["nose"]
    along = np.clip((.9 - z) / 5.4, 0, 1)                      # from the root of the nose to its tip
    bridge = (.35 + 2.1 * along ** 1.25) * k * np.where(z > .9, np.exp(-((z - .9) / 1.2) ** 2), 1) * np.clip((z + 5.25) / .75, 0, 1) ** .7
    push += bridge * np.exp(-(ax / (.62 + .42 * along)) ** 2.4)
    push += .75 * k * bell(ax, z, 1.22, -4.25, .62, .62)       # wings of the nose
    push -= .35 * bell(ax, z, .55, -5.0, .38, .25)
    push -= (1.05 + .25 * o["thin"]) * bell(ax, z, 2.9, .15, 1.45, 1.0)             # eye sockets
    push += .42 * bell(ax, z, 3.1, -.02, 1.15, .62)            # the eyeball under the lids
    push += .62 * o["brow"] * bell(ax, z, 2.7, 1.75, 2.3, .62) # brow ridge
    push -= .28 * bell(x, z, 0, 1.7, .7, .7)
    push += (.42 + .3 * o["thin"]) * bell(ax, z, 5.2, -2.1, 1.5, 1.2)                 # cheekbones
    push -= (.15 + .75 * o["thin"]) * bell(ax, z, 4.6, -5.6, 1.4, 1.9)              # hollow cheeks
    fold = 1.75 + (-4.6 - z) * .42
    push -= .26 * np.exp(-((ax - fold) / .32) ** 2) * np.clip((z + 8.2) / 1.5, 0, 1) * np.clip((-4.2 - z) / .8, 0, 1)
    lip = np.clip(1 - (ax / 2.75) ** 2, 0, 1)
    push += .42 * lip * np.exp(-((z + 6.55) / .42) ** 2) + .55 * lip * np.exp(-((z + 7.55) / .48) ** 2) - .30 * lip ** .5 * np.exp(-((z + 7.02) / .16) ** 2)
    push -= .16 * bell(x, z, 0, -5.7, .32, .6)
    push -= .32 * bell(x, z, 0, -8.55, 1.9, .5)
    push += .62 * bell(x, z, 0, -10.0, 1.75, 1.0)              # chin
    push += .30 * j * bell(ax, z, 5.3, -8.2, 1.0, 1.4)
    for h, q in ((3.6, .05), (4.5, .06), (5.3, .045)):         # lines on the forehead
        push -= q * np.exp(-((z - h - .12 * np.cos(x * .9)) / .10) ** 2) * np.exp(-(x / 3.6) ** 4)
    push -= .10 * np.exp(-((z + 1.55 + (ax - 3) ** 2 * .06) / .14) ** 2) * bell(ax, 0, 2.7, 0, 1.3, 1)
    push += .025 * noise(rng, x, z, .35) + .012 * noise(rng, x, z, .14)
    y -= push * ahead
    x += np.sign(x) * push * (1 - ahead) * .3

    # Colours.
    base = np.array(o["skin"])[None, None]
    col = np.repeat(np.repeat(base, m, 0), n, 1) * (1 + .07 * noise(rng, x, z, 1.3) + .05 * noise(rng, x, z, .3))[..., None]
    red = .9 * bell(ax, z, 4.3, -3.0, 1.7, 1.3) + 1.0 * bell(x, z, 0, -4.1, 1.1, .8) + .4 * bell(x, z, 0, -10, 1.5, 1)
    col *= 1 + red[..., None] * np.array([.10, -.16, -.16])
    dim = lambda amount: (1 - np.clip(amount, 0, .97))[..., None]
    col *= dim(.38 * bell(ax, z, 2.7, .35, 1.6, .9)) * dim(.20 * bell(ax, z, 2.9, -1.1, 1.4, .5)) * dim(.75 * bell(ax, z, .58, -4.98, .36, .20))
    beard = np.clip((-4.7 - z - .10 * (ax - 3) ** 2 * (ax < 3)) / 1.6, 0, 1) * np.clip((z + 13) / 2, 0, 1) + np.clip((ax - 6.0) / .8, 0, 1) * np.clip((1 - z) / 2, 0, 1) * (z > -6)
    beard = np.clip(beard, 0, 1) * (1 - .8 * bell(x, z, 0, -6.3, 2.0, 1.0) * 0) * o["stubble"] * (.72 + .28 * noise(rng, x, z, .09)) * (1 - np.clip(lip * np.exp(-((z + 7.05) / .85) ** 4) * 1.3, 0, 1))
    col = col * (1 - .62 * beard[..., None]) + np.array([.035, .030, .028]) * (.55 * beard)[..., None]
    lips = np.clip(lip * 1.6, 0, 1) * np.exp(-((z + 7.05 + .10 * (ax < .9) * np.cos(ax * 3.4)) / .80) ** 6)
    col = col * (1 - .75 * lips[..., None]) + np.array([.30, .115, .095]) * (.75 * lips)[..., None]
    col *= dim(.8 * np.exp(-((z + 7.02 + .05 * np.cos(x * 1.4)) / .10) ** 2) * (lip > .02))
    # Eyebrows of single hairs.
    b = (ax - 2.9) / 2.05
    brow_z = 1.72 + .30 * (1 - b ** 2) - .22 * (b < 0) * -b - .28 * np.clip(b, 0, 1) ** 2
    hairs = np.clip(1.15 - np.abs((z - brow_z) / (.36 - .13 * b)) ** 2 - np.abs(b) ** 6 + .55 * noise(rng, x * 1.0 + z * 1.6, z * .4, .12), 0, 1)
    col = col * (1 - .93 * hairs[..., None]) + np.array(o["brows"]) * (.93 * hairs)[..., None]
    if o["moustache"]:
        mz = -5.78 - .10 * ax
        w = np.clip(1.35 - np.abs((z - mz) / .27) ** 2.5 - (ax / 2.25) ** 8 + .3 * noise(rng, x * 1.4 - z, z * .3, .11), 0, 1) * (1 - .8 * np.exp(-(ax / .20) ** 2))
        col = col * (1 - .92 * w[..., None]) + np.array(o["brows"]) * (.92 * w)[..., None]
    # Painted eyes: an almond with a shaded white, an iris, a pupil and a spark of light.
    for side in (-1, 1):
        ex, ez = (x - side * 3.05), z - .02
        inner = -side * ex                                       # positive towards the nose
        q = np.clip(1 - (ex / 1.42) ** 2, 0, 1)
        up, down = .50 * q ** .75 - .10 * inner * .5, -.36 * q ** .85 - .04 * inner
        soft = .055
        inside = np.clip((up - ez) / soft, 0, 1) * np.clip((ez - down) / soft, 0, 1) * (np.abs(ex) < 1.42)
        look = ex + .10 * o["turn"] / 15
        d = np.hypot(look, ez - .06)
        white = np.array([.42, .38, .34]) * (.55 + .45 * np.clip((up - ez) / .42, 0, 1) * np.clip(1.25 - np.abs(ex) / 1.42, .3, 1))[..., None]
        ring = np.clip((.60 - d) / .05, 0, 1)[..., None]
        iris = np.array(o["iris"]) * (.55 + 1.1 * np.clip((d - .18) / .3, 0, 1) * np.clip((.62 - d) / .10, .25, 1))[..., None]
        eye = white * (1 - ring) + iris * ring
        eye *= (1 - np.clip((.27 - d) / .04, 0, 1) * .97)[..., None]
        eye += (np.clip((.12 - np.hypot(look + .20, ez - .26)) / .04, 0, 1) * .9)[..., None]
        col = col * (1 - inside[..., None]) + eye * inside[..., None]
        lash = np.exp(-((ez - up - .02) / .075) ** 2) * (np.abs(ex) < 1.5) * np.clip(q * 3 + .3, 0, 1)
        crease = np.exp(-((ez - up - .30) / .07) ** 2) * (np.abs(ex) < 1.4) * q
        rim = np.exp(-((ez - down + .02) / .06) ** 2) * (np.abs(ex) < 1.35) * q
        col *= dim(.93 * lash) * dim(.45 * crease) * dim(.42 * rim)
    # Cropped hair at the sides and back.
    line = np.where(ax > 5.2, -1.0 + (7.4 - ax) * 2.2, 6.2)
    edge = np.where(c > .1, np.clip((z - line) / .5 + .6 * noise(rng, x * 2 + y * 2, z, .14), 0, 1) * np.clip((ax - 5.9) / .5, 0, 1), np.clip((z + 6.5) / 1.0, 0, 1))
    top = np.clip((z - 6.3) / .6, 0, 1)
    hair = np.clip(np.maximum(edge, top), 0, 1)
    strands = (.8 + .5 * noise(rng, (x + y) * 1.0, z * .25, .10))
    col = col * (1 - .95 * hair[..., None]) + np.array(o["brows"]) * (strands * .95 * hair)[..., None] * 1.3
    y += np.sign(y) * hair * .15
    x += np.sign(x) * hair * .22

    points = np.stack([x, y, z], -1).reshape(-1, 3) / 100 + np.array(EYES)
    index = np.arange(n * m).reshape(m, n)
    quads = np.stack([index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new("face")
    mesh.from_pydata(points.tolist(), [], quads.tolist())
    layer = mesh.color_attributes.new("colour", "FLOAT_COLOR", "POINT")
    layer.data.foreach_set("color", np.concatenate([np.clip(col, 0, 1), np.ones(col.shape[:2] + (1,))], -1).astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", [True] * len(quads))
    head = bpy.data.objects.new("face", mesh)
    bpy.context.scene.collection.objects.link(head)
    material = bpy.data.materials.new("face")
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = nodes["Principled BSDF"]
    paint = nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "colour"
    links.new(paint.outputs[0], surface.inputs["Base Color"])
    surface.inputs["Roughness"].default_value = .56
    surface.inputs["Subsurface Weight"].default_value = .10
    surface.inputs["Subsurface Radius"].default_value = (.010, .004, .002)
    mesh.materials.append(material)
    return head


def surface(name, colour, points, closed, roughness=.85):
    """A smooth sheet through rows of points, with some thickness."""
    points = np.asarray(points, float)
    m, n = points.shape[:2]
    index = np.arange(n * m).reshape(m, n)
    if closed:
        index = np.concatenate([index, index[:, :1]], 1)
    quads = np.stack([index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.reshape(-1, 3).tolist(), [], quads.tolist())
    mesh.polygons.foreach_set("use_smooth", [True] * len(quads))
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Roughness"].default_value = roughness
    mesh.materials.append(material)
    return o, material


def neck_and_collar(name, o):
    rng = np.random.default_rng(o["seed"] + 20)
    a = np.linspace(-math.pi, math.pi, 160, endpoint=False)       # zero looks forward
    rows = []
    for z in np.linspace(1.43, 1.605, 30):
        r = .0565 + .010 * ((1.50 - z) / .07 if z < 1.50 else 0) + .0035 * np.exp(-((np.abs(a) - .75 + (z - 1.5) * 4) / .22) ** 2) + .003 * np.exp(-(a / .18) ** 2) * math.exp(-((z - 1.545) / .012) ** 2)
        rows.append(np.stack([np.sin(a) * r, .012 - np.cos(a) * r * 1.04, np.full_like(a, z)], -1))
    surface("neck", [v * .80 for v in o["skin"]], rows, True, .55)
    if name in SCARVES:            # wound around the neck
        rows = []
        for t in np.linspace(0, math.tau, 70, endpoint=False):
            fold = 1 + .10 * noise(rng, np.cos(a) * 2 + t * 1.8, np.sin(a) * 2 + 7, .55) + .05 * np.sin(5 * t + 2.0 * np.sin(a) + 1.5 * a / math.pi)
            r = .072 + .022 * np.cos(t) * fold
            rows.append(np.stack([np.sin(a) * r * 1.02, .010 - np.cos(a) * r * 1.06, 1.502 + .034 * np.sin(t) * fold - .016 * np.cos(a)], -1))
        _, m = surface("scarf", SCARVES[name], rows + rows[:1], True)
        cloth(m, 700, .7)
        return
    # A shirt with its collar turned down, a tie, and the lapels of a coat.
    front = np.linspace(-math.pi + .16, math.pi - .16, 120) + math.pi       # open at the throat
    ring = lambda r, z, dip: np.stack([np.sin(front) * r, .012 - np.cos(front) * r * 1.05, z - dip * np.exp(-((np.abs(front - math.pi) - math.pi) / .55) ** 2)], -1)
    _, m = surface("shirt collar", (.55, .53, .48), [ring(.0615, 1.530, .012), ring(.0640, 1.545, .012), ring(.0670, 1.546, .012), ring(.0740, 1.528, .020), ring(.0800, 1.506, .034)], False)
    cloth(m, 900, .25)
    for side in (-1, 1):
        _, m = surface("shirt", (.52, .50, .45), [[(0, -.050 - .070 * k ** .5, 1.512 - .17 * k), (side * .040, -.040 - .070 * k ** .5, 1.512 - .17 * k), (side * .085, -.010 - .085 * k ** .5, 1.505 - .17 * k)] for k in np.linspace(0, 1, 6)], False)
        lapel = []
        for k in np.linspace(0, 1, 14):
            z = 1.545 - .215 * k
            inner, outer = .070 - .062 * k ** .9, .098 + .030 * math.sin(math.pi * min(k * 1.25, 1)) - .055 * k
            lapel.append([(side * (inner + (outer - inner) * t), .030 - .182 * k ** .5 - .030 * math.sin(math.pi * t) * (.4 + k) + .020 * t, z - .010 * t) for t in np.linspace(0, 1, 9)])
        o_, m = surface("lapel", (.115, .082, .052), lapel, False)
        o_.modifiers.new("thick", "SOLIDIFY").thickness = .006
        cloth(m, 600, .6)
    tie = []
    for z, w, y in ((1.517, .015, -.080), (1.512, .019, -.094), (1.490, .013, -.100), (1.482, .012, -.100), (1.45, .018, -.110), (1.36, .026, -.136)):
        tie.append([(w * t, y - .008 * (1 - t * t), z) for t in np.linspace(-1, 1, 9)])
    _, m = surface("tie", (.135, .030, .026), tie, False, .6)
    cloth(m, 500, .4)


def cloth(material, size, depth):
    """Gives a plain material the grain of wool or canvas, and uneven colour."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = nodes["Principled BSDF"]
    where = nodes.new("ShaderNodeTexCoord")
    fine, broad, bump, mix = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump"), nodes.new("ShaderNodeMix")
    fine.inputs["Scale"].default_value, broad.inputs["Scale"].default_value = size, 14
    broad.inputs["Detail"].default_value = 6
    for n in (fine, broad):
        links.new(where.outputs["Object"], n.inputs["Vector"])
    links.new(fine.outputs[0], bump.inputs["Height"])
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = depth, .002
    links.new(bump.outputs[0], surface.inputs["Normal"])
    mix.data_type = "RGBA"
    c = surface.inputs["Base Color"].default_value[:]
    mix.inputs[6].default_value, mix.inputs[7].default_value = [v * .45 for v in c[:3]] + [1], [v * 1.15 for v in c[:3]] + [1]
    links.new(broad.outputs[0], mix.inputs[0])
    links.new(mix.outputs[2], surface.inputs["Base Color"])


def render(name, o, folder):
    armature, _ = build.build(name)
    armature.data.pose_position = "REST"
    if name == "spy":
        bpy.data.objects["Helmet"].hide_render = True
    body = bpy.data.objects["Body"]
    names = [m.name for m in body.data.materials]
    import bmesh
    b = bmesh.new()
    b.from_mesh(body.data)
    gone = [f for f in b.faces if names[f.material_index] in ("skin", "hair", "eyes", "mouth") and abs(f.calc_center_median().x) < .1 and f.calc_center_median().z > 1.555 and (abs(f.calc_center_median().x) < .070 or f.calc_center_median().z > 1.70 or f.calc_center_median().y > .035)
            or names[f.material_index] in ("shirt", "tie") or names[f.material_index] == "skin" and 1.44 < f.calc_center_median().z < 1.6 and abs(f.calc_center_median().x) < .07]
    bmesh.ops.delete(b, geom=gone, context="FACES")
    b.to_mesh(body.data)
    for m in bpy.data.materials:
        if m.name in ("skin",):
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*[v * .92 for v in o["skin"]], 1)
        elif m.name not in ("eyes", "mouth", "metal"):
            paint = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            paint.default_value = (*[v * (.42 if m.name == "beret" else .60) for v in paint.default_value[:3]], 1)
            cloth(m, 900 if m.name in ("beret", "cap") else 600, .5)
    scene = bpy.context.scene
    for p in bpy.data.objects:
        if p.type == "MESH":
            s = p.modifiers.new("smooth", "SUBSURF")
            s.render_levels = 3
            p.data.polygons.foreach_set("use_smooth", [True] * len(p.data.polygons))
    face(o)
    neck_and_collar(name, o)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.data.lens = 138
    t = math.radians(o["turn"])
    target = V((0, -.01, 1.668))
    camera.location = target + V((math.sin(t) * 1.42, -math.cos(t) * 1.42, .04))
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    for place, power, size, colour in (((-1.45, -1.05, 2.2), 32, .6, (1, .93, .82)), ((1.3, .5, 2.1), 42, .5, (.72, .85, 1)), ((.9, -1.6, 1.5), 7, 1.2, (.85, .92, 1)), ((-1.2, .9, 1.9), 16, .5, (1, .85, .7))):
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size, light.color = power, size, colour
        l = bpy.data.objects.new("light", light)
        l.location = place
        l.rotation_euler = (target - V(place)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(l)
    wall = bpy.data.materials.new("wall")
    wall.use_nodes = True
    wall.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.055, .062, .050, 1)
    cloth(wall, 9, .8)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 1.1, 1.6), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(wall)
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 96, True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .35
    scene.render.resolution_x, scene.render.resolution_y = 288, 324
    scene.render.filepath = os.path.join(folder, f"portrait_{name}.png")
    bpy.ops.render.render(write_still=True)


arguments = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name, look in FACES.items():
    if arguments[1:] and name not in arguments[1:]:
        continue
    render(name, look, arguments[0] if arguments else os.path.join(ROOT, "assets", "ui"))
