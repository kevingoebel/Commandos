"""Models for the river camp in the jungle: plants, bamboo buildings, a tank and a boat. Built by build.py."""
from kit import *
from harbour import crate, drum, hull, sandbag, wheel

COLOURS |= {"ember": (.9, .25, .05), "ash": (.20, .19, .18), "tin": (.45, .45, .44)}
SKETCH |= {"bamboo": (.62, .52, .30), "bamboo_green": (.40, .48, .20), "bamboo_mat": (.58, .47, .28), "thatch": (.66, .54, .30), "bamboo_leaves": (.30, .42, .14), "palm": (.24, .36, .12), "broad_leaf": (.22, .38, .14),
           "palm_bark": (.40, .34, .26), "chain_link": (.4, .4, .38), "camo_paint": (.36, .35, .20), "hull_blue": (.34, .38, .36)}


# --- Plants ---

def bamboo_clump(seed, count, high, wide):
    """Culms that lean out of one root and bow at the top, with sprays of narrow leaves."""
    b = Prop(seed)
    r = b.rng
    for i in range(count):
        t = math.tau * i / count + r.uniform(-.4, .4)
        out = V((math.cos(t), math.sin(t), 0))
        root = out * wide * .32 * math.sqrt(r.random())
        h, lean = high * r.uniform(.66, 1.05), wide * r.uniform(.25, .75)
        at = lambda k: root + out * lean * (k * .45 + k ** 4 * 1.0) + Z * h * (k - .10 * k ** 5)
        thick = r.uniform(.038, .058)
        b.tube("bamboo_green", [at(k / 7) for k in range(8)], [thick * (1 - .85 * (k / 7) ** 1.6) for k in range(8)], 6, False)
        for j in range(12):
            k = .34 + .66 * ((j + r.random()) / 12) ** .8
            s = r.uniform(0, math.tau)
            d = V((math.cos(s), math.sin(s), r.uniform(-.25, .35)))
            size = high * .15 * r.uniform(.7, 1.15)
            p = at(k) + d * size * .35
            up = (Z * .8 + (d + out) * .4).normalized()
            b.card(p, (d + Z * r.uniform(.4, 1.3)), size, "bamboo_leaves", up)
    return b


def frond(b, start, out, length, rise, fall, width, material="palm", steps=5):
    """One feathered leaf: a ridge that rises, then bends down, with its two halves hanging."""
    side = V((-out.y, out.x, 0)).normalized()
    at = lambda k: start + out * length * (k - .12 * k * k) + Z * length * (rise * k - fall * k * k)
    for i in range(steps):
        k0, k1 = i / steps, (i + 1) / steps
        a, c = at(k0), at(k1)
        up = (c - a).normalized().cross(side) * -1
        up = up if up.z > 0 or abs(up.z) < .2 else -up
        for s in (-1, 1):
            low = lambda k, p: p + side * s * width * .90 - up * width * .42
            q = [a, c, low(k1, c), low(k0, a)]
            uv = [(k0, .5), (k1, .5), (k1, .5 + s * .5), (k0, .5 + s * .5)]
            n = (Z * .7 + up * .5 + side * s * .25).normalized()
            if s > 0:
                q, uv = q[::-1], uv[::-1]
            b.poly(q, material, uv, [n] * 4, True)
            b.poly(q[::-1], material, uv[::-1], [n] * 4, True)


def palm(seed, high, lean):
    b = Prop(seed)
    r = b.rng
    at = lambda k: V((lean * k * k, lean * .25 * math.sin(k * 2.4), high * k - .2))
    n = 14
    points = [at(k / n) for k in range(n + 1)]
    b.tube("palm_bark", points, [.19 - .085 * min(k / 4, 1) + (.012 if k % 2 else 0) for k in range(n + 1)], 9, False)
    top = at(1)
    count = 19
    for i in range(count):
        t = i * 2.4 + r.uniform(-.2, .2)
        age = i / (count - 1)                  # young leaves stand up, old ones hang
        frond(b, top + Z * .10, V((math.cos(t), math.sin(t), 0)), high * r.uniform(.38, .47), 1.05 - 1.05 * age, .85 + .25 * age, high * .085)
    for i in range(6):
        t = i * 1.05
        b.tube("palm_bark", [top + V((math.cos(t) * .16, math.sin(t) * .16, -.10)), top + V((math.cos(t) * .20, math.sin(t) * .20, -.32))], [.09, .05], 6)
    return b


def palm_low():
    """A young palm without a trunk."""
    b = Prop(204)
    r = b.rng
    for i in range(15):
        t = i * 2.4 + r.uniform(-.2, .2)
        age = i / 14
        frond(b, V((0, 0, .05)), V((math.cos(t), math.sin(t), 0)), r.uniform(1.25, 1.7), 1.25 - .8 * age, .95, .27, steps=4)
    return b


def broad_leaf(b, start, out, length, width, rise, fall, steps=4):
    """A big leaf on a stalk, slightly folded along its middle."""
    side = V((-out.y, out.x, 0)).normalized()
    at = lambda k: start + out * length * k + Z * length * (rise * k - fall * k * k)
    b.tube("palm", [V((0, 0, 0)), start * .6 + Z * .02, start], [.035, .025, .015], 4, False)
    for i in range(steps):
        k0, k1 = i / steps, (i + 1) / steps
        a, c = at(k0), at(k1)
        for s in (-1, 1):
            edge = lambda p: p + side * s * width / 2 + Z * width * .10
            q, uv = [a, c, edge(c), edge(a)], [(k0, .5), (k1, .5), (k1, .5 + s * .5), (k0, .5 + s * .5)]
            n = (Z + out * .2 * k1 - side * s * .15).normalized()
            if s > 0:
                q, uv = q[::-1], uv[::-1]
            b.poly(q, "broad_leaf", uv, [n] * 4, True)
            b.poly(q[::-1], "broad_leaf", uv[::-1], [n] * 4, True)


def banana():
    b = Prop(206)
    r = b.rng
    for x, y, h in ((0, 0, 1.9), (.5, .35, 1.3), (-.45, .3, 1.0)):
        base = V((x, y, 0))
        b.tube("bamboo_green", [base - Z * .1, base + Z * h * .55, base + Z * h], [.12, .10, .05], 8, False)
        for i in range(8):
            t = i * 2.4 + r.uniform(-.2, .2) + x
            age = i / 7
            out = V((math.cos(t), math.sin(t), 0))
            length = h * r.uniform(.85, 1.05)
            start = len(b.verts)
            broad_leaf(b, out * .06 + Z * .01, out, length, length * .34, 1.15 - .7 * age, .85 + .2 * age)
            for k in range(start, len(b.verts)):
                b.verts[k] = b.verts[k] + base + Z * h * .95
    return b


def undergrowth(seed):
    """A patch of ferns and big leaves, 2.6 m across and as high as someone who crouches."""
    b = Prop(seed)
    r = b.rng
    for i in range(7):
        t, d = math.tau * i / 6, (0 if i == 6 else r.uniform(.55, .85))
        root = V((math.cos(t) * d, math.sin(t) * d, 0))
        start = len(b.verts)
        if (i + seed) % 3:
            for j in range(11):
                a = j * 2.4 + r.uniform(-.3, .3)
                frond(b, V((0, 0, .03)), V((math.cos(a), math.sin(a), 0)), r.uniform(.75, 1.0), 1.45 - .09 * j, 1.05, .15, steps=3)
        else:
            for j in range(9):
                a = j * 2.4 + r.uniform(-.3, .3)
                out = V((math.cos(a), math.sin(a), 0))
                broad_leaf(b, out * r.uniform(.10, .3) + Z * r.uniform(.35, .8), out, r.uniform(.45, .62), r.uniform(.30, .40), .35, .75, 3)
        for k in range(start, len(b.verts)):
            b.verts[k] = b.verts[k] + root
    return b


def crown(b, clouds, middle, size, count, material="leaves"):
    r = b.rng
    for c, radius in clouds:
        for i in range(count):
            d = V([r.gauss(0, 1) for _ in range(3)]).normalized()
            d.z = d.z * .62 + .16
            b.card(V(c) + d * radius * r.uniform(.70, 1.0), d + V([r.uniform(-.5, .5) for _ in range(3)]), size * r.uniform(.75, 1.2), material, (V(c) + d * radius - middle).normalized() * .6 + d * .5 + Z * .35)


def banyan():
    """A very old fig tree. Its trunk has grown together from many roots."""
    b = Prop(210)
    r = b.rng
    for i in range(13):
        t = math.tau * i / 13 + r.uniform(-.15, .15)
        out, side = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
        reach, twist = r.uniform(1.5, 2.9), r.uniform(-.5, .5)
        b.tube("bark", [out * reach + side * twist * 1.6 - Z * .15, out * reach * .62 + side * twist * .8 + Z * .22, out * .74 + Z * .85, out * .50 + side * twist * .5 + Z * 2.2, out * .42 + side * twist + Z * 3.9], [.07, .15, .25, .27, .20], 7, False)
    b.tube("bark", [(0, 0, 0), (0, 0, 2.5), (.1, 0, 4.6), (.2, .1, 6.6)], [.62, .55, .42, .16], 10, False)
    clouds = [((.2, .1, 8.3), 2.0)]
    for i in range(10):
        t = math.tau * i / 10 + r.uniform(-.22, .22)
        out = V((math.cos(t), math.sin(t), 0))
        reach, high = r.uniform(3.2, 4.8), r.uniform(5.4, 7.2)
        start = out * .3 + Z * r.uniform(3.2, 4.8)
        knee = out * reach * .5 + Z * (start.z + (high - start.z) * .72) + V((r.uniform(-.4, .4), r.uniform(-.4, .4), 0))
        tip = out * reach + Z * high
        b.tube("bark", [start, knee, tip], [.24, .15, .05], 7, False)
        clouds += [(tip + Z * .3, r.uniform(1.35, 1.8)), (knee + Z * 1.5, 1.3)]
        for k in range(2):                      # roots in the air
            p = knee.lerp(tip, r.uniform(.1, .7))
            b.tube("bark", [p, p + V((r.uniform(-.2, .2), r.uniform(-.2, .2), -r.uniform(1.4, 3.4)))], [.022, .010], 4, False)
    crown(b, clouds, V((0, 0, 5.6)), 1.35, 34)
    return b


def jungle_tree(seed, high):
    """A tall tree with a bare trunk and creepers, for the edge of the forest."""
    b = Prop(seed)
    r = b.rng
    bend = r.uniform(-.8, .8)
    trunk = [V((0, 0, -.3)), V((bend * .3, 0, high * .3)), V((bend * .7, .2, high * .62)), V((bend, .1, high * .86))]
    for i in range(6):
        t = math.tau * i / 6 + r.uniform(-.2, .2)
        out = V((math.cos(t), math.sin(t), 0))
        b.tube("bark", [out * high * .10 - Z * .1, out * high * .035 + Z * high * .05, out * high * .012 + Z * high * .16], [high * .006, high * .013, high * .010], 5, False)
    b.tube("bark", trunk, [high * .030, high * .024, high * .018, high * .008], 9, False)
    clouds = [(trunk[-1] + Z * high * .05, high * .15)]
    for i in range(6):
        t = math.tau * i / 6 + r.uniform(-.3, .3)
        start = trunk[2].lerp(trunk[3], r.uniform(0, .5))
        tip = start + V((math.cos(t), math.sin(t), r.uniform(.25, .75))) * high * r.uniform(.20, .27)
        b.tube("bark", [start, start.lerp(tip, .5) + Z * .2, tip], [high * .011, high * .007, high * .003], 6, False)
        clouds.append((tip, high * r.uniform(.12, .155)))
    crown(b, clouds, V((bend, 0, high * .66)), high * .14, 30)
    for i in range(4):
        p = trunk[1].lerp(trunk[3], r.random()) + V((r.uniform(-.3, .3), r.uniform(-.3, .3), 0))
        b.card(p, (r.uniform(-1, 1), r.uniform(-1, 1), .4), high * .11)
    return b


# --- Bamboo work ---

def pole(b, a, c, r=.055, material="bamboo", sides=7, step=.42):
    """A thick cane with its nodes."""
    a, c = V(a), V(c)
    n = max(int((c - a).length / step), 1)
    points, radii = [], []
    for i in range(n + 1):
        k = i / n
        for d, w in ((-.012, 1), (0, 1.13), (.012, 1)):
            q = k + d / (c - a).length
            if 0 <= q <= 1:
                points.append(a.lerp(c, q))
                radii.append(r * w * (1 - .10 * k))
    b.tube(material, points, radii, sides)


def lashing(b, p, r=.075):
    b.tube("rope", [V(p) - Z * .05, V(p) + Z * .05], r, 7, False)


def bamboo_fence():
    """Four metres of split canes tied to rails, 2.2 m high."""
    b = Prop(221)
    r = b.rng
    n = 45
    for i in range(n):
        x = 4 * ((i + .5) / n - .5)
        h, thick = r.uniform(2.05, 2.36), r.uniform(.036, .046)
        lean = r.uniform(-.025, .025)
        b.tube("bamboo", [(x, r.uniform(-.012, .012), -.3), (x + lean, 0, h - .10), (x + lean + .012, 0, h)], [thick, thick * .92, thick * .35], 5)
    for z in (.45, 1.65):
        pole(b, (-2.02, .075, z), (2.02, .075, z + r.uniform(-.03, .03)), .038)
        for i in range(7):
            b.tube("rope", [(4 * (i / 6 - .5) * .97, -.05, z - .035), (4 * (i / 6 - .5) * .97, .125, z + .035)], .016, 4, False)
    for x in (-1.96, 1.96):
        pole(b, (x, .13, -.3), (x, .13, 2.5), .062)
    return b


def bamboo_gate():
    """A leaf of the gate at the jetty, 1.9 m wide, hinged at the origin."""
    b = Prop(222)
    for i in range(17):
        x = .10 + i * .108
        b.tube("bamboo", [(x, 0, .12), (x, 0, 2.05 + b.rng.uniform(-.06, .06))], .030, 5)
    for z in (.35, 1.1, 1.85):
        pole(b, (0, .05, z), (1.92, .05, z), .036)
    pole(b, (.05, .09, .3), (1.88, .09, 1.9), .032)
    pole(b, (0, 0, -.3), (0, 0, 2.45), .075)
    return b


def bamboo_cage():
    """A cage of thick canes, 2.6 x 2.4 m, with a gap in the front for a door 1.1 m wide."""
    b = Prop(223)
    w, d, h = 2.6, 2.4, 2.0
    x, y = w / 2, d / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            pole(b, (sx * x, sy * y, -.3), (sx * x, sy * y, h + .16), .075)
            for z in (.18, h - .02):
                lashing(b, (sx * x, sy * y, z), .10)
    for z in (.18, 1.05, h):
        for sy in (-1, 1):
            if sy > 0 or z == h:
                pole(b, (-x - .12, sy * y, z), (x + .12, sy * y, z), .048)
            else:
                pole(b, (-x - .12, -y, z), (-.55, -y, z), .048)
                pole(b, (.55, -y, z), (x + .12, -y, z), .048)
        for sx in (-1, 1):
            pole(b, (sx * x, -y - .12, z), (sx * x, y + .12, z), .048)
    n = 14
    for i in range(1, n):
        q = i / n - .5
        for s in (-1, 1):
            jig = b.rng.uniform(-.015, .015)
            b.tube("bamboo", [(s * x, d * q + jig, -.1), (s * x, d * q, h + .05)], .033, 6)
            if s > 0 or abs(w * q) > .56:
                b.tube("bamboo", [(w * q + jig, s * y, -.1), (w * q, s * y, h + .05)], .033, 6)
        b.tube("bamboo", [(w * q, -y - .10, h + .05), (w * q, y + .10, h + .05)], .033, 6)
    for s in (-1, 1):
        pole(b, (s * .57, -y, -.2), (s * .57, -y, h + .05), .055)
    for i in range(26):        # straw on the floor
        t, q = b.rng.uniform(0, math.pi), V((b.rng.uniform(-1, 1), b.rng.uniform(-.9, .9), .02))
        side = V((math.cos(t), math.sin(t), 0)) * .28
        b.tube("thatch", [q - side, q + side + Z * .03], .012, 3, False)
    return b


def cage_door():
    """Swings on its left edge, at the origin, and is 1.1 m wide."""
    b = Prop(224)
    for i in range(6):
        b.tube("bamboo", [(.07 + i * .19, 0, .06), (.07 + i * .19, 0, 1.92)], .034, 6)
    for z in (.18, 1.05, 1.84):
        pole(b, (-.02, -.05, z), (1.08, -.05, z), .040)
    b.tube("iron", [(1.0, -.08, 1.12), (1.1, -.10, 1.05), (1.12, -.05, .98), (1.0, -.10, .95), (.94, -.09, 1.03)], .018, 5)
    b.box("iron", (1.04, -.13, .98), (.11, .05, .13))
    return b


def thatch_roof(b, w, eaves, ridge, courses=8):
    """Straw in overlapping courses. eaves are (y, z) in front and behind, and the ridge is at y = 0."""
    r = b.rng
    columns = int(w / .22)
    for s, (ey, ez) in ((-1, eaves[0]), (1, eaves[1])):
        down = V((0, ey, ez - ridge))
        n = V((0, -s * (ez - ridge), abs(ey))).normalized()
        for c in range(courses):
            k0, k1 = max(c / courses - .05, 0), (c + 1) / courses
            grow = .05 * math.sin(math.pi * c / courses)
            for i in range(columns):
                x0, x1 = w * (i / columns - .5), w * ((i + 1) / columns - .5)
                low = k1 + r.uniform(-.018, .030)
                top = V((0, 0, ridge)) + down * k0
                end = V((0, 0, ridge)) + down * low
                a, e = top + n * (.05 + grow), end + n * (.20 + grow + r.uniform(-.02, .03))
                wild = r.uniform(-.03, .03)
                q = [V((x0, 0, 0)) + e, V((x1, 0, 0)) + e + Z * wild, V((x1, 0, 0)) + a, V((x0, 0, 0)) + a]
                lip = [V((x0 + .02, 0, 0)) + end - n * .02 + down.normalized() * -.05, V((x1 - .02, 0, 0)) + end - n * .02 + down.normalized() * -.05, q[1], q[0]]
                if s > 0:
                    q, lip = q[::-1], lip[::-1]
                shift = r.uniform(0, 3)
                uvs = [(p.x + shift, (V((p.x, 0, ridge)) - p).length) for p in q]
                b.poly(q, "thatch", uvs, [(n + V((r.uniform(-.14, .14), 0, 0)) + down.normalized() * .12).normalized()] * 4)
                b.poly(lip, "thatch", [(p.x + shift, p.z) for p in lip], [down.normalized()] * 4)
                if r.random() < .55:          # loose straws
                    x = r.uniform(x0, x1)
                    b.poly([V((x, 0, 0)) + e, V((x + .05, 0, 0)) + e, V((x + r.uniform(-.05, .09), 0, 0)) + e + down.normalized() * r.uniform(.10, .24) - Z * .03][:: 1 if s < 0 else -1], "thatch", None, [n] * 3)
        under = [(-w / 2, 0, ridge), (w / 2, 0, ridge), (w / 2, ey, ez), (-w / 2, ey, ez)]
        flat(b, "thatch", under[::-1] if s > 0 else under)
    for e in (-1, 1):                       # the cut ends of the straw
        for s, (ey, ez) in ((-1, eaves[0]), (1, eaves[1])):
            n = V((0, -s * (ez - ridge), abs(ey))).normalized() * .20
            q = [V((e * w / 2, 0, ridge)), V((e * w / 2, ey, ez)), V((e * w / 2, ey, ez)) + n, V((e * w / 2, 0, ridge + .22))]
            flat(b, "thatch", q, True)
    rows = []
    for i in range(int(w / .4) + 1):
        x = w * (i / int(w / .4) - .5)
        rows.append([(x, y * r.uniform(.92, 1.08), z + r.uniform(-.02, .02)) for y, z in ((-.52, ridge - .22), (-.36, ridge + .10), (0, ridge + .30), (.36, ridge + .10), (.52, ridge - .22))])
    b.grid("thatch", rows, flip=True)
    for i in range(int(w / 1.1) + 1):       # crossed poles hold the ridge down
        x = w * (i / int(w / 1.1) - .5) * .94
        for s in (-1, 1):
            pole(b, (x + s * .04, -s * .34, ridge + .62), (x + s * .04, s * .95, ridge - .95 * (ridge - eaves[0][1]) / abs(eaves[0][0]) + .24), .036, sides=5, step=.6)
    pole(b, (-w / 2 - .15, 0, ridge + .36), (w / 2 + .15, 0, ridge + .36), .05)


def stilt_hut():
    """A house on stilts with a verandah along the front. The origin is on its floor, 1.6 m above
    the ground, in the middle of the room of 8.4 x 4.6 m."""
    w, d, h, t, front, down = 8.4, 4.6, 2.35, .14, 1.9, -1.6
    parts = []
    windows = {"WallSouth": (-3.0, 2.7), "WallNorth": (-2.4, 2.4), "WallEast": (0,), "WallWest": (0,)}
    for name, angle, length, away in (("WallSouth", 0, w, d / 2), ("WallEast", 90, d, w / 2), ("WallNorth", 180, w, d / 2), ("WallWest", 270, d, w / 2)):
        b = Prop(231 + angle)
        holes = [(x - .5, x + .5, .95, 1.80) for x in windows[name]]
        if angle == 0:
            holes.append((-.65, .65, 0, 2.1))
        wall(b, "bamboo_mat", length, h, t, holes)
        if angle % 180:                      # gable
            for y in (-t / 2, t / 2):
                q = [(-d / 2 - .02, y, h), (d / 2 + .02, y, h), (0, y, 4.45)]
                flat(b, "bamboo_mat", q if y < 0 else q[::-1])
            for s in (-1, 1):
                pole(b, (s * d / 2, -t / 2 - .02, h), (0, -t / 2 - .02, 4.42), .05)
            pole(b, (0, -t / 2 - .04, h), (0, -t / 2 - .04, 4.4), .05)
        n = round(length / 1.05)
        for i in range(n + 1):
            x = length * (i / n - .5)
            if not any(o[0] - .06 < x < o[1] + .06 for o in holes):
                pole(b, (x, -t / 2 - .03, 0), (x, -t / 2 - .03, h), .048)
        for z in (.06, .90, h - .04):
            for x0, x1 in ([(-length / 2, length / 2)] if angle else [(-length / 2, -.65), (.65, length / 2)] if z < 2 else [(-length / 2, length / 2)]):
                pole(b, (x0, -t / 2 - .06, z), (x1, -t / 2 - .06, z), .042)
        for x0, x1, z0, z1 in holes:
            for x in (x0, x1):
                pole(b, (x, -t / 2 - .04, z0), (x, -t / 2 - .04, z1), .045)
            if z0 > 0:                        # a shutter of woven mats, propped open
                pole(b, (x0 - .08, -t / 2 - .06, z1 + .02), (x1 + .08, -t / 2 - .06, z1 + .02), .04)
                a, c = V((0, -t / 2 - .06, z1)), V((0, -t / 2 - .62, z1 - .42))
                q = [V((x0 - .04, 0, 0)) + c, V((x1 + .04, 0, 0)) + c, V((x1 + .04, 0, 0)) + a, V((x0 - .04, 0, 0)) + a]
                flat(b, "bamboo_mat", q, True)
                for p, e in ((q[0], q[1]), (q[0], q[3]), (q[1], q[2])):
                    b.tube("bamboo", [p, e], .022, 5)
                b.tube("bamboo", [(x1 - .1, -t / 2 - .04, z0), V((x1 - .1, 0, 0)) + c], .016, 4)
        parts.append((name + "-col", b, turn(angle) @ V((0, -away + t / 2, 0)), angle))
    # The floor and the verandah.
    b = Prop(236)
    y0, y1, x1 = -d / 2 - front, d / 2 + .25, w / 2 + .35
    n = int((y1 - y0) / .20)
    for i in range(n):
        y = y0 + (y1 - y0) * (i + .5) / n
        b.box("planks_grey", (b.rng.uniform(-.05, .05), y, -.04), (2 * x1 + b.rng.uniform(-.06, .10), (y1 - y0) / n - .012, .08), jitter=.003, grain=0)
    parts.append(("Floor", b, (0, 0, 0), 0))
    b = Prop(237)
    xs = [x1 * k for k in (-.95, -.48, 0, .48, .95)]
    for y in (y0 + .15, -d / 2, 0, d / 2):
        b.box("wood_dark", (0, y, -.18), (2 * x1 + .1, .14, .18), grain=0)
        for x in xs:
            b.tube("wood_dark", [(x, y, down - .5), (x + b.rng.uniform(-.03, .03), y, -.10)], [.11, .095], 7)
    for x in (xs[0], xs[-1]):
        b.box("wood_dark", (x, (y0 + y1) / 2, -.30), (.12, y1 - y0, .12), grain=1)
        for a, c in ((y0 + .15, -d / 2), (0, d / 2), (-d / 2, 0)):
            b.tube("wood_dark", [(x, a, down + .1), (x, c, -.3)], .045, 5)
    for a, c in zip(xs, xs[1:]):
        b.tube("wood_dark", [(a, y0 + .15, down + .15), (c, y0 + .15, -.3)], .045, 5)
    # The railing, open for the stairs in front and for a ladder at the left.
    def rail(p, q):
        p, q = V(p), V(q)
        n = max(round((q - p).length / 1.0), 1)
        for i in range(n + 1):
            c = p.lerp(q, i / n)
            pole(b, c - Z * .1, c + Z * .98, .045)
        for z in (.50, .92):
            pole(b, p + Z * z, q + Z * z, .036)
        for i in range(n):
            a, c = p.lerp(q, i / n), p.lerp(q, (i + 1) / n)
            b.tube("bamboo", [a + Z * .1, c + Z * .5], .02, 5)
    edge = y0 + .10
    rail((-x1 + .1, edge, 0), (1.35, edge, 0))
    rail((2.85, edge, 0), (x1 - .1, edge, 0))
    rail((x1 - .1, edge, 0), (x1 - .1, -d / 2, 0))
    rail((-x1 + .1, edge, 0), (-x1 + .1, edge + .55, 0))
    # Steps.
    run, m = 2.25, 8
    for i in range(m):
        k = (i + .5) / m
        b.box("planks_grey", (2.1, y0 - run * k, down * k - .02), (1.36, .30, .055), jitter=.004, grain=0)
    for s in (-1, 1):
        b.box("wood_dark", (2.1 + s * .66, y0 - run / 2, down / 2 - .10), (.07, math.hypot(run, down) + .1, .20), turn(math.degrees(math.atan2(-down, run)), "X"), grain=1)
        pole(b, (2.1 + s * .72, y0 - run, down - .2), (2.1 + s * .72, y0 - run, down + .95), .045)
        pole(b, (2.1 + s * .72, y0 - run, down + .90), (2.1 + s * .72, y0 + .05, .92), .036)
    parts.append(("Frame", b, (0, 0, 0), 0))
    b = Prop(238)
    # People walk on smooth shapes. The slope passes just above the edge of the floor and comes down
    # behind it: they would get stuck at an edge that sticks out.
    b.poly([(-x1, y0, 0), (x1, y0, 0), (x1, y1, 0), (-x1, y1, 0)], "black")
    b.poly([(1.45, y0 - run, down), (2.75, y0 - run, down), (2.75, y0, .03), (1.45, y0, .03)], "black")
    b.poly([(1.45, y0, .03), (2.75, y0, .03), (2.75, y0 + .4, 0), (1.45, y0 + .4, 0)], "black")
    parts.append(("Ground-colonly", b, (0, 0, 0), 0))
    b = Prop(239)
    thatch_roof(b, w + 1.5, ((-d / 2 - 1.05, 1.92), (d / 2 + .85, 1.98)), 4.62)
    for x in (-w / 2 - .5, -1.4, 1.4, w / 2 + .5):
        for s, e in ((-1, -d / 2 - 1.0), (1, d / 2 + .8)):
            pole(b, (x, 0, 4.50), (x, e, 1.92), .045)
    parts.append(("Roof-col", b, (0, 0, 0), 0))
    return parts


def sheets(b, corners, columns, rows, lift=.02, materials=("corrugated", "tin_rust")):
    """A roof of corrugated sheets, a little out of line. corners: front left, front right, back right, back left."""
    a, c, d, e = [V(p) for p in corners]
    r = b.rng
    at = lambda u, v: a.lerp(c, u).lerp(e.lerp(d, u), v)
    n = (c - a).cross(e - a).normalized()
    for j in range(rows):
        for i in range(columns):
            u0, u1, v0, v1 = i / columns - .012, (i + 1) / columns + .012, j / rows - .03, (j + 1) / rows
            up = n * (lift * (j + 1) + .012 * (i % 2))
            jig = [n * r.uniform(-.012, .018) + (c - a).normalized() * r.uniform(-.02, .02) + (e - a).normalized() * r.uniform(-.04, .04) for _ in range(4)]
            q = [at(u0, v0) + up + jig[0], at(u1, v0) + up + jig[1], at(u1, v1) + up + jig[2], at(u0, v1) + up + jig[3]]
            flat(b, r.choice(materials), q, True)


def tin_shed():
    """A tool shed of old planks with a tin roof, 2.6 x 2.2 m."""
    b = Prop(241)
    r = b.rng
    w, d = 2.6, 2.2
    for s, y in ((-1, -d / 2), (1, d / 2)):
        n = 15
        high = 2.25 if s < 0 else 1.85
        for i in range(n):
            x = w * ((i + .5) / n - .5)
            if s < 0 and .15 < x < 1.0:
                continue
            b.box("planks_grey", (x, y + r.uniform(-.01, .01), high / 2 + r.uniform(-.03, 0)), (w / n - .012, .035, high), jitter=.006, grain=2)
    for s in (-1, 1):
        n = 13
        for i in range(n):
            y = d * ((i + .5) / n - .5)
            high = 2.25 - .40 * (y / d + .5)
            b.box("planks_grey", (s * w / 2, y, high / 2), (.035, d / n - .012, high), jitter=.006, grain=2)
    for i in range(5):                       # the door, ajar
        b.box("planks_grey", (.28 + i * .165 - .05, -d / 2 - .06 - i * .05, 1.0), (.155, .03, 1.95), turn(-17), .004, grain=2)
    for z in (.4, 1.6):
        b.box("wood_dark", (.56, -d / 2 - .19, z), (.84, .03, .10), turn(-17), grain=0)
    flat(b, "dark", [(.15, -d / 2 + .02, 0), (1.0, -d / 2 + .02, 0), (1.0, -d / 2 + .02, 2.1), (.15, -d / 2 + .02, 2.1)])
    for x in (-w / 2, .12, 1.03, w / 2):
        b.box("wood_dark", (x, -d / 2 - .03, 1.12), (.08, .07, 2.25), grain=2)
    sheets(b, [(-w / 2 - .22, -d / 2 - .35, 2.36), (w / 2 + .22, -d / 2 - .35, 2.36), (w / 2 + .22, d / 2 + .25, 1.86), (-w / 2 - .22, d / 2 + .25, 1.86)], 4, 2)
    b.box("wood_dark", (-.9, -d / 2 - .10, 1.4), (.05, .04, 1.5), turn(8, "Y"), grain=2)
    b.tube("iron", [(-.80, -d / 2 - .12, .5), (-.80, -d / 2 - .16, .16)], [.12, .10], 4)
    return b


def mast(b, x, y, z, high, wide=.55):
    """A lattice mast with three legs' worth of struts on four, and its aerials."""
    leg = lambda sx, sy, k: V((x + sx * wide / 2 * (1 - .80 * k), y + sy * wide / 2 * (1 - .80 * k), z + high * k))
    ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for s in ring:
        b.tube("iron", [leg(*s, 0), leg(*s, 1)], .022, 5)
    n = 9
    for i in range(n):
        for p, q in zip(ring, ring[1:] + ring[:1]):
            b.tube("iron", [leg(*p, i / n), leg(*q, (i + 1) / n)], .010, 4, False)
            b.tube("iron", [leg(*p, i / n), leg(*q, i / n)], .010, 4, False)
    top = V((x, y, z + high))
    b.tube("iron", [top - Z * .2, top + Z * 1.5], [.02, .008], 5)
    for q, length in ((.35, .85), (.7, .65), (1.0, .45)):
        b.tube("iron", [top + V((-length, 0, q)), top + V((length, 0, q))], .009, 4)
    return top


def radio_shack():
    """A shelter of planks with a tin roof and a mast, open at the front. 5.6 x 3.8 m."""
    w, d, t, low, high = 5.6, 3.8, .10, 2.35, 3.05
    parts = []
    for name, angle, length, away in (("WallEast", 90, d, w / 2), ("WallNorth", 180, w, d / 2), ("WallWest", 270, d, w / 2)):
        b = Prop(250 + angle)
        hole = [(-.45, .45, 1.15, 1.85)] if angle == 90 else [(1.0, 1.9, 1.15, 1.85)] if angle == 180 else []
        wall(b, "planks_wall", length, low, t, hole)
        n = int(length / .24)
        for i in range(n):
            x = length * ((i + .5) / n - .5)
            top = high if angle == 180 else low + (high - low) * (x / length + .5 if angle == 90 else .5 - x / length)
            if not any(o[0] - .05 < x < o[1] + .05 for o in hole):
                b.box("planks_grey", (x, -t / 2 - .012, top / 2 + b.rng.uniform(-.02, .01)), (length / n - .014, .03, top), jitter=.005, grain=2)
            else:
                b.box("planks_grey", (x, -t / 2 - .012, .57), (length / n - .014, .03, 1.14), jitter=.005, grain=2)
                b.box("planks_grey", (x, -t / 2 - .012, (1.86 + top) / 2), (length / n - .014, .03, top - 1.86), jitter=.005, grain=2)
        if angle % 180:
            q = [(-length / 2, t / 2, low), (length / 2, t / 2, low), (length / 2 if angle == 90 else -length / 2, t / 2, high)]
            flat(b, "planks_wall", q if angle == 270 else q[::-1], True)
        else:
            flat(b, "planks_wall", [(-length / 2, t / 2, low), (length / 2, t / 2, low), (length / 2, t / 2, high), (-length / 2, t / 2, high)], True)
        for x0, x1, z0, z1 in hole:
            for z in (z0, z1):
                b.box("wood_dark", ((x0 + x1) / 2, -t / 2 - .04, z), (x1 - x0 + .16, .07, .08), grain=0)
        parts.append((name + "-col", b, turn(angle) @ V((0, -away + t / 2, 0)), angle))
    b = Prop(255)                          # a counter in front and the doorway beside it
    wall(b, "planks_wall", 2.9, 1.02, t)
    for i in range(12):
        b.box("planks_grey", (2.9 * ((i + .5) / 12 - .5), -t / 2 - .012, .50), (2.9 / 12 - .014, .03, 1.0), jitter=.005, grain=2)
    b.box("wood_dark", (0, -.08, 1.05), (3.0, .42, .06), grain=0)
    parts.append(("WallSouth-col", b, (1.30, -d / 2 + t / 2, 0), 0))
    b = Prop(256)
    for x in (-w / 2 + .06, -.18, w / 2 - .06):
        b.box("wood_dark", (x, -d / 2 + .05, low / 2), (.13, .13, low), grain=2)
    b.box("wood_dark", (0, -d / 2 + .05, low - .02), (w + .3, .12, .14), grain=0)
    n = 14                                 # duckboards
    for i in range(n):
        b.box("planks_grey", (0, d * ((i + .5) / n - .5) * .95, .022), (w - .2, d / n - .03, .04), jitter=.004, grain=0)
    parts.append(("Frame", b, (0, 0, 0), 0))
    b = Prop(257)
    x, f, k = w / 2 + .35, -d / 2 - .75, d / 2 + .30
    slope = (high - low) / d
    corners = [(-x, f, low + slope * (f + d / 2) + .10), (x, f, low + slope * (f + d / 2) + .10), (x, k, high + slope * .3 + .10), (-x, k, high + slope * .3 + .10)]
    sheets(b, corners, 7, 3)
    for y in (f + .15, -d / 2, 0, d / 2):
        b.box("wood_dark", (0, y, low + slope * (y + d / 2) + .02), (2 * x - .1, .09, .10), grain=0)
    for s in (-1, 1):
        for y in (-1.2, .6):
            sandbag(b, (s * 1.9 + y * .3, y, low + slope * (y + d / 2) + .24), 15 * s + y * 20, (.5, .3, .14))
    top = mast(b, .9, .35, low + slope * 2.2, 4.6)
    for p in ((-x + .1, f + .2, corners[0][2]), (x - .1, f + .2, corners[1][2]), (x - .1, k - .1, corners[2][2]), (-x + .1, k - .1, corners[3][2])):
        b.tube("wire", [top - Z * .7, p], .009, 4, False)
    b.tube("iron", [(2.5, 1.5, high), (2.5, 1.5, high + 2.4)], [.03, .012], 5)
    parts.append(("Roof-col", b, (0, 0, 0), 0))
    return parts


def junction_box():
    """Where the cables of the camp meet: a post with a grey box, facing the front."""
    b = Prop(258)
    b.tube("wood_dark", [(0, .12, -.3), (0, .12, 2.9)], [.09, .075], 8)
    b.box("wood_dark", (0, .10, 2.65), (.9, .09, .09), grain=0)
    for x in (-.38, -.15, .15, .38):
        b.tube("cream", [(x, .10, 2.70), (x, .10, 2.76), (x, .10, 2.82)], [.035, .045, .03], 8)
        b.tube("wire", [(x, .10, 2.74), (x * .4, .02, 2.2), (x * .25, -.03, 1.50)], .010, 4, False)
    b.box("paint_grey", (0, -.02, 1.25), (.46, .20, .58))
    b.box("iron", (0, -.13, 1.25), (.40, .02, .50))
    b.box("brass", (.15, -.15, 1.25), (.03, .03, .09))
    b.tube("wire", [(-.1, -.02, .96), (-.12, .03, .4), (-.35, .1, .02), (-.9, .3, .02)], .014, 4, False)
    return b


# --- River ---

def rope_bridge():
    """Planks on ropes between two pairs of posts, 14 m long along X and 1.7 m wide. The river has
    12.8 m; beyond that the planks lie on the ground."""
    b, n = Prop(261), 50
    half, sag, free = 7.0, .55, 6.4
    z = lambda x: .02 - sag * max(1 - (x / free) ** 2, 0)
    for i in range(n):
        x = 2 * half * ((i + .5) / n - .5)
        lean = turn(-math.degrees(math.atan(2 * sag * x / free ** 2)) if abs(x) < free else 0, "Y") @ turn(b.rng.uniform(-1.6, 1.6))
        b.box("planks_grey", (x, b.rng.uniform(-.04, .04), z(x) - .03), (2 * half / n - .02, 1.60 + b.rng.uniform(-.08, .10), .055), lean, .004, grain=1)
    deck = b
    b = Prop(262)
    for s in (-1, 1):
        line = lambda y, up, extra=0: [(x, s * y, z(x) * (1 + extra) + up) for x in [half * (i / 8 - 1) for i in range(17)]]
        b.tube("rope", line(.72, -.08), .030, 5, False)
        b.tube("rope", line(.88, 1.02, .55), .032, 5, False)
        b.tube("rope", line(.86, .52, .30), .020, 5, False)
        for i in range(27):
            x = half * (i / 13 - 1) * .985
            b.tube("rope", [(x, s * .80, z(x) - .05), (x, s * .88, z(x) * 1.55 + 1.02)], .011, 4, False)
        for e in (-1, 1):
            p = V((e * (half + .15), s * .92, 0))
            b.tube("wood_dark", [p - Z * 1.6, p + Z * 1.45], [.15, .13], 9)
            for q in (1.02, .52, .06):
                b.tube("rope", [p + Z * (q - .07), p + Z * (q + .07)], .155, 9, False)
            b.tube("rope", [p + Z * 1.05, p + V((e * 1.7, s * .35, .02))], .028, 5, False)
            b.tube("wood_dark", [p + V((e * 1.72, s * .36, -.3)), p + V((e * 1.62, s * .33, .28))], .05, 6)
    for e in (-1, 1):
        b.box("wood_dark", (e * (half + .10), 0, -.10), (.28, 2.0, .20), grain=1)
    walk = Prop()
    xs = [half * (i / 20 - 1) for i in range(41)]
    walk.grid("black", [[(x, s * .78, z(x)) for x in xs] for s in (-1, 1)])
    return [("Deck", deck, (0, 0, 0), 0), ("Ropes", b, (0, 0, 0), 0), ("Walk-colonly", walk, (0, 0, 0), 0)]


def river_boat():
    """A motor launch with a small cabin, 8.6 m long. The bow points to the front and the waterline is at the origin."""
    b = Prop(265)
    st = [(-4.5, .04, 1.45, .02, .85, .75), (-3.9, .50, 1.28, .20, .38, .0), (-2.9, .95, 1.08, .62, .16, -.32), (-1.3, 1.28, .90, 1.02, .04, -.42), (.8, 1.38, .82, 1.16, 0, -.40), (2.6, 1.32, .82, 1.10, 0, -.32), (4.1, 1.16, .88, .96, .02, -.24)]
    hull(b, st, "rust", "hull_blue")
    y, k, dz, c, cz, keel = st[-1]
    flat(b, "hull_blue", [(-c, y, cz), (-k, y, dz), (k, y, dz), (c, y, cz)][::-1])
    flat(b, "rust", [(-c, y, cz), (c, y, cz), (0, y, keel)][::-1])
    for s in (-1, 1):
        b.tube("wood", [(s * p[1], p[0], p[2] + .01) for p in st], .055, 6)
        b.tube("wood_dark", [(s * (p[1] * .86 + p[3] * .14 + .02), p[0], p[2] - .22) for p in st[1:]], .03, 5)
        inside = [(s * (p[1] - .10), p[0], p[2] - .02) for p in st[2:]]        # the hull seen from inside
        for p, q in zip(inside, inside[1:]):
            face = [p, q, (q[0] * .9, q[1], .22), (p[0] * .9, p[1], .22)]
            flat(b, "planks_grey", face if s < 0 else face[::-1])
    for p, q in zip(st[:3], st[1:3]):          # foredeck
        flat(b, "deck", [(-p[1], p[0], p[2]), (p[1], p[0], p[2]), (q[1], q[0], q[2]), (-q[1], q[0], q[2])])
    for i in range(13):                        # bottom boards
        b.box("planks_grey", (-1.02 + i * .17, .75, .20), (.16, 6.6, .04), jitter=.003, grain=1)
    flat(b, "planks_grey", [(-1.05, 4.05, .2), (1.05, 4.05, .2), (1.1, 4.05, .86), (-1.1, 4.05, .86)])
    # Cabin.
    house = lambda z, grow=0.0: [(x, y, z) for x, y in ((-.72 - grow, -2.7 - grow), (.72 + grow, -2.7 - grow), (1.0 + grow, -1.0 + grow), (-1.0 - grow, -1.0 + grow))]
    solid(b, "whitewash", house(.85), house(1.28), top=False)
    solid(b, "dark_glass", house(1.28, -.03), house(1.68, -.05), top=False)
    for p, q in zip(house(1.28), house(1.70, -.02)):
        b.tube("whitewash", [p, q], .045, 5, False)
    for x, y in ((0, -2.72), (.88, -1.8), (-.88, -1.8)):
        b.tube("whitewash", [(x, y, 1.28), (x, y, 1.7)], .035, 5, False)
    rows = []
    for i in range(5):
        y = -2.95 + 2.15 * i / 4
        a = .86 + .30 * i / 4
        rows.append([(a * x, y, 1.68 + .26 * (1 - x * x) - .04 * (i == 0)) for x in (-1, -.8, -.45, 0, .45, .8, 1)])
    b.grid("canvas_olive", rows)
    b.grid("canvas_olive", rows, flip=True)
    solid(b, "planks_wall", [(-.98, -1.0, .2), (.98, -1.0, .2), (.98, -.94, .2), (-.98, -.94, .2)], [(-.98, -1.0, 1.3), (.98, -1.0, 1.3), (.98, -.94, 1.3), (-.98, -.94, 1.3)])
    b.tube("iron", [(.35, -.86, 1.1), (.35, -.78, 1.14)], .19, 14)
    # Benches, the engine under its box, a gun and stores.
    for s in (-1, 1):
        b.box("wood", (s * .98, 1.6, .58), (.36, 3.6, .05), jitter=.003, grain=1)
        for y in (.1, 1.5, 3.0):
            b.box("wood_dark", (s * .98, y, .40), (.30, .06, .34))
    solid(b, "wood", rect(.72, 1.15, .22, 0, 1.0), rect(.70, 1.12, .72, 0, 1.0))
    b.box("wood_dark", (0, 1.0, .75), (.80, 1.24, .05), grain=1)
    b.tube("rust", [(.22, 1.35, .75), (.22, 1.35, 1.25), (.22, 1.45, 1.32)], .035, 7)
    b.box("wood", (0, 3.7, .60), (1.9, .5, .05), jitter=.003, grain=0)
    drum(b, (.40, 2.7, .22), "metal_green")
    crate(b, (.6, .45, .38), (-.35, 2.75, .22), 12)
    machine_gun_at(b, V((0, -3.45, 1.22)), 0, .52)
    b.tube("iron", [(0, 4.1, 1.3), (0, 4.45, 1.25), (0, 4.42, -.3)], .025, 6)
    for i, y in enumerate((-1.6, .6, 2.8)):
        c = V((-1.40 if i else -1.24, y, .42))
        b.tube("rubber", [c + V((0, math.cos(t) * .24, math.sin(t) * .24)) for t in [math.tau * k / 14 for k in range(15)]], .075, 7, False)
        b.tube("rope", [c + Z * .3, c + V((.12, 0, .52))], .012, 4, False)
    return b


def fuel_drums():
    """Two drums, one with a hand pump and a hose, and a can. Facing the front."""
    b = Prop(266)
    drum(b, (-.32, 0, 0), "metal_green")
    drum(b, (.34, .06, 0), "rust")
    b.tube("iron", [(-.32, -.10, .86), (-.32, -.10, 1.22)], .035, 8)
    b.tube("iron", [(-.32, -.10, 1.18), (-.20, -.28, 1.26)], .016, 6)
    b.tube("iron", [(-.44, -.10, 1.10), (-.32, -.10, 1.12)], .025, 6)
    b.tube("rubber", [(-.44, -.10, 1.10), (-.62, -.14, 1.02), (-.66, -.20, .55), (-.56, -.40, .22), (-.30, -.52, .30)], .020, 6)
    b.box("metal_green", (-.18, -.50, .17), (.32, .15, .34))
    b.tube("iron", [(-.26, -.50, .36), (-.10, -.50, .36)], .012, 5)
    return b


# --- Soldiers' things ---

def machine_gun_at(b, c, angle, high):
    """An air-cooled heavy machine gun on a post or tripod, with its muzzle to the front."""
    m = turn(angle)
    q = lambda x, y, z: c + m @ V((x, y, z))
    b.tube("iron", [q(0, .28, high), q(0, -.22, high)], .055, 8)
    b.box("iron", q(0, .18, high - .02), (.09, .42, .16), m)
    b.tube("black", [q(0, -.22, high), q(0, -.62, high + .01), q(0, -.98, high + .02)], [.052, .045, .020], 9)
    for i in range(9):
        b.tube("iron", [q(0, -.24 - i * .045, high), q(0, -.262 - i * .045, high)], .064, 9)
    b.tube("black", [q(0, -.98, high + .02), q(0, -1.05, high + .02)], .030, 7)
    b.box("brass", q(.20, .05, high + .01), (.30, .10, .012), m)
    for s in (-1, 1):
        b.tube("iron", [q(s * .03, .36, high), q(s * .09, .44, high - .10), q(s * .09, .44, high - .20)], .014, 5)
    b.tube("iron", [q(0, 0, high - .08), q(0, 0, 0)], [.045, .055], 8)


def machine_gun():
    b = Prop(271)
    c = V((0, 0, 0))
    machine_gun_at(b, V((0, 0, .32)), 0, .58)
    for t in (90, 215, 325):
        d = turn(t) @ V((1, 0, 0))
        b.tube("iron", [c + Z * .55, c + d * .38 + Z * .34, c + d * .78 + Z * .02], [.035, .030, .028], 6)
        b.box("iron", c + d * .80 + Z * .02, (.16, .10, .03), turn(t))
    b.box("paint_olive", (.42, .30, .11), (.36, .20, .22), turn(20))
    b.box("paint_olive", (.50, -.02, .11), (.36, .20, .22), turn(-12))
    return b


def campfire():
    """Stones around burning logs, with a pot hanging above."""
    b = Prop(272)
    r = b.rng
    b.tube("black", [(0, 0, -.02), (0, 0, .03)], [.62, .50], 14)
    for i in range(13):
        t = math.tau * i / 13
        c = V((math.cos(t) * .60, math.sin(t) * .60, .07))
        s = r.uniform(.11, .15)
        b.tube("stone", [c - Z * s * .7, c - Z * s * .2, c + Z * s * .4, c + Z * s * .8], [s * .7, s, s * .8, s * .3], 6)
    for i in range(7):
        t = math.tau * i / 7 + .3
        out = V((math.cos(t), math.sin(t), 0))
        b.tube("bark", [out * .48 + Z * .06, out * .05 + Z * .30], [.050, .040], 6)
        b.tube("ember", [out * .16 + Z * .235, out * .04 + Z * .315], [.045, .042], 6)
    for i in range(3):
        t = math.tau * i / 3 + .2
        b.tube("bamboo", [(math.cos(t) * .85, math.sin(t) * .85, 0), (math.cos(t) * -.06, math.sin(t) * -.06, 1.42)], .024, 5)
    b.tube("wire", [(0, 0, 1.32), (0, 0, .86)], .008, 4, False)
    b.tube("black", [(0, 0, .56), (0, 0, .60), (0, 0, .78), (0, 0, .80)], [.10, .16, .17, .18], 12)
    return b


def log_seat():
    b = Prop(273)
    b.tube("bark", [(-.55, 0, .20), (-.2, .02, .21), (.55, -.02, .20)], [.20, .21, .19], 10, False)
    for s in (-1, 1):
        b.tube("wood", [(s * .54, -.0, .20), (s * .56, -.0, .20)], .19, 10)
    return b


def wire_fence():
    """Four metres of chain-link between wooden posts, 2.2 m high."""
    b = Prop(274)
    for x in (-2, 2):
        b.tube("wood_dark", [(x, 0, -.4), (x, 0, 2.35)], [.075, .065], 7)
    rows = [[(4 * (i / 8 - .5), .035 * math.sin(i * 1.7 + j), 2.15 * j / 3 + .02) for i in range(9)] for j in range(4)]
    b.grid("chain_link", rows)
    b.grid("chain_link", rows, flip=True)
    for z in (.05, 1.1, 2.16):
        b.tube("wire", [(-2, 0, z), (0, .02, z - .03), (2, 0, z)], .010, 4, False)
    return b


def tank():
    """A light tank of about seven tons, 4.4 m long and 2.1 m wide. No markings."""
    b = Prop(276)
    p = "camo_paint"
    # Hull: a narrow lower part between the tracks and a wider upper part above them.
    solid(b, p, [(-.62, -1.9, .42), (.62, -1.9, .42), (.62, 1.95, .42), (-.62, 1.95, .42)], [(-.62, -2.12, .82), (.62, -2.12, .82), (.62, 2.08, .95), (-.62, 2.08, .95)], bottom=True)
    solid(b, p, [(-.66, -2.05, .90), (.66, -2.05, .90), (.98, 1.98, .90), (-.98, 1.98, .90)], [(-.62, -1.30, 1.12), (.62, -1.30, 1.12), (.94, 1.90, 1.12), (-.94, 1.90, 1.12)])
    body = [[(-.60, -1.18, 1.10), (.60, -1.18, 1.10), (.92, -.80, 1.10), (.98, .1, 1.10), (.94, 1.25, 1.10), (-.94, 1.25, 1.10), (-.98, .1, 1.10), (-.92, -.80, 1.10)],
            [(-.55, -1.02, 1.52), (.55, -1.02, 1.52), (.80, -.70, 1.52), (.84, .1, 1.52), (.80, 1.0, 1.50), (-.80, 1.0, 1.50), (-.84, .1, 1.52), (-.80, -.70, 1.52)]]
    solid(b, p, *body)
    solid(b, p, [(-.80, 1.0, 1.10), (.80, 1.0, 1.10), (.80, 1.95, 1.10), (-.80, 1.95, 1.10)], [(-.76, 1.0, 1.42), (.76, 1.0, 1.42), (.72, 1.86, 1.28), (-.72, 1.86, 1.28)])
    for i in range(6):
        b.box("black", (-.45 + i * .18, 1.42, 1.375), (.07, .60, .03), turn(-9, "X"))
    # Rounded housing for the machine gun in the hull, a hatch and lamps.
    b.tube(p, [(-.34, -.92, 1.32), (-.34, -1.12, 1.32), (-.34, -1.22, 1.32)], [.24, .22, .12], 14)
    b.tube("black", [(-.34, -1.18, 1.32), (-.34, -1.62, 1.31)], [.035, .022], 8)
    b.box(p, (.34, -1.12, 1.36), (.40, .06, .22), turn(-14, "X"))
    b.box("black", (.34, -1.16, 1.38), (.26, .02, .03))
    for s in (-1, 1):
        b.tube("paint_grey", [(s * .44, -1.82, 1.06), (s * .44, -1.94, 1.06)], [.06, .09], 10)
    # Turret, a little to the left, with a short gun.
    t, m = V((-.12, .05, 0)), turn(16)
    ring = lambda r, z, y=0.0: [t + m @ V((math.cos(a) * r, math.sin(a) * r + y, z)) for a in [math.tau * i / 14 for i in range(14)]]
    solid(b, p, ring(.60, 1.50), ring(.56, 1.98), ring(.46, 2.05, .02))
    c = t + m @ V((.18, .16, 0))
    b.tube(p, [c + Z * 2.02, c + Z * 2.26, c + Z * 2.30], [.27, .25, .18], 14)
    for a in range(0, 360, 60):
        b.box("black", c + turn(a) @ V((0, -.255, 2.14)), (.14, .02, .03), turn(a))
    q = lambda x, y, z: t + m @ V((x, y, z))
    b.box(p, q(.10, -.58, 1.78), (.38, .16, .32), m)
    b.tube("camo_paint", [q(.10, -.60, 1.78), q(.10, -.78, 1.78), q(.10, -1.60, 1.81), q(.10, -1.66, 1.81)], [.085, .062, .042, .055], 10)
    b.tube("dark", [q(.10, -1.655, 1.81), q(.10, -1.665, 1.81)], .032, 10)
    b.tube("black", [q(-.18, .54, 1.80), q(-.30, .98, 1.83)], [.035, .02], 8)
    # Tracks: a belt around the wheels.
    path = [(-1.95, .98), (-1.60, 1.06), (0, 1.02), (1.55, 1.06), (1.92, .92), (2.05, .70), (1.88, .46), (1.45, .10), (1.25, .03), (0, .02), (-1.2, .03), (-1.42, .10), (-1.98, .50), (-2.14, .74)]
    dense = []
    for i, a in enumerate(path):
        e = path[(i + 1) % len(path)]
        n = max(int(math.hypot(e[0] - a[0], e[1] - a[1]) / .13), 1)
        dense += [(a[0] + (e[0] - a[0]) * k / n, a[1] + (e[1] - a[1]) * k / n) for k in range(n)]
    for s in (-1, 1):
        x = s * .86
        for i, a in enumerate(dense):
            e = dense[(i + 1) % len(dense)]
            y, z, angle = (a[0] + e[0]) / 2, (a[1] + e[1]) / 2, math.degrees(math.atan2(e[1] - a[1], e[0] - a[0]))
            b.box("track", (x, y, z), (.27, .115, .035), turn(angle, "X"))
            if i % 2:
                b.box("track", (x, y, z), (.09, .05, .10), turn(angle, "X"))
        for y, z, r in ((-1.88, .72, .25), (1.80, .70, .25)):
            wheel(b, (x, y, z), r, .16, p)
        for y in (-1.10, -.42, .42, 1.10):
            wheel(b, (x, y, .30), .265, .20, p)
        for y in (-.76, .76):                  # bogies and the long spring between them
            b.box(p, (x + s * .10, y, .55), (.07, .80, .12))
            b.box(p, (x + s * .10, y, .70), (.07, .16, .28))
        b.tube("iron", [(x + s * .08, -.70, .80), (x + s * .08, .70, .80)], .07, 10)
        for y in (-.65, .65):
            wheel(b, (x, y, .92), .085, .14, p)
        flat(b, p, [(s * .66, -2.15, 1.10), (s * 1.04, -2.15, 1.10), (s * 1.04, 1.98, 1.10), (s * .66, 1.98, 1.10)][:: s], True)
        flat(b, p, [(s * .66, -2.42, .92), (s * 1.04, -2.42, .92), (s * 1.04, -2.15, 1.10), (s * .66, -2.15, 1.10)][:: s], True)
        flat(b, p, [(s * 1.04, -2.15, 1.10), (s * 1.04, 1.98, 1.10), (s * 1.04, 1.98, 1.05), (s * 1.04, -2.15, 1.05)][:: s], True)
    # Exhaust, tools and stowage.
    b.tube("rust", [(1.0, .75, 1.22), (1.0, 1.75, 1.22), (1.0, 1.98, 1.22)], [.09, .09, .03], 10)
    b.box("wood", (-.88, 1.2, 1.20), (.05, 1.1, .05), grain=1)
    b.box("iron", (-.88, .55, 1.20), (.16, .26, .03))
    b.box("canvas_olive", (-.2, 1.98, 1.32), (1.0, .26, .24), jitter=.02)
    b.tube("rope", [(.62, 2.12, .80), (.3, 2.16, .62), (-.3, 2.16, .60), (-.62, 2.12, .80)], .022, 5)
    return b


# --- Pictures ---

def leaf_pictures():
    """Sprays of bamboo leaves, a palm frond and a single big leaf."""
    rng = random.Random(15)
    size = 512
    image = np.zeros((size, size, 4), np.float32)
    for i in range(46):                   # twigs with a fan of leaves at their tips
        k = i / 46
        t, d = rng.uniform(0, math.tau), size * .36 * math.sqrt(rng.random())
        x, y, way = size / 2 + d * math.cos(t), size / 2 + d * math.sin(t), t + rng.uniform(-1.0, 1.0)
        g = .50 + .60 * k + rng.uniform(-.12, .12)
        dry = rng.random() < .08
        colour = (.50 * g, .42 * g, .18 * g) if dry else (.29 * g + rng.uniform(0, .07), .42 * g, .13 * g)
        stamp(image, x - math.cos(way) * 40, y - math.sin(way) * 40, 46, 1.7, way, (.34, .36, .16))
        for j in range(6):
            stamp(image, x - math.cos(way) * j * 5, y - math.sin(way) * j * 5, rng.uniform(46, 72), rng.uniform(4.2, 5.8), way + (j - 2.5) * .30 + rng.uniform(-.1, .1), colour)
    save(image, "bamboo_leaves")

    image = np.zeros((size, size, 4), np.float32)
    leaflets = []
    for i in range(66):
        k = .03 + .95 * i / 65
        for s in (-1, 1):
            leaflets.append((k, s))
    for k, s in leaflets:
        length = size * .52 * min(1, (k + .10) / .26) ** .7 * min(1, (1.12 - k) / .55) ** .6
        g = rng.uniform(.72, 1.12) * (.85 + .3 * k)
        a = s * (1.12 - .62 * k) + rng.uniform(-.07, .07)
        length = min(length, size * .49 / abs(math.sin(a)))
        stamp(image, size * k, size / 2, length, 7.4, a, (.25 * g, .37 * g, .11 * g))
    y, x = np.mgrid[0:size, 0:size]
    rib = np.abs(y - size / 2) < 5.5 * (1.15 - x / size)
    image[rib] = (.46, .45, .22, 1)
    save(image, "palm")

    image = np.zeros((size, size, 4), np.float32)
    u, v = (x + .5) / size, ((y + .5) / size - .5) * 2
    half = np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .82), 0, 1) ** .62 * .96
    ribs = np.sin((u * 1.0 - np.abs(v) * .28) * 95)
    torn = np.zeros_like(u)
    for i in range(9):                    # tears along the ribs, as the wind makes them
        at, s, deep = rng.uniform(.25, .92), rng.choice((-1, 1)), rng.uniform(.35, .7)
        torn = np.maximum(torn, (np.abs(u - np.abs(v) * .28 - at) < .008 + .010 * np.abs(v)) * (v * s > deep))
    inside = (np.abs(v) < half) & (torn < .5)
    shade = (.86 + .10 * ribs + .10 * np.sin(u * 13 + 2) * .5) * (1.05 - .25 * np.abs(v) ** 3)
    for c, k in enumerate((.25, .41, .12)):
        image[..., c] = np.where(inside, k * shade, 0)
    edge = inside & (np.abs(v) > half - .05)
    image[edge, :3] = image[edge, :3] * .6 + np.array((.42, .36, .14)) * .4
    middle = inside & (np.abs(v) < .035 * (1.2 - u))
    image[middle, :3] = (.48, .54, .24)
    image[..., 3] = inside
    save(image, "broad_leaf")


def pattern_pictures():
    """A mesh of wire that can be repeated, and paint in three colours."""
    size = 256
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    image = np.zeros((size, size, 4), np.float32)
    cell = size / 4
    for sign in (1, -1):
        d = np.abs((x + sign * y) % cell - cell / 2)
        wire = d < 3.4
        light = 1.2 - d / 3.4 * .6
        for c, k in enumerate((.42, .41, .37)):
            image[..., c] = np.where(wire, k * light, image[..., c])
        image[..., 3] = np.where(wire, 1, image[..., 3])
    save(image, "chain_link")

    size = 512
    rng = np.random.default_rng(16)
    def blotches(cells):
        grid = rng.uniform(-1, 1, (cells, cells))
        t = np.arange(size) / size * cells
        i, f = t.astype(int), t % 1
        f = f * f * (3 - 2 * f)
        rows = grid[i] * (1 - f)[:, None] + grid[(i + 1) % cells] * f[:, None]
        return rows[:, i] * (1 - f) + rows[:, (i + 1) % cells] * f
    a, c = blotches(4) + .45 * blotches(9) + .18 * blotches(21), blotches(5) + .45 * blotches(11) + .18 * blotches(21)
    paint = np.ones((size, size, 4), np.float32)
    paint[..., :3] = (.40, .34, .19)
    paint[a > .12, :3] = (.23, .27, .14)
    paint[(c > .34) & (a <= .12), :3] = (.30, .19, .11)
    paint[..., :3] *= (1 + .06 * blotches(60) + .05 * blotches(128))[..., None]
    save(paint, "camo_paint")


PROPS = {"bamboo_01": lambda: bamboo_clump(201, 15, 8.2, 2.3), "bamboo_02": lambda: bamboo_clump(202, 11, 6.6, 1.9), "palm_01": lambda: palm(203, 6.6, 1.1), "palm_02": lambda: palm(205, 4.8, -.7), "palm_low": palm_low,
         "banana": banana, "undergrowth_01": lambda: undergrowth(207), "undergrowth_02": lambda: undergrowth(209), "banyan": banyan, "jungle_tree_01": lambda: jungle_tree(211, 12.5), "jungle_tree_02": lambda: jungle_tree(212, 10.0),
         "bamboo_fence": bamboo_fence, "bamboo_gate": bamboo_gate, "bamboo_cage": bamboo_cage, "cage_door": cage_door, "stilt_hut": stilt_hut, "tin_shed": tin_shed, "radio_shack": radio_shack, "junction_box": junction_box,
         "rope_bridge": rope_bridge, "river_boat": river_boat, "fuel_drums": fuel_drums, "machine_gun": machine_gun, "campfire": campfire, "log_seat": log_seat, "wire_fence": wire_fence, "tank": tank}

# As in harbour.py: (width, depth, height, x, y, z, angle).
SOLID = {"bamboo_01": [(1.5, 1.5, 3, 0, 0, 0, 0)], "bamboo_02": [(1.2, 1.2, 3, 0, 0, 0, 0)], "palm_01": [(.35, .35, 3, 0, 0, 0, 0)], "palm_02": [(.35, .35, 3, 0, 0, 0, 0)], "banyan": [(2.0, 2.0, 4, 0, 0, 0, 0), (1.9, 1.9, 1.2, 0, 0, 0, 45)],
         "bamboo_fence": [(4, .24, 2.2, 0, 0, 0, 0)], "bamboo_gate": [(1.95, .14, 2.1, .95, 0, 0, 0)],
         "bamboo_cage": [(.14, 2.5, 2.0, -1.3, 0, 0, 0), (.14, 2.5, 2.0, 1.3, 0, 0, 0), (2.7, .14, 2.0, 0, 1.2, 0, 0), (.75, .14, 2.0, -.95, -1.2, 0, 0), (.75, .14, 2.0, .95, -1.2, 0, 0)],
         "river_boat": [(2.6, 7.4, .9, 0, .3, 0, 0)], "machine_gun": [(.9, .9, .9, 0, 0, 0, 0)], "campfire": [(1.3, 1.3, .4, 0, 0, 0, 0)], "log_seat": [(1.1, .4, .4, 0, 0, 0, 0)],
         "wire_fence": [(4, .12, .3, 0, 0, 0, 0)], "tank": [(2.1, 4.2, 1.5, 0, 0, 0, 0), (1.2, 1.3, .8, -.1, 0, 1.5, 0)]}
