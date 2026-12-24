"""Grows the plants of the jungle: palms, bananas, bamboo, tall trees and undergrowth. Works like
plants.py, with long bent leaves in addition to its flat twigs."""
import math
from mathutils import Matrix, Vector as V

from kit import Prop, Z
from plants import GOLDEN, GREY, around, blade, broadleaf, clamp, limb, puff, twig


def frond(b, material, start, out, length, rise, fall, width, steps=5, hang=.30, dark=.5, light=1.0):
    """One long leaf from a picture of a whole leaf. It rises, then bends down, and its halves hang."""
    r = b.rng
    side = V((-out.y, out.x, 0)).normalized()
    u0, v0 = r.randint(0, 1) / 2, r.randint(0, 1) / 2
    at = lambda k: start + out * length * (k - .14 * k * k) + Z * length * (rise * k - fall * k * k)
    for i in range(steps):
        k0, k1 = i / steps, (i + 1) / steps
        a, c = at(k0), at(k1)
        up = side.cross(c - a).normalized()
        up = up if up.z > 0 or abs(up.z) < .2 else -up
        shade = lambda k: GREY(dark + (light - dark) * min(k * 1.6, 1))
        for s in (-1, 1):
            edge = lambda p: p + side * s * width / 2 - up * width / 2 * hang
            normal = (Z * .8 + up * .4 + side * s * .3 + out * .2).normalized()
            q = [a, c, edge(c), edge(a)]
            uv = [(u0 + .25, v0 + k0 / 2), (u0 + .25, v0 + k1 / 2), (u0 + .25 + s * .25, v0 + k1 / 2), (u0 + .25 + s * .25, v0 + k0 / 2)]
            colours = [shade(k0), shade(k1), shade(k1), shade(k0)]
            if s > 0:
                q, uv, colours = q[::-1], uv[::-1], colours[::-1]
            b.poly(q, material, uv, [normal] * 4, True, colours)


def palm(seed, high=6.0, lean=1.4, fronds=20, length=2.9, thick=.15, nuts=6):
    """A coconut palm with a bent trunk. Young leaves stand up, and old ones hang."""
    b = Prop(seed)
    r = b.rng
    at = lambda k: V((lean * k ** 1.7, lean * .18 * math.sin(k * 2.6 + seed), high * k - .2))
    n = 12
    b.tube("palm_bark", [at(k / n) for k in range(n + 1)], [thick * (1.55 - .75 * min(k / 2, 1) - .22 * k / n + (.06 if k % 2 else 0)) for k in range(n + 1)], 9, False)
    top = at(1)
    b.tube("palm_bark", [top - Z * .1, top + Z * .45], [thick * .75, thick * .25], 7, False)
    for i in range(fronds):
        age = i / (fronds - 1)
        out = around(i * GOLDEN + r.uniform(-.2, .2))
        frond(b, "twigs_palm", top + Z * (.35 - .25 * age) + out * .06, out, length * r.uniform(.85, 1.08) * (.82 + .3 * math.sin(age * 2.6)), 1.15 - 1.25 * age, .62 + .28 * age, length * .42,
              dark=.40, light=clamp(1.02 - .42 * age + r.uniform(-.06, .06)), hang=.35 + .4 * age)
    b.tint = (.75, .8, .4)
    for i in range(nuts):
        p = top + around(i * 1.1) * thick * 1.5 + Z * r.uniform(-.12, .06)
        b.tube("palm_bark", [p + Z * .11, p, p - Z * .11], [.03, .10, .03], 6, False)
    return b


def palm_low(seed, fronds=13, length=1.7):
    """A young palm without a trunk."""
    b = Prop(seed)
    for i in range(fronds):
        age = i / (fronds - 1)
        out = around(i * GOLDEN + b.rng.uniform(-.2, .2))
        frond(b, "twigs_palm", out * .04, out, length * b.rng.uniform(.8, 1.1), 1.35 - .85 * age, .85, length * .44, 4, dark=.35, light=clamp(1.0 - .25 * age))
    return b


def banana(seed, plants=((0, 0, 2.3), (.55, .35, 1.5), (-.45, .4, 1.1))):
    """A clump of banana plants. plants: place and height of each stem."""
    b = Prop(seed)
    r = b.rng
    for x, y, high in plants:
        base = V((x, y, 0))
        b.tint = (.95, 1.0, .75)
        b.tube("bamboo_green", [base - Z * .1, base + Z * high * .5, base + Z * high], [.14 * high / 2, .11 * high / 2, .05], 8, False)
        b.tint = (1.0, 1.0, 1.0)
        for i in range(9):
            age = i / 8
            out = around(i * GOLDEN + x * 3 + r.uniform(-.25, .25))
            long = high * r.uniform(.72, .92)
            frond(b, "twigs_banana", base + Z * high * (.98 - .05 * age), out, long, 1.35 - 1.0 * age, .80 + .15 * age, long * .36, 5, -.12, .45, clamp(1.0 - .3 * age + r.uniform(-.05, .05)))
    return b


def bamboo(seed, canes=22, high=6.5, spread=.75):
    """A clump of canes that lean out of one root and bow at the top."""
    b = Prop(seed)
    r = b.rng
    middle = Z * high * .55
    for i in range(canes):
        out = around(i * GOLDEN + r.uniform(-.3, .3))
        root = out * spread * math.sqrt(r.random())
        h, lean = high * r.uniform(.62, 1.05), spread * r.uniform(.8, 2.2)
        at = lambda k: root + out * lean * (k * .35 + k ** 4 * .9) + Z * h * (k - .12 * k ** 5)
        thick = r.uniform(.030, .048)
        v = r.uniform(.75, 1.15)
        b.tint = (v * r.uniform(.95, 1.25), v, v * .8)
        b.tube("bamboo_green", [at(k / 6) - Z * (.1 if not k else 0) for k in range(7)], [thick * (1 - .85 * (k / 6) ** 1.6) for k in range(7)], 5, False)
        b.tint = (1.0, 1.0, 1.0)
        for j in range(17):
            k = .28 + .72 * ((j + r.random()) / 17) ** .8
            p = at(k)
            way = around(r.uniform(0, math.tau)) + out * .35 + Z * r.uniform(-.25, .45)
            size = high * .165 * r.uniform(.75, 1.15) * (1.1 - .35 * k)
            light = clamp(.40 + .60 * k + r.uniform(-.12, .10), .3, 1)
            twig(b, "twigs_bamboo", p, way, Z + V((r.uniform(-.5, .5), r.uniform(-.5, .5), 0)), size, (p - middle).normalized() * .5 + Z * .8, light * .6, light)
    return b


def giant(seed, material="twigs_rainforest", high=13.0, trunk=.30, crown=(4.0, 2.3), roots=7, creepers=5, **more):
    """A tall tree of the rainforest: a bare trunk on roots like walls, with a flat crown and creepers."""
    b = broadleaf(seed, material, high=high, trunk=trunk, fork=.52, crown=crown, lean=.5, **more)
    r = b.rng
    b.tint = (.80, .80, .76)
    for i in range(roots):          # thin walls of wood
        out = around(math.tau * i / roots + r.uniform(-.25, .25))
        side = V((-out.y, out.x, 0)) * trunk * .22
        reach, up = trunk * r.uniform(3.6, 5.4), high * r.uniform(.10, .16)
        a, c, d = out * trunk * .5 - Z * .15, out * reach - Z * .15, out * trunk * .75 + Z * up
        knee = out * reach * .45 + Z * up * .30
        for s in (-1, 1):
            for q in ([a + side * s, c, knee + side * s * .5], [a + side * s, knee + side * s * .5, d]):
                q = q if s < 0 else q[::-1]
                b.poly(q, "bark", [(p.xy.length, p.z) for p in q], None, True)
    b.tint = (1.0, 1.0, 1.0)
    for i in range(creepers):       # hanging from the crown
        a = i * GOLDEN + seed
        p = around(a) * crown[0] * r.uniform(.25, .75) + Z * (high - crown[1] * 1.25)
        fall = high * r.uniform(.12, .30)
        b.tube("bark", [p, p + around(a + 1) * .15 - Z * fall], [.022, .010], 3, False)
        for j in range(5):
            light = r.uniform(.45, .8)
            twig(b, material, p - Z * fall * (j + .3) / 5, around(r.uniform(0, math.tau)) - Z * .9, around(r.uniform(0, math.tau)) + Z * .5, .55, around(a) + Z, light * .6, light)
    return b


def banyan(seed, high=8.6):
    """A very old fig tree. Its trunk has grown together from many roots, and more hang in the air."""
    b = Prop(seed)
    r = b.rng
    b.tint = (.86, .84, .78)
    for i in range(12):
        t = math.tau * i / 12 + r.uniform(-.15, .15)
        out, side = around(t), around(t + math.pi / 2)
        reach, twist = r.uniform(1.5, 2.9), r.uniform(-.5, .5)
        b.tube("bark", [out * reach + side * twist * 1.6 - Z * .15, out * reach * .62 + side * twist * .8 + Z * .22, out * .74 + Z * .85, out * .50 + side * twist * .5 + Z * 2.2, out * .42 + side * twist + Z * 3.9], [.06, .14, .24, .26, .18], 6, False)
    b.tube("bark", [(0, 0, 0), (0, 0, 2.5), (.1, 0, 4.6), (.2, .1, high * .75)], [.62, .55, .42, .16], 9, False)
    middle, reach_all = Z * high * .62, 5.6
    tips = [(V((.2, .1, high * .88)), 1.2)]
    for i in range(11):
        out = around(i * GOLDEN + r.uniform(-.2, .2))
        start = out * .3 + Z * r.uniform(3.0, 4.4)
        points = limb(b, "bark", start, out + Z * r.uniform(.30, .75), r.uniform(3.4, 4.6), .23, .06, 6, .35, .10)
        tips += [(points[-1], 1.0), (points[2] + Z * .8, .85)]
        for _ in range(3):
            p = points[1].lerp(points[3], r.random())
            b.tube("bark", [p, p + V((r.uniform(-.2, .2), r.uniform(-.2, .2), -r.uniform(1.4, 3.2)))], [.024, .010], 3, False)
    b.tint = (1.0, 1.0, 1.0)
    for p, k in tips:
        puff(b, "twigs_fig", p, 1.35 * k, int(34 * k), 1.30, middle, reach_all)
    return b


def taro(b, root, leaves, high, size):
    """Heart-shaped leaves on long stalks."""
    r = b.rng
    for i in range(leaves):
        out = around(i * GOLDEN + r.uniform(-.3, .3))
        tall = high * r.uniform(.60, 1.0)
        top = root + out * tall * r.uniform(.30, .55) + Z * tall
        b.tint = (.9, 1.0, .7)
        b.tube("bamboo_green", [root, root.lerp(top, .55) + Z * tall * .12, top], [.018, .013, .008], 3, False)
        b.tint = (1.0, 1.0, 1.0)
        long = size * r.uniform(.75, 1.1)
        grow = (out - Z * r.uniform(.25, .75)).normalized()
        light = clamp(.55 + .45 * tall / high + r.uniform(-.08, .05))
        # The stalk is fixed at 0.3 of the picture.
        twig(b, "twigs_taro", top - grow * long * .30, grow, Z + out * .4, long, Z + out * .3, light * .8, light)


def thicket(seed, wide=1.35, ferns=6, taros=3, high=1.45):
    """A patch of ferns and big leaves, as high as someone who crouches."""
    b = Prop(seed)
    r = b.rng
    for i in range(ferns + taros):
        root = around(i * GOLDEN + seed) * wide * .62 * math.sqrt((i + .3) / (ferns + taros))
        if i % 3 == 1 and i // 3 < taros:
            taro(b, root, 6, high * 1.05, .62)
            continue
        for j in range(12):
            age = j / 11
            out = around(j * GOLDEN + i + r.uniform(-.25, .25))
            long = high * r.uniform(.72, .95)
            frond(b, "twigs_sword_fern", root, out, long, 1.45 - .95 * age, 1.0, long * .55, 3, .2, .30, clamp(1.0 - .3 * age + r.uniform(-.1, .05)))
    return b


def plant(seed, leaves=7, high=.75, size=.42):
    """A single small taro."""
    b = Prop(seed)
    taro(b, V((0, 0, 0)), leaves, high, size)
    return b


def sword_fern(seed, fronds=11, length=.75):
    b = Prop(seed)
    for i in range(fronds):
        age = i / (fronds - 1)
        out = around(i * GOLDEN + b.rng.uniform(-.2, .2))
        long = length * b.rng.uniform(.8, 1.1)
        frond(b, "twigs_sword_fern", out * .03, out, long, 1.2 - .85 * age, .95, long * .5, 3, .2, .35, clamp(1.0 - .25 * age))
    return b


def cane(seed, count=30, high=2.0, spread=.42):
    """Tall grass of river banks, in its own colours."""
    b = Prop(seed)
    r = b.rng
    for _ in range(count):
        out = around(r.uniform(0, math.tau))
        v = r.uniform(.8, 1.2)
        tip = (.20, .23, .06) if r.random() < .7 else (.30, .25, .10)
        blade(b, out * spread * math.sqrt(r.random()) - Z * .05, out, high * r.uniform(.5, 1.1), .042, r.uniform(.15, .60), (.035 * v, .055 * v, .018 * v), tuple(c * v for c in tip), 0.0)
    return b


TREES = {
    "tree_palm_01": (palm, dict(seed=101)),
    "tree_palm_02": (palm, dict(seed=102, high=7.6, lean=-1.9, fronds=22, length=3.1, thick=.16)),
    "tree_palm_03": (palm, dict(seed=103, high=4.2, lean=.7, fronds=17, length=2.6, nuts=0)),
    "tree_palm_low_01": (palm_low, dict(seed=104)),
    "tree_banana_01": (banana, dict(seed=105)),
    "tree_banana_02": (banana, dict(seed=106, plants=((0, 0, 2.7), (-.6, -.3, 1.9)))),
    "tree_bamboo_01": (bamboo, dict(seed=107)),
    "tree_bamboo_02": (bamboo, dict(seed=108, canes=15, high=5.2, spread=.55)),
    "tree_rainforest_01": (giant, dict(seed=109)),
    "tree_rainforest_02": (giant, dict(seed=110, material="twigs_fig", high=10.5, trunk=.25, crown=(3.4, 2.4), creepers=4)),
    "tree_banyan_01": (banyan, dict(seed=111)),
}
BUSHES = {
    "bush_jungle_01": (thicket, dict(seed=121)),
    "bush_jungle_02": (thicket, dict(seed=122, ferns=3, taros=5)),
}
PLANTS = {
    "taro_01": (plant, dict(seed=131)),
    "fern_sword_01": (sword_fern, dict(seed=132)),
    "cane_river_01": (cane, dict(seed=133)),
}
