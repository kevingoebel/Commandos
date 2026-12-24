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


def hedge(seed, length=4.0, high=1.5, wide=.9, material="twigs_privet", density=34, card=.36):
    """A clipped hedge along X: twigs all over a box with soft edges. density: twigs per square metre.
    Its ends are full, so pieces can stand alone or in a row."""
    b = Prop(seed)
    r = b.rng
    b.tint = (.6, .6, .6)
    for i in range(round(length / .5)):
        x = (i + .5) * .5 - length / 2
        b.tube("bark", [(x, 0, -.1), (x + r.uniform(-.1, .1), r.uniform(-.1, .1), high * .75)], [.03, .012], 5, False)
    # A dark core, so nobody looks through.
    b.tint = (.10, .13, .07)
    b.box("bark", (0, 0, high * .48), (length - .5, wide * .42, high * .74))
    b.tint = (1.0, 1.0, 1.0)
    half, deep = length / 2, wide / 2
    sides = ((V((0, -1, 0)), length, high), (V((0, 1, 0)), length, high), (V((0, 0, 1)), length, wide), (V((-1, 0, 0)), wide, high), (V((1, 0, 0)), wide, high))
    for n, across, up in sides:
        for i in range(round(across * up * density)):
            u, v = (i * .618034) % 1 - .5, (i + .5) / round(across * up * density)
            if n.z:
                p = V((u * across, (v - .5) * up, high))
            else:
                p = V((-n.y * u * across if n.y else n.x * half, n.x * u * across if n.x else n.y * deep, v * up))
            p += n * r.uniform(-.05, .05)
            # Rounded edges.
            q = V((p.x / half, p.y / deep, (p.z - high * .5) / (high * .5)))
            normal = (n + V((q.x ** 7 if abs(q.x) > .8 else 0, q.y ** 5, max(q.z, 0) ** 5)) * .7).normalized()
            light = clamp(.42 + .40 * p.z / high + .18 * n.z + r.uniform(-.10, .10), .25, 1)
            grow = (Z * (1 - n.z) * .8 + n * .35 + V((r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(-.3, .3)))).normalized()
            twig(b, material, p - n * card * .30 - grow * card * .45, grow, n + Z * .15, card * r.uniform(.85, 1.15), normal, light * .7, light)
    return b


def fern(seed, fronds=11, size=.85, material="twigs_fern"):
    """Fronds that rise from one root and bend outwards."""
    b = Prop(seed)
    r = b.rng
    for i in range(fronds):
        out = around(i * GOLDEN + r.uniform(-.2, .2))
        light = r.uniform(.7, 1.0)
        rise = r.uniform(.35, 1.1)
        twig(b, material, out * .05, out + Z * rise, Z * 1.2 - out * .3, size * r.uniform(.7, 1.1), out * .5 + Z, light * .45, light, .8)
    return b


def herb(seed, stems=7, high=.55, spread=.22, leaf=.13):
    """Upright stalks with pairs of leaves, like nettles."""
    b = Prop(seed)
    r = b.rng
    for _ in range(stems):
        out = around(r.uniform(0, math.tau))
        root, tall = out * spread * math.sqrt(r.random()), high * r.uniform(.6, 1.1)
        blade(b, root, out, tall, .016, .12, GREY(.4), GREY(.8))
        for i in range(5):
            t = .25 + .17 * i
            turn = around(i * 1.57 + r.uniform(-.2, .2))
            for s in (-1, 1):
                v = .55 + .5 * t
                blade(b, root + out * tall * .12 * t * .5 + Z * tall * t, turn * s, leaf * (1.15 - .6 * t), .055 * (1.2 - .5 * t), .9, (v * .55, v * .75, v * .5), (v, v * 1.2, v * .8))
    return b


def litter(seed, count=34, spread=.75, colours=((.23, .12, .045), (.32, .19, .07), (.17, .095, .045), (.36, .25, .09))):
    """Fallen leaves."""
    b = Prop(seed)
    r = b.rng
    for _ in range(count):
        c = around(r.uniform(0, math.tau)) * spread * math.sqrt(r.random()) + Z * r.uniform(.008, .03)
        a, size = around(r.uniform(0, math.tau)), r.uniform(.05, .09)
        side = V((-a.y, a.x, 0)) * size * .36 + Z * r.uniform(-.012, .012)
        v, colour = r.uniform(.75, 1.2), r.choice(colours)
        b.poly([c - a * size, c + side, c + a * size + Z * .012, c - side], "blades", None, None, False, [(*(k * v for k in colour), 0.0)] * 4)
    return b


def branches(seed, count=5, spread=.6):
    """Dead branches on the ground."""
    b = Prop(seed)
    r = b.rng
    for _ in range(count):
        v = r.uniform(.7, 1.3)
        b.tint = (v, v * .97, v * .92)
        c, a = around(r.uniform(0, math.tau)) * spread * r.random(), r.uniform(0, math.tau)
        long = r.uniform(.5, 1.1)
        points = limb(b, "bark", c - around(a) * long / 2 + Z * .03, around(a), long, r.uniform(.018, .032), .007, 5, 0, .10)
        limb(b, "bark", points[2], around(a + r.choice((-.8, .8))) + Z * .15, long * .4, .012, .004, 4, 0, .1, 2)
    return b


def stump(seed, thick=.30, high=.42):
    b = Prop(seed)
    r = b.rng
    b.tint = (.8, .8, .8)
    ring = lambda k, z, wave=0.0: [V((math.cos(a) * thick * k * (1 + wave * math.sin(a * 5 + seed)), math.sin(a) * thick * k * (1 + wave * math.sin(a * 5 + seed)), z + (.05 * math.cos(a + 1) if z > .2 else 0))) for a in [math.tau * i / 14 for i in range(15)]]
    rows = [ring(1.55, -.06, .22), ring(1.18, .10, .10), ring(1.0, high * .6, .04), ring(.97, high, .03)]
    b.grid("bark", rows, closed=True)
    b.tint = (1.35, 1.15, .85)
    top = rows[-1][:-1]
    b.poly(top, "wood", [((p.x) * .7, (p.y) * .7) for p in top])
    return b


def fallen(seed, length=4.2, thick=.24):
    """A fallen trunk with the stubs of its branches."""
    b = Prop(seed)
    r = b.rng
    b.tint = (.85, .85, .82)
    n = 7
    points = [V((-length / 2 + length * i / n, .10 * math.sin(i * .9 + seed), thick * (.80 - .25 * i / n) + .02 * math.sin(i * 2))) for i in range(n + 1)]
    radii = [thick * (1 - .45 * i / n) for i in range(n + 1)]
    b.tube("bark", points, radii, 11, False)
    b.tint = (1.35, 1.12, .82)
    for end, way, w in ((points[0], -1, radii[0]), (points[-1], 1, radii[-1])):
        ring = [end + V((0, math.cos(a) * w, math.sin(a) * w)) for a in [math.tau * i / 11 for i in range(11)]]
        b.poly(ring if way > 0 else ring[::-1], "wood", [(p.y * .7, p.z * .7) for p in (ring if way > 0 else ring[::-1])])
    b.tint = (.8, .8, .78)
    for i in range(6):
        k = 1 + i % (n - 1)
        a = r.uniform(.2, 2.9)
        limb(b, "bark", points[k], V((r.uniform(.3, .8), math.cos(a), math.sin(a))), r.uniform(.3, .9), radii[k] * .35, .02, 6, .1, .08, 3)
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


def reeds(seed, count=16, spread=.28, high=1.5):
    """Tall stalks for the edge of water."""
    return grass(seed, count, spread, high, .030, (.08, .35), (.38, 1.35), .3)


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


# Name: what makes it, and its numbers. They are all that is needed to make it again.
TREES = {
    "tree_oak_01": (broadleaf, dict(seed=11)),
    "tree_birch_01": (broadleaf, dict(seed=21, material="twigs_birch", bark="bark_birch", high=10.0, trunk=.15, fork=.28, crown=(2.2, 3.7), limbs=11, clumps=2, cards=20, card=1.05, clump=.95, lean=.5, hang=.35)),
    "tree_oak_02": (broadleaf, dict(seed=12, high=8.2, trunk=.34, fork=.26, crown=(4.4, 2.7), limbs=10, cards=25, clump=1.35)),
    "tree_beech_01": (broadleaf, dict(seed=14, material="twigs_beech", high=11.0, trunk=.27, fork=.27, crown=(3.4, 4.0), limbs=10, cards=26, card=1.30, clump=1.25, lean=.15)),
    "tree_birch_02": (broadleaf, dict(seed=24, material="twigs_birch", bark="bark_birch", high=8.4, trunk=.12, fork=.30, crown=(1.9, 3.0), limbs=9, clumps=2, cards=20, card=.98, clump=.85, lean=-.7, hang=.35)),
    "tree_poplar_01": (broadleaf, dict(seed=15, material="twigs_poplar", high=13.5, trunk=.22, fork=.12, crown=(1.35, 6.2), limbs=15, clumps=2, cards=17, card=1.15, clump=.85, lean=.1, hang=-.6)),
    "tree_apple_01": (broadleaf, dict(seed=16, material="twigs_apple", high=4.6, trunk=.15, fork=.30, crown=(2.2, 1.5), limbs=7, cards=19, card=.85, clump=.75, lean=.35)),
    "tree_young_01": (broadleaf, dict(seed=17, material="twigs_beech", high=4.4, trunk=.07, fork=.30, crown=(1.2, 1.5), limbs=6, clumps=2, cards=15, card=.75, clump=.55, lean=.2)),
    "tree_dead_01": (broadleaf, dict(seed=18, high=7.6, trunk=.22, fork=.32, crown=(2.8, 2.6), limbs=8, clumps=5, cards=0, lean=.4)),
    "tree_fir_01": (conifer, dict(seed=31)),
    "tree_fir_02": (conifer, dict(seed=32, high=12.0, wide=1.9, trunk=.18, bare=.14, droop=.32, ragged=.25)),
    "tree_fir_young_01": (conifer, dict(seed=33, high=3.6, wide=1.25, trunk=.06, bare=.05, step=.34, droop=.10)),
    "tree_pine_01": (broadleaf, dict(seed=34, material="twigs_pine", high=11.0, trunk=.22, fork=.52, crown=(2.7, 2.0), limbs=10, cards=38, card=.82, clump=.98, lean=.7)),
}
BUSHES = {
    "bush_hazel_01": (bush, dict(seed=41)),
    "bush_hawthorn_01": (bush, dict(seed=42, material="twigs_hawthorn", size=(1.15, 1.0, 1.45), cards=17, card=.66, clump=.52)),
    "bush_privet_01": (bush, dict(seed=43, material="twigs_privet", size=(1.0, .85, 1.25), cards=18, card=.58, clump=.45)),
    "bush_privet_low_01": (bush, dict(seed=44, material="twigs_privet", size=(.62, .52, .55), clumps=6, cards=13, card=.40, clump=.27, stems=3)),
    "bush_broom_01": (bush, dict(seed=45, material="twigs_broom", size=(.70, .65, .80), clumps=7, cards=13, card=.55, clump=.28, stems=4, upright=.55)),
    "bush_hazel_02": (bush, dict(seed=46, size=(1.05, 1.0, 1.7), clumps=9, card=.76, clump=.52)),
    "bush_bramble_01": (bush, dict(seed=47, material="twigs_bramble", size=(1.35, 1.05, .85), clumps=10, cards=14, card=.62, clump=.42, stems=5, skirt=22)),
    "bush_dry_01": (bush, dict(seed=48, material="twigs_dry", size=(.75, .70, .90), clumps=7, cards=12, card=.55, clump=.35, stems=7, upright=.25)),
    "hedge_2m": (hedge, dict(seed=51, length=2.0)),
    "hedge_4m": (hedge, dict(seed=52, length=4.0, density=25, card=.42)),
    "vine_01": (vine, dict(seed=71)),
}
GRASS = {
    "grass_turf_01": (grass, dict(seed=61, count=13, spread=.26, high=.15, width=.024)),
    "grass_turf_02": (grass, dict(seed=62, count=11, spread=.24, high=.21, width=.024, bend=(.3, .9))),
    "grass_tuft_01": (grass, dict(seed=63, count=18, spread=.17, high=.40, width=.024, bend=(.25, .75), tone=(.42, 1.5))),
    "grass_tall_01": (grass, dict(seed=64, count=20, spread=.20, high=.68, width=.022, bend=(.15, .55), tone=(.40, 1.65), dry=.45)),
}
PLANTS = {
    "flowers_daisy_01": (flowers, dict(seed=65, colour=(.80, .79, .72), heart=(.72, .48, .05))),
    "flowers_poppy_01": (flowers, dict(seed=66, colour=(.62, .045, .025), heart=(.03, .02, .02), stems=4, high=.38, size=.055, petals=4)),
    "flowers_buttercup_01": (flowers, dict(seed=67, colour=(.72, .52, .04), heart=(.55, .32, .02), stems=6, high=.27, size=.034, petals=5)),
    "flowers_cornflower_01": (flowers, dict(seed=72, colour=(.10, .16, .58), heart=(.10, .05, .25), stems=6, high=.42, size=.036, petals=8)),
    "fern_01": (fern, dict(seed=73)),
    "fern_02": (fern, dict(seed=74, fronds=8, size=.60)),
    "nettles_01": (herb, dict(seed=75)),
    "reeds_01": (reeds, dict(seed=76)),
    "weed_dock_01": (weed, dict(seed=68)),
}
FOREST_FLOOR = {
    "leaves_fallen_01": (litter, dict(seed=77)),
    "branches_fallen_01": (branches, dict(seed=78)),
    "tree_stump_01": (stump, dict(seed=79)),
    "tree_fallen_01": (fallen, dict(seed=80)),
}
PEBBLES = {
    "pebbles_01": (pebbles, dict(seed=69)),
    "pebbles_02": (pebbles, dict(seed=70, count=4, spread=.28, size=(.06, .15))),
}
