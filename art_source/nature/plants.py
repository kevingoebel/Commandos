"""Grows trees, bushes and grass from a seed and a few numbers. The leaves are twigs from twigs.py
on flat cards. Every card is lit as a part of the round shape it belongs to, and is darker the
deeper it lies inside the plant, which gives a crown its volume.

Vertex colours hold that shade; the materials in Godot add the variation between plants."""
import math, os, sys
from mathutils import Matrix, Vector as V

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "props"))
from kit import Prop, Z

GOLDEN = math.pi * (3 - math.sqrt(5))
clamp = lambda v, a=0.0, b=1.0: min(max(v, a), b)


def around(angle, up=0.0):
    return V((math.cos(angle) * math.cos(up), math.sin(angle) * math.cos(up), math.sin(up)))


def twig(b, material, root, grow, face, size, normal, dark, light, wide=1.0):
    """A card with one of the four twigs of a picture, growing from its lower edge."""
    grow = V(grow).normalized()
    face = V(face) - grow * grow.dot(face)
    if face.length < 1e-4:
        face = grow.orthogonal()
    face.normalize()
    side = grow.cross(face) * size * wide / 2
    top, u, v = grow * size, b.rng.randint(0, 1) / 2, b.rng.randint(0, 1) / 2
    if b.rng.random() < .5:
        side = -side
    grey = lambda value: (value, value, value)
    # The middle is bent, so a card is never seen as a line.
    bend = face * size * .10
    n = V(normal).normalized()
    rows = [(root, 0.0, dark), (root + top * .5 + bend, .5, (dark + light) / 2), (root + top - bend * .6, 1.0, light)]
    for (p, a, c), (q, e, d) in zip(rows, rows[1:]):
        b.poly([p - side, p + side, q + side, q - side], material, [(u, v + a / 2), (u + .5, v + a / 2), (u + .5, v + e / 2), (u, v + e / 2)], [n] * 4, True, [grey(c), grey(c), grey(d), grey(d)])


def limb(b, material, start, way, length, thick, thin, sides, rise=.12, wobble=.06, parts=4):
    """A branch that bends upwards. Returns its points."""
    points, p, d = [V(start)], V(start), V(way).normalized()
    for i in range(parts):
        d = (d + Z * rise / parts + V([b.rng.uniform(-wobble, wobble) for _ in range(3)])).normalized()
        p = p + d * length / parts
        points.append(p)
    b.tube(material, points, [thick + (thin - thick) * (i / parts) ** .8 for i in range(parts + 1)], sides, False)
    return points


def puff(b, material, centre, radius, count, size, middle, reach, flat=.7, hang=.0, shade=(.42, 1.0)):
    """A rounded clump of twigs around the end of a branch."""
    for i in range(count):
        # Even over the ball, with fewer below, where nobody looks.
        z = 1 - 1.62 * (i + .5) / count
        a = i * GOLDEN + b.rng.uniform(-.4, .4)
        d = V((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
        out = V((d.x, d.y, d.z * flat))
        root = centre + out * radius * b.rng.uniform(.10, .55)
        # Twigs on top lean outwards, so their leaves face the sky and not the sides.
        grow = V((d.x, d.y, 0)) * (.6 + .5 * max(d.z, 0)) + around(b.rng.uniform(0, math.tau)) * .45 + Z * (d.z * .35 + .10 - hang)
        face = Z * .9 + d * .6 + V([b.rng.uniform(-.45, .45) for _ in range(3)])
        length = size * b.rng.uniform(.75, 1.15)
        tip = root + grow.normalized() * length
        normal = d * .75 + (tip - middle) / reach * .55 + Z * .35
        depth = clamp((tip - middle).length / reach)
        low, high = shade
        light = clamp(low + (high - low) * (.25 + .45 * depth ** 1.5 + .30 * (d.z * .5 + .5)) + b.rng.uniform(-.07, .07), .2, 1.0)
        twig(b, material, root, grow, face, length, normal, light * .58, light)


def broadleaf(seed, material="twigs_oak", bark="bark", high=9.0, trunk=.24, fork=.30, crown=(3.6, 2.9), limbs=8, clumps=3, cards=26, card=1.25, clump=1.25, lean=.3, hang=.0):
    """A leafy tree. crown: its half width and half height."""
    b = Prop(seed)
    r = b.rng
    wide, tall = crown
    middle = V((lean * .8, 0, high - tall))
    flare = [(-.15, 1.9), (.12, 1.35), (.5, 1.05), (high * fork, .82), (high * .55, .55), (high * .82, .16)]
    stem = [V((lean * (max(z, 0) / high) ** 1.5 + math.sin(z * 1.1 + seed) * .10 * (z > .3), math.cos(z * .9 + seed) * .08 * (z > .3), z)) for z, _ in flare]
    b.tint = (.80, .80, .80)
    b.tube(bark, stem, [trunk * k for _, k in flare], 10, False)
    if bark == "bark_birch":    # dark scars
        for i in range(26):
            z, a = r.uniform(.2, high * .6), r.uniform(0, math.tau)
            k = next(j for j in range(1, len(flare)) if flare[j][0] >= z)
            t = (z - flare[k - 1][0]) / (flare[k][0] - flare[k - 1][0])
            thick = trunk * (flare[k - 1][1] * (1 - t) + flare[k][1] * t)
            b.tint = (.10, .09, .08)
            b.box(bark, stem[k - 1].lerp(stem[k], t) + around(a) * thick * .95, (thick * .22, thick * r.uniform(.5, 1.3), r.uniform(.03, .10)), Matrix.Rotation(a, 3, "Z"))
    for i in range(4):          # roots
        a = i * math.tau / 4 + r.uniform(-.4, .4)
        b.tube(bark, [V((0, 0, .42)) + around(a) * trunk * .7, around(a) * trunk * 2.0 + Z * .06, around(a) * trunk * 3.4 - Z * .10], [trunk * .55, trunk * .38, trunk * .10], 6, False)
    tips = [(stem[-1] + Z * tall * .10, 1.0)]
    for i in range(limbs):
        t = (i + .5) / limbs
        z = high * (fork + (.80 - fork) * t)
        k = next(j for j in range(1, len(flare)) if flare[j][0] >= z)
        start = stem[k - 1].lerp(stem[k], (z - flare[k - 1][0]) / (flare[k][0] - flare[k - 1][0]))
        a = i * GOLDEN + seed + r.uniform(-.25, .25)
        # Up to the outline of the crown.
        level = clamp((middle.z - tall * .55 + t * tall * 1.35 - middle.z) / tall, -.8, .9)
        goal = middle + V((math.cos(a), math.sin(a), 0)) * wide * math.sqrt(1 - level * level) * r.uniform(.68, .86) + Z * level * tall * .8
        way = goal - start
        thick = trunk * (.42 - .20 * t)
        points = limb(b, bark, start, way - Z * .12 * way.length, way.length, thick, thick * .22, 6, .5)
        tips.append((points[-1], r.uniform(.85, 1.1)))
        for j in range(clumps - 1):
            p = points[2 + j % 2]
            side = Matrix.Rotation((1 if j % 2 else -1) * r.uniform(.6, 1.0), 3, "Z") @ (way.normalized())
            q = limb(b, bark, p, side + Z * r.uniform(-.1, .4), way.length * r.uniform(.30, .45), thick * .45, thick * .12, 5, .3, parts=2)
            tips.append((q[-1], r.uniform(.70, .95)))
    b.tint = (1.0, 1.0, 1.0)
    for p, k in tips:
        puff(b, material, p, clump * k, int(cards * k), card, middle, max(wide, tall) * 1.15, hang=hang)
    return b


def conifer(seed, material="twigs_fir", bark="bark", high=10.0, wide=2.3, trunk=.17, bare=.09, step=.46, droop=.22, ragged=.15):
    """A fir: whorls of branches that get shorter towards the top."""
    b = Prop(seed)
    r = b.rng
    b.tint = (.7, .7, .7)
    b.tube(bark, [V((0, 0, -.15)), V((0, 0, .15)), V((.03, .02, high * .5)), V((0, 0, high * .97))], [trunk * 1.7, trunk * 1.1, trunk * .6, trunk * .08], 8, False)
    b.tint = (1.0, 1.0, 1.0)
    z, turn = high * bare, seed
    while z < high * .97:
        t = (z / high - bare) / (1 - bare)
        length = wide * (1 - t) ** .82 * (.90 + .10 * math.sin(z * 2.3 + seed)) + .20
        count = 6 if t > .85 else 10 if t > .55 else 14
        for i in range(count):
            a = turn + math.tau * i / count + r.uniform(-.18, .18)
            reach = length * r.uniform(1 - ragged, 1 + ragged * .5)
            out = around(a)
            fall = droop * (1.2 - t * 1.6) + r.uniform(-.06, .06)
            # Short branches are one card. Long ones have a second further in, a little higher.
            for part, (near, size) in enumerate(((.05, 1.0), (.0, .62))[:2 if reach > .9 else 1]):
                root = V((0, 0, z + part * .16)) + out * reach * near
                grow = Matrix.Rotation(part * r.uniform(-.5, .5), 3, "Z") @ out - Z * fall
                face = Z + out.cross(Z) * r.uniform(-.35, .35)
                shade = clamp(.62 + .38 * t + r.uniform(-.10, .06) - part * .05, .3, 1)
                normal = out * .8 + Z * .75
                twig(b, material, root, grow, face, reach * size, normal, shade * .38, shade, (.62 if part else .56) if reach > 1.1 else .85)
        turn += 2.4
        z += step * (1.0 - .45 * t)
    for i in range(3):          # the leader
        twig(b, material, V((0, 0, high * .93)), Z, around(i * 1.05), high * .11, Z + around(i * 2.1), .6, 1.0, .5)
    return b


def bush(seed, material="twigs_hazel", size=(1.3, 1.1, 1.35), clumps=9, cards=16, card=.80, clump=.55, stems=6, upright=.0, shade=(.40, 1.0), skirt=16):
    """A bush of several clumps. size: half width, half depth and height in metres."""
    b = Prop(seed)
    r = b.rng
    wide, deep, high = size
    middle = V((0, 0, high * .35))
    centres = [V((r.uniform(-.1, .1), r.uniform(-.1, .1), high - clump * .85))]
    for i in range(clumps - 1):
        a = i * GOLDEN + seed
        ring = .92 if i % 3 else .55
        up = (.25 if i % 3 else .62) + r.uniform(-.06, .10)
        centres.append(V((math.cos(a) * (wide - clump * .7) * ring, math.sin(a) * (deep - clump * .7) * ring, (high - clump) * up + clump * .25)))
    b.tint = (.7, .7, .7)
    for i in range(stems):
        goal = centres[i % len(centres)]
        b.tube("bark", [V((r.uniform(-.12, .12), r.uniform(-.12, .12), -.1)), goal * .5 + Z * .1, goal], [.035, .025, .008], 5, False)
    b.tint = (1.0, 1.0, 1.0)
    for c in centres:
        puff(b, material, c, clump * r.uniform(.85, 1.15), cards, card, middle, max(wide, high), .85, -upright, shade)
    # Twigs that hang to the ground all around.
    for i in range(skirt):
        a = math.tau * i / skirt + r.uniform(-.15, .15)
        out = around(a)
        root = V((out.x * wide * .52, out.y * deep * .52, high * r.uniform(.10, .26)))
        light = r.uniform(.55, .75)
        twig(b, material, root, out + Z * r.uniform(-.12, .25), Z + out * .8, card * r.uniform(.85, 1.1), out + Z * .5, light * .5, light)
    return b


def vine(seed=71, material="twigs_hazel"):
    """One metre of a climbing plant, repeated upwards. Grows on the plane y = 0.06."""
    b = Prop(seed)
    r = b.rng
    b.tint = (.6, .6, .6)
    for x in (-.35, .05, .4):
        b.tube("bark", [(x, .04, 0), (x + .05, .03, .35), (x - .05, .03, .7), (x, .04, 1.0)], .018, 5, False)
    b.tint = (1.0, 1.0, 1.0)
    for i in range(34):
        root = V((r.uniform(-.46, .46), .05, (i + r.random()) / 34))
        light = r.uniform(.55, 1.0)
        twig(b, material, root, V((r.uniform(-.8, .8), -.25, r.uniform(-.7, .5))), V((0, -1, .35)), r.uniform(.30, .44), V((r.uniform(-.4, .4), -1, .4)), light * .55, light)
    return b


def blade(b, root, out, length, width, bend, low, high, own=1.0, material="blades"):
    """One bent blade. low and high: its colour at the root and the tip. own: see blades.gdshader."""
    side = V((-out.y, out.x, 0)) * width / 2
    middle, tip = root + out * length * bend * .35 + Z * length * .55, root + out * length * bend + Z * length * (1 - bend * .35)
    half = tuple((x + y) / 2 for x, y in zip(low, high))
    low, half, high = (*low, own), (*half, own), (*high, own)
    b.poly([root - side, root + side, middle + side * .8, middle - side * .8], material, None, None, True, [low, low, half, half])
    b.poly([middle - side * .8, middle + side * .8, tip], material, None, None, True, [half, half, high])


GREY = lambda v: (v, v, v)


def grass(seed, count, spread, high, width=.026, bend=(.25, .8), tone=(.50, 1.45), dry=0.0):
    b = Prop(seed)
    r = b.rng
    for _ in range(count):
        out = around(r.uniform(0, math.tau))
        root = out * spread * math.sqrt(r.random()) + around(r.uniform(0, math.tau)) * .03 - Z * .02
        light = r.uniform(.85, 1.15)
        tip = (tone[1] * light * (1.25 if r.random() < dry else 1), tone[1] * light, tone[1] * light * (.8 if r.random() < dry else 1))
        blade(b, root, out, high * r.uniform(.55, 1.1), width * r.uniform(.8, 1.2), r.uniform(*bend), GREY(tone[0]), tip)
    return b


def flowers(seed, colour, heart, stems=5, high=.32, size=.045, spread=.22, petals=6):
    """A few flowers with grass around their feet."""
    b = grass(seed, 9, spread, high * .7)
    r = b.rng
    for _ in range(stems):
        out = around(r.uniform(0, math.tau))
        root = out * spread * r.random()
        top = root + out * high * .2 + Z * high * r.uniform(.75, 1.1)
        blade(b, root, out, (top - root).length, .012, .2, GREY(.6), GREY(1.0))
        lean = (Z + out * .4).normalized()
        a = lean.orthogonal().normalized()
        c = lean.cross(a)
        for i in range(petals):
            t, w = math.tau * i / petals, math.tau / petals * .46
            way = lambda angle, reach: top + (a * math.cos(angle) + c * math.sin(angle)) * reach
            shade = tuple(v * r.uniform(.85, 1.05) for v in colour)
            b.poly([top, way(t - w, size * .8), way(t, size), way(t + w, size * .8)], "blades", None, None, True, [(*heart, 0.0)] + [(*shade, 0.0)] * 3)
    return b


def weed(seed, leaves=9, size=.30, wide=.10):
    """A flat rosette of broad leaves."""
    b = Prop(seed)
    r = b.rng
    for i in range(leaves):
        out = around(i * GOLDEN + r.uniform(-.2, .2))
        blade(b, out * .02, out, size * r.uniform(.7, 1.1), wide * r.uniform(.8, 1.1), r.uniform(.9, 1.5), (.50, .62, .45), (1.0, 1.25, .85))
    return b


def pebbles(seed, count=6, spread=.35, size=(.03, .10)):
    """Stones that lie half in the ground."""
    b = Prop(seed)
    r = b.rng
    for _ in range(count):
        s = r.uniform(*size)
        c = around(r.uniform(0, math.tau)) * spread * math.sqrt(r.random())
        b.tint = GREY(r.uniform(.75, 1.15))
        wide = [r.uniform(.8, 1.2) for _ in range(6)]
        ring = lambda k, z: [c + around(math.tau * i / 6) * s * wide[i] * k + Z * z * s for i in range(6)]
        rows = [ring(1.0, -.2), ring(.92, .35), ring(.45, .62)]
        for low, high in zip(rows, rows[1:]):
            for i in range(6):
                b.poly([low[i], low[(i + 1) % 6], high[(i + 1) % 6], high[i]], "pebble")
        b.poly(rows[-1], "pebble")
    return b


# Name: how it is made. The numbers and the seed are all that is needed to make it again.
TREES = {
    "tree_oak_01": lambda: broadleaf(11),
    "tree_birch_01": lambda: broadleaf(21, "twigs_birch", "bark_birch", high=10.0, trunk=.15, fork=.28, crown=(2.2, 3.7), limbs=11, clumps=2, cards=20, card=1.05, clump=.95, lean=.5, hang=.35),
    "tree_fir_01": lambda: conifer(31),
}
BUSHES = {
    "bush_hazel_01": lambda: bush(41),
    "bush_hawthorn_01": lambda: bush(42, "twigs_hawthorn", (1.15, 1.0, 1.45), 9, 17, .66, .52),
    "bush_privet_01": lambda: bush(43, "twigs_privet", (1.0, .85, 1.25), 9, 18, .58, .45),
    "bush_privet_low_01": lambda: bush(44, "twigs_privet", (.62, .52, .55), 6, 13, .40, .27, 3),
    "vine_01": vine,
    "bush_broom_01": lambda: bush(45, "twigs_broom", (.70, .65, .80), 7, 13, .55, .28, 4, .55),
}
GRASS = {
    "grass_turf_01": lambda: grass(61, 13, .26, .15, .024),
    "grass_turf_02": lambda: grass(62, 11, .24, .21, .024, (.3, .9)),
    "grass_tuft_01": lambda: grass(63, 18, .17, .40, .024, (.25, .75), (.42, 1.5)),
    "grass_tall_01": lambda: grass(64, 20, .20, .68, .022, (.15, .55), (.40, 1.65), .45),
    "flowers_daisy_01": lambda: flowers(65, (.80, .79, .72), (.72, .48, .05)),
    "flowers_poppy_01": lambda: flowers(66, (.62, .045, .025), (.03, .02, .02), 4, .38, .055, petals=4),
    "flowers_buttercup_01": lambda: flowers(67, (.72, .52, .04), (.55, .32, .02), 6, .27, .034, petals=5),
    "weed_dock_01": lambda: weed(68),
    "pebbles_01": lambda: pebbles(69),
    "pebbles_02": lambda: pebbles(70, 4, .28, (.06, .15)),
}
