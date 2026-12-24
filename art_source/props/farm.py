"""Fences and things from a farm, written to assets/models/environment/.

    blender -b --factory-startup -P art_source/props/farm.py -- [names]"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "buildings"))
from parts import *


def post(b, x, high=1.15, lean=.03):
    r = b.rng
    top = V((x + r.uniform(-lean, lean), r.uniform(-lean, lean), high * r.uniform(.95, 1.05)))
    shaded(b, .6, .9)
    rows = [[V((x, 0, -.25)).lerp(top, t) + V((math.cos(a) * w, math.sin(a) * w * .85, 0)) for a in [math.tau * k / 6 + .3 for k in range(7)]] for t, w in ((0, .075), (.55, .07), (.96, .062), (1, .045))]
    b.grid("planks_old", rows, closed=True, scale=1)
    b.poly(rows[-1][:-1], "planks_old")
    b.tint = GREY(1.0)


def rail(b, x0, x1, z, dz=0.0, y=-.075):
    r = b.rng
    n, w = 4, r.uniform(.045, .06)
    sag = r.uniform(.01, .035)
    points = [(x0 + (x1 - x0) * i / n, y + r.uniform(-.012, .012), z + dz * i / n - sag * math.sin(math.pi * i / n)) for i in range(n + 1)]
    shaded(b, .75, 1.15)
    b.tube("planks_old", points, [w * r.uniform(.8, 1.1) for _ in points], 6)
    b.tint = GREY(1.0)


def fence(seed, length, broken=False):
    """Starts with a post at the left. The next piece, or a fence_post, closes the right end."""
    b = Prop(seed)
    r = b.rng
    a = -length / 2
    for i in range(round(length / 2)):
        post(b, a + i * 2, lean=.12 if broken else .03)
        for k, z in enumerate((.42, .74, 1.02)):
            if broken and i == 1 and k > 0:
                if k == 1:
                    rail(b, a + i * 2 - .1, a + i * 2 + .8, z, -.12)
                else:
                    rail(b, a + i * 2 - .1, a + i * 2 + 1.9, z, -.98, -.13)
                continue
            rail(b, a + i * 2 - .13, a + i * 2 + 2.13, z + r.uniform(-.03, .03), r.uniform(-.04, .04), -.075 if (i + k) % 2 else -.085)
    return b


def fence_post():
    b = Prop(8)
    post(b, 0)
    return b


def log_pile():
    b = Prop(50)
    r = b.rng
    for row in range(5):
        for i in range(9 - row):
            w = r.uniform(.105, .135)
            x, z = (i - (8 - row) / 2) * .25 + r.uniform(-.015, .015), .13 + row * .215
            y, long = r.uniform(-.05, .05), r.uniform(.46, .54)
            t = r.uniform(0, 6)
            v = r.uniform(.8, 1.15)
            b.tint = GREY(v)
            rim = lambda s: [V((x + math.cos(a + t) * w * (1 + .08 * math.sin(a * 3 + t)), y + s * long, z + math.sin(a + t) * w)) for a in [math.tau * k / 9 for k in range(10)]]
            b.grid("bark", [rim(-1), rim(0), rim(1)], closed=True, flip=True)
            b.tint = (v * 1.5, v * 1.25, v * .92)
            for s in (-1, 1):
                ring = rim(s)[:-1]
                b.poly(ring if s < 0 else ring[::-1], "wood", [((p.x - x) * .8, (p.z - z) * .8) for p in (ring if s < 0 else ring[::-1])])
    for s in (-1, 1):
        beam(b, "wood_dark", (s * 1.22, 0, -.1), (s * 1.30, 0, 1.25), .09, .09)
    return b


def wheel(b, x, y, radius):
    for i in range(16):
        a0, a1 = math.tau * i / 16, math.tau * (i + 1) / 16
        p = lambda a, k: V((x + math.cos(a) * k, y, radius + math.sin(a) * k))
        for s in (-1, 1):
            q = [p(a0, radius - .10), p(a1, radius - .10), p(a1, radius), p(a0, radius)]
            q = [v + V((0, s * .035, 0)) for v in q]
            b.poly(q if s < 0 else q[::-1], "wood_dark")
        for k, name, way in ((radius, "iron", 1), (radius - .10, "wood_dark", -1)):
            q = [p(a0, k) + V((0, -.035, 0)), p(a1, k) + V((0, -.035, 0)), p(a1, k) + V((0, .035, 0)), p(a0, k) + V((0, .035, 0))]
            b.poly(q if way < 0 else q[::-1], name)
    for i in range(10):
        a = math.tau * i / 10
        d = V((math.cos(a), 0, math.sin(a)))
        c = V((x, y, radius))
        beam(b, "wood_dark", c + d * .06, c + d * (radius - .08), .035, .045)
    b.tube("wood_dark", [(x, y - .12, radius), (x, y + .12, radius)], .085, 10)


def cart():
    """A cart for hay with two wheels, tipped onto its shafts."""
    b = Prop(51)
    r = b.rng
    tilt = turn(-6, "Y")
    at = lambda x, y, z: tilt @ V((x, y, z)) + V((0, 0, -.02))
    for i in range(7):
        y = -.54 + i * .18
        beam(b, "planks_old", at(-1.25, y, .78), at(1.25, y, .78), .17, .035, .75, 1.2)
    for s in (-1, 1):
        beam(b, "wood_dark", at(-1.3, s * .5, .70), at(2.6, s * .46, .70), .08, .10)
        for z in (.98, 1.18):
            beam(b, "planks_old", at(-1.28, s * .66, z), at(1.28, s * .70, z), .03, .15, .75, 1.2)
        for x in (-1.15, -.4, .4, 1.15):
            beam(b, "wood_dark", at(x, s * .63, .74), at(x, s * .74, 1.32), .05, .06)
        wheel(b, -.05, s * .86, .62)
    b.tube("iron", [(-.05, -.95, .62), (-.05, .95, .62)], .03, 8)
    for x in (-1.27,):
        beam(b, "planks_old", at(x, -.62, .98), at(x, .62, .98), .03, .30, .75, 1.2)
    # What is left of the hay.
    rows = []
    for k, (h, w) in enumerate(((0, 1.0), (.20, .92), (.36, .62), (.45, .25), (.46, .001))):
        rows.append([at(-.15 + math.cos(a) * w * r.uniform(1.0, 1.1), math.sin(a) * w * .55, .80 + h * r.uniform(.8, 1.1)) for a in [math.tau * i / 14 for i in range(14)]])
        rows[-1].append(rows[-1][0])
    b.grid("hay", rows, closed=True)
    return b


def milk_churns():
    b = Prop(52)
    for x, y, k in ((-.32, 0, 1), (.14, .10, 1), (-.05, -.36, .82)):
        v = b.rng.uniform(.85, 1.1)
        b.tint = GREY(v)
        shape = ((0, .17), (.02, .18), (.42, .18), (.52, .11), (.60, .105), (.62, .135), (.66, .135), (.68, .09), (.69, 0.001))
        rows = [[(x + math.cos(a) * w * k, y + math.sin(a) * w * k, z * k) for a in [math.tau * i / 14 for i in range(15)]] for z, w in shape]
        b.grid("zinc", rows, closed=True)
        for s in (-1, 1):
            b.tube("zinc", [(x + s * .10 * k, y, .57 * k), (x + s * .21 * k, y, .56 * k), (x + s * .19 * k, y, .42 * k)], .012, 5)
    b.tint = GREY(1.0)
    return b


def sacks():
    b = Prop(53)
    r = b.rng
    for x, y, z, a, k in ((-.42, 0, 0, 5, 1), (.36, .05, 0, -8, 1), (-.02, .02, .27, 3, .95), (.95, -.35, 0, 62, .9)):
        m = turn(a)
        v = r.uniform(.85, 1.1)
        b.tint = (v, v * .95, v * .85)
        rows = []
        for t, w, h in ((0, .04, .06), (.08, .24, .20), (.35, .30, .29), (.65, .30, .28), (.88, .22, .20), (1, .06, .07)):
            rows.append([m @ V(((t - .5) * .82 * k, math.cos(c) * w * k * r.uniform(.97, 1.03), .15 * k + math.sin(c) * h / 2 * k)) + V((x, y, z)) for c in [math.tau * i / 10 for i in range(10)]])
            rows[-1].append(rows[-1][0])
        b.grid("sandbag", rows, closed=True)
    b.tint = GREY(1.0)
    return b


def crates():
    """Crates of different sizes, thrown together."""
    b = Prop(54)
    for x, y, z, w, d, h, a in ((-.55, 0, 0, 1.0, .8, .75, 4), (.50, .06, 0, .85, .85, .62, -9), (-.42, .02, .75, .70, .55, .42, 14), (.52, .04, .62, .62, .50, .34, -24), (.15, -.92, 0, .72, .55, .45, 21)):
        m = turn(a)
        place = lambda px, py, pz: m @ V((px, py, pz)) + V((x, y, z))
        n = max(round(h / .15), 2)
        for i in range(n):
            pz = (i + .5) * h / n
            for s in (-1, 1):
                beam(b, "planks_old", place(-w / 2, s * (d / 2 - .012), pz), place(w / 2, s * (d / 2 - .012), pz), .024, h / n - .012, .85, 1.35)
                beam(b, "planks_old", place(s * (w / 2 - .012), -d / 2 + .02, pz), place(s * (w / 2 - .012), d / 2 - .02, pz), .024, h / n - .012, .85, 1.35)
        k = round(d / .16)
        for i in range(k):
            py = -d / 2 + (i + .5) * d / k
            beam(b, "planks_old", place(-w / 2, py, h - .01), place(w / 2, py, h - .01), d / k - .010, .024, .9, 1.4)
        for sx in (-1, 1):
            for sy in (-1, 1):
                beam(b, "wood_dark", place(sx * (w / 2 - .05), sy * (d / 2 + .010), 0), place(sx * (w / 2 - .05), sy * (d / 2 + .010), h), .022, .08)
            beam(b, "wood_dark", place(sx * (w / 2 - .10), -d / 2, h + .012), place(sx * (w / 2 - .10), d / 2, h + .012), .08, .022)
    return b


MODELS = {"fence_rail_2m": ("fences", lambda: fence(1, 2)), "fence_rail_4m": ("fences", lambda: fence(2, 4)), "fence_rail_4m_broken": ("fences", lambda: fence(3, 4, True)), "fence_post": ("fences", fence_post),
          "log_pile": ("props", log_pile), "hay_cart": ("props", cart), "milk_churns": ("props", milk_churns), "grain_sacks": ("props", sacks), "farm_crates": ("props", crates)}

names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name, (folder, make) in MODELS.items():
    if not names or name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        export("environment/" + folder, name, [(name, make(), (0, 0, 0), 0)])
