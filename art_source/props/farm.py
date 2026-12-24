"""Fences and things from a farm. See generate.py."""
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


def board_fence(seed, length, high=1.5, broken=False):
    """Upright boards on two rails."""
    b = Prop(seed)
    r = b.rng
    for i in range(round(length / 2)):
        x = -length / 2 + i * 2
        post(b, x, high, .02)
        for z in (.35, high - .30):
            rail(b, x - .05, x + 2.05, z, 0, -.05)
    x = -length / 2 + .01
    while x < length / 2 - .06:
        w = min(r.uniform(.11, .17), length / 2 - x)
        if not (broken and r.random() < .22):
            low = broken and r.random() < .15
            top, lean = high * (r.uniform(.45, .7) if low else r.uniform(.93, 1.04)), r.gauss(0, .06 if broken else .012)
            beam(b, "planks_old", (x + w / 2, -.12, .06), (x + w / 2 + lean, -.12, top), .022, w - .012, .65, 1.2)
        x += w
    return b


def stone_wall(seed, length, high=.95, broken=False):
    """A wall of stones laid without mortar. Its ends are straight, so pieces fit together."""
    b = Prop(seed)
    r = b.rng
    top = lambda x: high * (1 - (.62 * math.exp(-((x - .2) / .75) ** 2) if broken else 0))
    b.box("dark", (0, 0, high * (.13 if broken else .44)), (length - .04, .26, high * (.30 if broken else .86)))
    z, row = -.06, 0
    while z < high - .10:
        h, x = r.uniform(.13, .19), -length / 2
        while x < length / 2 - .01:
            w = r.uniform(.20, .42)
            if length / 2 - x - w < .15:
                w = length / 2 - x
            if z < top(x + w / 2):
                thick = .46 - .08 * z / high
                shaded(b, .42, .80)
                b.box("cut_stone", (x + w / 2, r.uniform(-.015, .015), z + h / 2), (w - .012, thick * r.uniform(.94, 1.06), h - .010), None, .018)
            x += w
        z, row = z + h, row + 1
    x = -length / 2
    while x < length / 2 - .01:         # flat stones on top
        w = min(r.uniform(.35, .55), length / 2 - x)
        w = length / 2 - x if length / 2 - x - w < .2 else w
        if top(x + w / 2) > high * .97:
            shaded(b, .50, .80)
            b.box("cut_stone", (x + w / 2, 0, z + .035), (w - .012, .52, .075), None, .014)
        x += w
    if broken:
        for _ in range(9):
            shaded(b, .42, .75)
            b.box("cut_stone", (.2 + r.gauss(0, .55), r.choice((-1, 1)) * r.uniform(.35, .75), .06), (r.uniform(.2, .36), r.uniform(.18, .28), .15), turn(r.uniform(0, 180)) @ turn(r.uniform(-14, 14), "X"), .02)
    b.tint = GREY(1.0)
    return b


def bridge_side(seed, length):
    """The side of a low bridge: stones from below the water to a kerb above the road."""
    b = Prop(seed)
    r = b.rng
    for z, h, thick in ((-.75, .36, .40), (-.38, .36, .36), (0, .26, .42)):
        x = -length / 2 - r.uniform(0, .2)
        while x < length / 2:
            w = r.uniform(.40, .75)
            shaded(b, .42, .80)
            b.box("cut_stone", (x + w / 2, r.uniform(-.015, .015), z + h / 2), (w - .014, thick * r.uniform(.96, 1.04), h), None, .018)
            x += w
    b.tint = GREY(1.0)
    return b


def farm_gate(seed, wide=3.0):
    """A closed gate of five bars between two posts."""
    b = Prop(seed)
    for s in (-1, 1):
        beam(b, "wood_dark", (s * (wide / 2 + .09), 0, -.25), (s * (wide / 2 + .09), 0, 1.42), .17, .17, .85, 1.05)
        beam(b, "planks_old", (s * (wide / 2 - .09), 0, .18), (s * (wide / 2 - .09), 0, 1.24), .07, .09)
    for i in range(5):
        beam(b, "planks_old", (-wide / 2 + .04, 0, .24 + i * .235), (wide / 2 - .04, 0, .24 + i * .235), .035, .095, .75, 1.2)
    beam(b, "planks_old", (-wide / 2 + .1, -.04, .22), (wide / 2 - .3, -.04, 1.18), .03, .09)
    b.tube("iron", [(-wide / 2 + .02, -.05, .5), (-wide / 2 - .06, -.05, .5)], .02, 6)
    b.tube("iron", [(-wide / 2 + .02, -.05, 1.1), (-wide / 2 - .06, -.05, 1.1)], .02, 6)
    return b


def fence_post(seed):
    b = Prop(seed)
    post(b, 0)
    return b


def log_pile(seed):
    b = Prop(seed)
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


def cart(seed):
    """A cart for hay with two wheels, tipped onto its shafts."""
    b = Prop(seed)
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


def milk_churns(seed):
    b = Prop(seed)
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


def bag(b, material, centre, angle, k=1.0, long=.82, tone=(.85, 1.1), sides=10):
    """A filled sack that lies on the ground."""
    r, m, v = b.rng, turn(angle), b.rng.uniform(*tone)
    b.tint = (v, v * .95, v * .85)
    rows = []
    for t, w, h in ((0, .04, .06), (.08, .24, .20), (.35, .30, .29), (.65, .30, .28), (.88, .22, .20), (1, .06, .07)):
        rows.append([m @ V(((t - .5) * long * k, math.cos(c) * w * k * r.uniform(.97, 1.03), .15 * k + math.sin(c) * h / 2 * k)) + V(centre) for c in [math.tau * i / sides for i in range(sides)]])
        rows[-1].append(rows[-1][0])
    b.grid(material, rows, closed=True)
    b.tint = GREY(1.0)


def sacks(seed):
    b = Prop(seed)
    for x, y, z, a, k in ((-.42, 0, 0, 5, 1), (.36, .05, 0, -8, 1), (-.02, .02, .27, 3, .95), (.95, -.35, 0, 62, .9)):
        bag(b, "sandbag", (x, y, z), a, k)
    return b


def sandbags(seed, length=2, rows=4):
    """A wall of sandbags along X, laid like bricks."""
    b = Prop(seed)
    r = b.rng
    for row in range(rows):
        count = round(length / .5)
        for i in range(count + row % 2):
            x = (i + (0 if row % 2 else .5)) * .5 - length / 2
            for y in (-.17, .17):
                bag(b, "sandbag", (x + r.uniform(-.02, .02), y + r.uniform(-.02, .02), row * .215), r.uniform(-5, 5), .80, .72, (.75, 1.15), 6)
    return b


def crate(b, x, y, z, w, d, h, a):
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


THROWN = ((-.55, 0, 0, 1.0, .8, .75, 4), (.50, .06, 0, .85, .85, .62, -9), (-.42, .02, .75, .70, .55, .42, 14), (.52, .04, .62, .62, .50, .34, -24), (.15, -.92, 0, .72, .55, .45, 21))


def crates(seed, places=THROWN):
    """Crates of different sizes: x, y, z, width, depth, height, and degrees."""
    b = Prop(seed)
    for numbers in places:
        crate(b, *numbers)
    return b


def single_crate(seed, size=(1.0, .8, .75)):
    b = Prop(seed)
    crate(b, 0, 0, 0, *size, 0)
    return b


def barrel(seed, high=.95, wide=.30):
    """A wooden barrel of staves with iron hoops."""
    b = Prop(seed)
    r = b.rng
    belly = lambda t: wide * (1 + .26 * math.sin(math.pi * t))
    n, levels = 18, (0, .2, .5, .8, 1)
    for i in range(n):
        shaded(b, .7, 1.15)
        a0, a1 = math.tau * (i + .03) / n, math.tau * (i + .97) / n
        shift = r.uniform(0, 3)
        for t0, t1 in zip(levels, levels[1:]):
            q = [V((math.cos(a) * belly(t), math.sin(a) * belly(t), t * high)) for a, t in ((a0, t0), (a1, t0), (a1, t1), (a0, t1))]
            normals = [V((p.x, p.y, 0)).normalized() for p in q]
            b.poly(q, "planks_old", [(p.z + shift, (0, .1, .1, 0)[k]) for k, p in enumerate(q)], normals, True)
    b.tint = GREY(1.0)
    for t in (.04, .20, .36, .64, .80, .96):
        rows = [[(math.cos(a) * (belly(t + e) + .006), math.sin(a) * (belly(t + e) + .006), (t + e) * high) for a in [math.tau * k / n for k in range(n + 1)]] for e in (-.022, .022)]
        b.grid("iron", rows, closed=True)
    shaded(b, .8, 1.0)
    lid = [(math.cos(math.tau * k / n) * wide * .97, math.sin(math.tau * k / n) * wide * .97, high - .03) for k in range(n)]
    b.poly(lid, "planks_old")
    b.tint = GREY(1.0)
    return b


FENCES = {
    "fence_rail_2m": (fence, dict(seed=1, length=2)),
    "fence_rail_4m": (fence, dict(seed=2, length=4)),
    "fence_rail_4m_broken": (fence, dict(seed=3, length=4, broken=True)),
    "fence_post": (fence_post, dict(seed=8)),
    "fence_board_2m": (board_fence, dict(seed=4, length=2)),
    "fence_board_4m": (board_fence, dict(seed=5, length=4)),
    "fence_board_4m_broken": (board_fence, dict(seed=6, length=4, broken=True)),
    "wall_stone_2m": (stone_wall, dict(seed=9, length=2)),
    "wall_stone_4m": (stone_wall, dict(seed=10, length=4)),
    "wall_stone_4m_broken": (stone_wall, dict(seed=11, length=4, broken=True)),
    "wall_stone_5m": (stone_wall, dict(seed=13, length=5, high=1.1)),
    "wall_stone_6m": (stone_wall, dict(seed=14, length=6, high=1.1)),
    "gate_farm_3m": (farm_gate, dict(seed=12)),
    "bridge_side_6m": (bridge_side, dict(seed=15, length=6)),
}
PROPS = {
    "log_pile": (log_pile, dict(seed=50)),
    "hay_cart": (cart, dict(seed=51)),
    "milk_churns": (milk_churns, dict(seed=52)),
    "grain_sacks": (sacks, dict(seed=53)),
    "farm_crates": (crates, dict(seed=54)),
    "crate_large_01": (single_crate, dict(seed=55)),
    "crate_small_01": (single_crate, dict(seed=56, size=(.62, .45, .38))),
    "crate_large_02": (single_crate, dict(seed=59, size=(1.36, 1.36, 1.18))),
    # As high as a man, to hide whoever stands behind them.
    "crates_high_2m": (crates, dict(seed=60, places=((-.49, 0, 0, .97, 1.92, 1.02, 1), (.50, .01, 0, .96, 1.90, .98, -1), (-.08, .46, 1.02, 1.80, .98, .92, 2), (-.30, -.49, 1.02, 1.28, .88, .88, -3)))),
    "crates_high_3m": (crates, dict(seed=61, places=((-.76, 0, 0, 1.46, 1.44, 1.04, 1), (.75, .01, 0, 1.44, 1.40, 1.0, -2), (-.68, 0, 1.04, 1.50, 1.32, .90, -2), (.78, .04, 1.0, 1.34, 1.24, .92, 3)))),
    "barrel_01": (barrel, dict(seed=57)),
    "sandbags_2m": (sandbags, dict(seed=58)),
}
