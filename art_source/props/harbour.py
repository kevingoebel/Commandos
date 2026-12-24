"""Models for the harbour: defences, vehicles, ships and quays. Built by build.py."""
from kit import *


def wheel(b, centre, r, w, paint="paint_olive"):
    """A tyre on an axle along X."""
    c = V(centre)
    at = lambda x: c + V((x, 0, 0))
    b.tube("rubber", [at(-w / 2), at(-w * .32), at(w * .32), at(w / 2)], [r * .90, r, r, r * .90], 18)
    for s in (-1, 1):
        b.tube(paint, [at(s * w * .45), at(s * (w / 2 + .012))], [r * .58, r * .54], 14)
        b.tube("iron", [at(s * w * .5), at(s * (w / 2 + .05))], [r * .20, r * .16], 8)


def fender(b, material, centre, r, x0, x1, start, stop, lip=.05):
    """A mudguard around an axle along X, between two angles measured from the front."""
    cy, cz = centre
    n = 9
    top = []
    for i in range(n + 1):
        t = math.radians(start + (stop - start) * i / n)
        top.append((cy - math.cos(t) * r, cz + math.sin(t) * r))
    outer, inner = [[(x1, y, z), (x0, y, z)] for y, z in top], [[(x0, y, z - .02), (x1, y, z - .02)] for y, z in top]
    for side in (outer, inner):
        for p, q in zip(side, side[1:]):
            points = [V(p[0]), V(q[0]), V(q[1]), V(p[1])]
            up = (points[1] - points[0]).cross(points[-1] - points[0])
            outward = V((0, (p[0][1] + q[0][1]) / 2 - cy, (p[0][2] + q[0][2]) / 2 - cz))
            if (up.dot(outward) < 0) == (side is outer):
                points.reverse()
            flat(b, material, points)
    for x in (x0, x1):
        for p, q in zip(top, top[1:]):
            flat(b, material, [(x, p[0], p[1]), (x, q[0], q[1]), (x, q[0], q[1] - lip), (x, p[0], p[1] - lip)], True)


def loft(b, material, sections, caps=True):
    """Flat faces between sections of equally many points, from front to back."""
    for p, q in zip(sections, sections[1:]):
        for i in range(len(p)):
            j = (i + 1) % len(p)
            flat(b, material, [p[i], p[j], q[j], q[i]])
    if caps:
        flat(b, material, sections[0][::-1])
        flat(b, material, sections[-1])


def hood(y, w, low, high, r=.12):
    """The outline of a bonnet or cab at y: straight sides and rounded shoulders."""
    a = w / 2
    points = [(-a, low), (a, low), (a, high - r)]
    points += [(a - r + r * math.cos(t), high - r + r * math.sin(t)) for t in (math.pi / 6, math.pi / 3, math.pi / 2)]
    points += [(-x, z) for x, z in points[:1:-1]]
    return [(x, y, z) for x, z in points[::-1]]


def tilt(b, y0, y1, w, low, high, bows, material="canvas_olive"):
    """A canvas cover on hoops, sagging between them."""
    rows, n = [], (bows - 1) * 4
    for i in range(n + 1):
        t = i / n
        sag = .045 * math.sin(math.pi * (i % 4) / 4) ** 2
        a, top = w / 2 - sag * .6, high - sag
        row = [(-a - .02, low), (-a, low + (top - low) * .35), (-a, low + (top - low) * .68)]
        row += [(-math.cos(k) * a, low + (top - low) * (.68 + .32 * math.sin(k))) for k in [math.pi / 2 * j / 4 for j in range(1, 4)]]
        row += [(0, top)]
        row += [(-x, z) for x, z in row[-2::-1]]
        rows.append([(x, y0 + (y1 - y0) * t, z) for x, z in row])
    b.grid(material, rows, flip=False)
    b.grid("dark", [[(x * .98, y, z - .01) for x, y, z in r] for r in rows], flip=True)
    front = rows[0]
    flat(b, material, front[::-1])
    return rows


def truck():
    """A three-tonner with a canvas cover."""
    b = Prop(51)
    p = "paint_olive"
    for x in (-.42, .42):
        b.box("iron", (x, 0, .66), (.09, 6.1, .17))
    for s in (-1, 1):
        wheel(b, (s * .82, -2.15, .47), .47, .24)
        wheel(b, (s * .76, 1.75, .47), .47, .40)
        fender(b, p, (-2.15, .50), .60, s * .56, s * 1.04, 4, 168)
        b.box(p, (s * .88, -1.02, .55), (.36, 1.35, .04))                         # running board
        b.box(p, (s * .80, 1.75, 1.0), (.46, 1.25, .03))
        b.tube("iron", [(s * .74, -2.78, 1.05), (s * .74, -2.95, 1.05)], [.09, .125], 14)
        b.tube("lit_glass" if False else "chalk", [(s * .74, -2.95, 1.05), (s * .74, -2.965, 1.05)], .11, 14)
        b.box("iron", (s * 1.10, -1.60, 1.70), (.02, .10, .20))                   # mirror
        b.tube("iron", [(s * .98, -1.62, 1.5), (s * 1.10, -1.62, 1.68)], .010, 5)
    b.box("iron", (0, -3.12, .62), (2.05, .09, .18))
    b.box("chalk", (.0, -3.17, .62), (.42, .01, .11))
    loft(b, p, [hood(-2.95, .74, .72, 1.42, .10), hood(-2.3, .86, .72, 1.50, .12), hood(-1.66, 1.12, .72, 1.58, .14)])
    b.box("dark", (0, -2.96, 1.05), (.60, .03, .56))
    for i in range(9):
        b.box(p, (-.28 + i * .07, -2.98, 1.05), (.022, .03, .56))
    b.box(p, (0, -2.985, 1.36), (.66, .05, .05))
    for s in (-1, 1):
        for i in range(6):
            b.box("dark", (s * (.445 + .012 * i), -2.45 + i * .10, 1.16), (.02, .035, .30))
    # Cab.
    solid(b, p, rect(1.86, 1.36, .70, 0, -1.02), rect(1.90, 1.36, 1.46, 0, -1.02), top=False)
    solid(b, "dark_glass", rect(1.78, 1.24, 1.46, 0, -1.02), rect(1.66, 1.08, 2.02, 0, -.98), top=False)
    for sx in (-1, 1):
        for y0, y1 in ((-1.68, -1.56), (-1.02, -1.02), (-.36, -.40)):
            b.tube(p, [(sx * .92, y0, 1.44), (sx * .86, y1, 2.05)], .045, 6, False)
    b.tube(p, [(0, -1.66, 1.44), (0, -1.54, 2.05)], .03, 6, False)
    solid(b, p, rect(1.80, 1.28, 2.00, 0, -.98), rect(1.86, 1.36, 2.06, 0, -.98), rect(1.72, 1.20, 2.15, 0, -.98), rect(1.3, .8, 2.19, 0, -.98), bottom=True)
    for s in (-1, 1):
        b.box("dark", (s * .955, -1.60, 1.08), (.01, .015, .72))
        b.box("dark", (s * .955, -.52, 1.08), (.01, .015, .72))
        b.box("iron", (s * .965, -.62, 1.34), (.03, .12, .025))
    # Load bed.
    b.box("planks_grey", (0, 1.42, 1.02), (2.16, 3.55, .10), grain=1)
    for s in (-1, 1):
        for z in (1.18, 1.40):
            b.box(p, (s * 1.06, 1.42, z), (.045, 3.55, .20), grain=1)
        for y in (-.30, .55, 1.42, 2.29, 3.12):
            b.box("iron", (s * 1.095, y, 1.29), (.03, .06, .52))
    for z in (1.18, 1.40):
        b.box(p, (0, 3.19, z), (2.16, .045, .20), grain=0)
        b.box(p, (0, -.35, z), (2.16, .045, .20), grain=0)
    rows = tilt(b, -.36, 3.20, 2.14, 1.48, 2.78, 5)
    back = [V(q) for q in rows[-1]]
    flat(b, "dark", [q + V((0, -.02, 0)) for q in back])
    b.grid("canvas_olive", [[(x, 3.215, z) for x in np.linspace(-.99, .99, 9)] for z in (2.72, 2.35)], flip=False)
    for y in (0.53, 1.42, 2.31):
        b.tube("rope", [(-1.09, y, 1.36), (-1.09, y, 1.56)], .012, 5)
        b.tube("rope", [(1.09, y, 1.36), (1.09, y, 1.56)], .012, 5)
    b.box("metal_green", (-.86, .15, .72), (.34, .55, .36))                       # toolbox
    b.box("metal_green", (.92, .12, .76), (.18, .36, .46))
    b.tube("iron", [(0, 2.95, .60), (0, 3.02, .60)], .30, 14)
    return b


def car():
    """A light open car with ribbed sides, its hood folded back."""
    b = Prop(52)
    p, half = "paint_olive", .62
    side = lambda points: [[(x, y, z) for y, z in points] for x in (half, -half)]
    def slab(points):
        a, c = side(points)
        flat(b, p, a)
        flat(b, p, c[::-1])
        for i in range(len(points)):
            j = (i + 1) % len(points)
            flat(b, p, [a[j], a[i], c[i], c[j]])
    slab([(-1.72, .44), (-.66, .34), (-.66, 1.02), (-.95, 1.00), (-1.66, .80)])
    slab([(.80, .34), (1.62, .46), (1.70, .74), (1.25, 1.02), (.80, 1.06)])
    b.box(p, (0, .07, .36), (1.24, 1.50, .05))
    for s in (-1, 1):
        b.box(p, (s * .61, .07, .67), (.035, 1.48, .66))
        for z in (.50, .62, .74):
            b.box(p, (s * .635, .07, z), (.03, 1.36, .035))
        b.box("dark", (s * .631, .07, .68), (.012, .018, .60))
        b.box("iron", (s * .645, -.05, .90), (.03, .10, .025))
        wheel(b, (s * .70, -1.18, .34), .34, .18)
        wheel(b, (s * .70, 1.12, .34), .34, .18)
        fender(b, p, (-1.18, .36), .45, s * .58, s * .84, 10, 160)
        fender(b, p, (1.12, .36), .45, s * .58, s * .84, 20, 172)
        b.box(p, (s * .73, -.03, .33), (.22, 1.52, .03))
        b.tube("iron", [(s * .70, -1.50, .84), (s * .70, -1.62, .84)], [.07, .10], 12)
        b.tube("chalk", [(s * .70, -1.62, .84), (s * .70, -1.63, .84)], .085, 12)
        # Seats.
        b.box("canvas_olive", (s * .29, -.18, .60), (.46, .46, .12))
        b.box("canvas_olive", (s * .29, .08, .84), (.46, .10, .46), turn(-10, "X"))
        b.tube("iron", [(s * .60, -.70, 1.02), (s * .56, -.60, 1.44)], .018, 6)
    b.box("canvas_olive", (0, .52, .58), (1.10, .42, .12))
    b.box("canvas_olive", (0, .74, .84), (1.10, .10, .46), turn(-8, "X"))
    for z in (0, 1):
        b.tube("iron", [(-.60 + .04 * z, -.70 + .10 * z, 1.03 + .41 * z), (.60 - .04 * z, -.70 + .10 * z, 1.03 + .41 * z)], .018, 6)
    flat(b, "dark_glass", [(-.58, -.70, 1.04), (.58, -.70, 1.04), (.55, -.60, 1.43), (-.55, -.60, 1.43)], True)
    ring = [(-.29 + .19 * math.cos(t), -.44 + .10 * math.sin(t), .98 + .16 * math.sin(t)) for t in [math.tau * k / 14 for k in range(15)]]
    b.tube("black", ring, .014, 5, False)
    b.tube("iron", [(-.29, -.44, .98), (-.29, -.62, .72)], .016, 6)
    b.tube("canvas_olive", [(-.62, .95, 1.13), (-.3, .97, 1.17), (.3, .97, 1.17), (.62, .95, 1.13)], [.09, .11, .11, .09], 10)
    # Spare wheel on the sloping nose.
    lean = turn(73, "X")
    for z, r, m in ((0, .31, "rubber"), (.10, .31, "rubber"), (.12, .17, p)):
        pass
    c, up = V((0, -1.30, .93)), lean @ V((0, 1, 0))
    b.tube("rubber", [c, c + up * .05, c + up * .13, c + up * .17], [.28, .32, .32, .28], 18)
    b.tube(p, [c + up * .15, c + up * .18], [.18, .16], 14)
    b.box("iron", (0, -1.76, .46), (1.30, .06, .08))
    b.tube("iron", [(.45, 1.55, .5), (.45, 1.78, .46)], .03, 8)
    return b


def sandbag(b, centre, angle, size=(.62, .34, .17)):
    """A filled sack, along X before it is turned."""
    r, m, c = b.rng, turn(angle), V(centre)
    w, d, h = [v / 2 * r.uniform(.93, 1.05) for v in size]
    shift = r.uniform(0, 3)
    rows = []
    for i, x in enumerate((-1.0, -.86, -.45, .45, .86, 1.0)):
        k = (.12, .74, 1.0, 1.0, .74, .12)[i]
        lift = -.012 * (1 - abs(x))
        rows.append([c + m @ V((x * w, d * k * math.copysign(abs(math.cos(t)) ** .7, math.cos(t)), h * k * math.copysign(abs(math.sin(t)) ** .7, math.sin(t)) + lift)) for t in [math.tau * j / 8 for j in range(9)]])
    b.grid("sandbag", rows, closed=True, start=shift)


def sandbag_nest():
    """A half ring of sandbags, open at the back. Its middle is the origin."""
    b = Prop(53)
    for layer in range(6):
        radius = 2.55 - layer * .012
        span = 236 - max(layer - 3, 0) * 22
        n = int(math.radians(span) * radius / .57)
        for i in range(n):
            if layer == 5 and b.rng.random() < .35:
                continue
            t = -90 + span * ((i + (.5 if layer % 2 else .1)) / n - .5)
            q = math.radians(t)
            for deep in ((-.15, .17) if layer < 4 else (0,)):
                sandbag(b, (math.cos(q) * (radius + deep), math.sin(q) * (radius + deep), .085 + layer * .155), t + 90 + b.rng.uniform(-6, 6))
    return b


def sandbag_wall():
    """A straight stretch of 2.4 m."""
    b = Prop(54)
    for layer in range(6):
        n = 4 if layer % 2 else 4
        for i in range(n):
            x = 2.4 * ((i + (.5 if layer % 2 else .3)) / n - .5)
            for y in ((-.17, .17) if layer < 5 else (0,)):
                sandbag(b, (x, y, .085 + layer * .155), b.rng.uniform(-5, 5))
    return b


def flak():
    """A light anti-aircraft gun on a cross-shaped mount."""
    b = Prop(55)
    p = "paint_olive"
    for a in (45, 135):
        b.box(p, (0, 0, .10), (2.1, .16, .10), turn(a))
    b.tube(p, [(0, 0, .10), (0, 0, .34)], [.42, .34], 16)
    b.tube("iron", [(0, 0, .34), (0, 0, .52)], .24, 14)
    for s in (-1, 1):
        flat(b, p, [(s * .20, -.25, .50), (s * .20, .35, .50), (s * .20, .12, 1.22), (s * .20, -.12, 1.22)], True)
        b.box(p, (s * .22, 0, 1.10), (.06, .20, .20))
        # Shield, folded back at its edge.
        flat(b, p, [(s * .13, -.42, .62), (s * .62, -.36, .62), (s * .62, -.32, 1.40), (s * .13, -.38, 1.55)], True)
        flat(b, p, [(s * .62, -.36, .62), (s * .92, -.12, .68), (s * .92, -.08, 1.24), (s * .62, -.32, 1.40)], True)
        ring = [(s * .46, .05 + .15 * math.cos(t), .95 + .15 * math.sin(t)) for t in [math.tau * k / 12 for k in range(13)]]
        b.tube("iron", ring, .014, 5, False)
        b.box("iron", (s * .46, .05, .95), (.02, .28, .02))
    lean = turn(24, "X")
    at = lambda y, z=0.0: V((0, 0, 1.10)) + lean.inverted() @ V((0, y, z))
    b.box("iron", at(.28), (.17, 1.05, .20), lean.inverted())
    b.tube("iron", [at(-.2), at(-1.1), at(-1.75)], [.055, .040, .032], 10)
    b.tube("iron", [at(-1.72), at(-1.94)], [.050, .062], 10)
    b.box("iron", at(.05, .22), (.10, .22, .28), lean.inverted())
    b.box(p, (0, .72, .58), (.40, .36, .05))
    b.tube("iron", [(0, .30, .40), (0, .72, .56)], .03, 6)
    b.box("canvas", (0, .92, .82), (.38, .05, .40), turn(-12, "X"))
    for x in (.75, .95):
        b.box("metal_green", (x, .85, .12), (.16, .42, .24), turn(12))
    return b


def coastal_gun():
    """A big gun with an armoured shield, on a round concrete base."""
    b = Prop(56)
    p = "paint_grey"
    b.tube("concrete", [(0, 0, 0), (0, 0, .22)], [1.75, 1.68], 24)
    b.tube("iron", [(0, 0, .22), (0, 0, .32)], 1.15, 24)
    b.tube(p, [(0, 0, .32), (0, 0, .60), (0, 0, 1.05)], [.85, .62, .52], 18)
    for s in (-1, 1):
        solid(b, p, [(s * .48 - .07, -.5, 1.0), (s * .48 + .07, -.5, 1.0), (s * .48 + .07, .6, 1.0), (s * .48 - .07, .6, 1.0)],
              [(s * .48 - .07, -.28, 1.85), (s * .48 + .07, -.28, 1.85), (s * .48 + .07, .28, 1.85), (s * .48 - .07, .28, 1.85)])
    # Shield: a sloping front, two cheeks and a roof.
    w, f = 1.35, .95
    front = [(-f, -1.15, .75), (f, -1.15, .75), (f * .9, -.75, 2.45), (-f * .9, -.75, 2.45)]
    gap = .24
    for s in (-1, 1):
        flat(b, p, [(s * gap, -1.15, .75), (s * f, -1.15, .75), (s * f * .9, -.75, 2.45), (s * gap, -.75, 2.45)] if s > 0 else [(-f, -1.15, .75), (-gap, -1.15, .75), (-gap, -.75, 2.45), (-f * .9, -.75, 2.45)], True)
        flat(b, p, [(s * f, -1.15, .75), (s * w, -.35, .80), (s * w * .92, -.10, 2.40), (s * f * .9, -.75, 2.45)], True)
        flat(b, p, [(s * w, -.35, .80), (s * w, .85, .85), (s * w * .92, .75, 2.35), (s * w * .92, -.10, 2.40)], True)
        for i in range(5):
            b.tube("iron", [(s * (w + .002), -.2 + i * .22, 1.0), (s * (w + .02), -.2 + i * .22, 1.0)], .018, 6)
    flat(b, p, [(-f * .9, -.75, 2.45), (f * .9, -.75, 2.45), (w * .92, -.10, 2.40), (w * .92, .75, 2.35), (-w * .92, .75, 2.35), (-w * .92, -.10, 2.40)], True)
    b.box(p, (0, -.82, 2.32), (.52, .10, .24))
    b.box(p, (0, -1.13, .86), (.52, .10, .22))
    lean = turn(-7, "X")
    at = lambda x, y, z: V((0, 0, 1.62)) + lean @ V((x, y, z))
    b.tube(p, [at(0, .9, 0), at(0, -.9, 0), at(0, -1.6, 0)], [.20, .20, .15], 16)
    b.tube(p, [at(0, -1.5, 0), at(0, -4.2, 0), at(0, -4.9, 0)], [.125, .092, .085], 14)
    b.tube("iron", [at(0, -4.88, 0), at(0, -5.02, 0)], [.10, .10], 14)
    b.tube("dark", [at(0, -5.015, 0), at(0, -5.03, 0)], .055, 10)
    for z in (.25, -.24):
        b.tube(p, [at(0, .4, z), at(0, -1.35, z)], .08, 10)
    b.box("iron", at(0, 1.02, 0), (.42, .36, .42), lean)
    b.tube("iron", [at(.26, 1.05, .05), at(.26, 1.35, .25)], .02, 6)
    for s in (-1, 1):
        c = V((s * .72, .35, 1.25))
        b.tube("iron", [c + V((0, .2 * math.cos(t), .2 * math.sin(t))) for t in [math.tau * k / 14 for k in range(15)]], .016, 5, False)
        b.box("iron", c, (.02, .38, .025))
        b.box(p, (s * .75, .62, .72), (.36, .36, .05))
        b.tube("iron", [(s * .55, .3, .5), (s * .75, .62, .70)], .03, 6)
    return b


def shells():
    """Ammunition for the coastal gun, on a rack."""
    b = Prop(57)
    b.box("wood_dark", (0, 0, .06), (1.5, .55, .12), grain=0)
    b.box("wood_dark", (0, .22, .42), (1.5, .06, .08), grain=0)
    for s in (-1, 1):
        b.box("wood_dark", (s * .72, .1, .3), (.07, .40, .55), grain=2)
    for i in range(8):
        x = -.60 + i * .172
        b.tube("brass", [(x, -.02, .12), (x, .0, .56)], .062, 10)
        b.tube("paint_grey", [(x, .0, .56), (x, .01, .70), (x, .015, .80), (x, .02, .87)], [.058, .056, .036, .004], 10)
    return b


def camo_net():
    """A garnished net over four poles, 5 x 4.4 m."""
    b = Prop(58)
    r = b.rng
    nx, ny, w, d = 14, 12, 5.0, 4.4
    poles = [(-1.9, -1.6, 2.3), (1.9, -1.6, 2.2), (-1.8, 1.6, 2.5), (1.9, 1.7, 2.4), (0, 0, 2.75)]
    def height(x, y):
        # Stretched like a tent: high at the poles, sagging between them and falling at the edge.
        z = max(h - .34 * math.hypot(x - px, y - py) ** .9 for px, py, h in poles)
        edge = max(abs(x) / (w / 2), abs(y) / (d / 2))
        return z * (1 - .30 * max(edge - .72, 0) / .28)
    rows = []
    for i in range(ny + 1):
        row = []
        for k in range(nx + 1):
            x, y = w * (k / nx - .5), d * (i / ny - .5)
            wild = r.uniform(-.06, .06)
            row.append((x * (1 + wild * .4), y * (1 + wild * .4), height(x, y) + wild * .8))
        rows.append(row)
    b.grid("camo_net", rows)
    b.grid("camo_net", rows, flip=True)
    for x, y, h in poles[:4]:
        b.tube("wood_dark", [(x * 1.03, y * 1.03, 0), (x, y, h + .12)], [.045, .035], 7)
        b.tube("rope", [(x, y, h), (x * 1.75, y * 1.8, .02)], .009, 4)
    b.tube("wood_dark", [(0, 0, 0), (0, 0, 2.85)], .04, 7)
    return b


def wire(b, points, r=.24, loops=2.6):
    """A coil of barbed wire along a line."""
    points = [V(p) for p in points]
    for p, q in zip(points, points[1:]):
        d = q - p
        side, up = d.cross(Z).normalized(), Z
        n = max(int(d.length * loops), 1) * 9
        coil = []
        for i in range(n + 1):
            t = i / 9 * math.tau
            k = r * (1 + .10 * math.sin(i * 1.7))
            coil.append(p + d * (i / n) + side * math.cos(t) * k + up * math.sin(t) * k)
        b.tube("wire", coil, .008, 3, False)


def yard_wall():
    """Four metres of a concrete wall with barbed wire on top."""
    b = Prop(59)
    solid(b, "concrete", rect(4.0, .34, 0), rect(4.0, .30, .12), rect(4.0, .26, 2.35), top=False)
    solid(b, "concrete", rect(4.0, .40, 2.35), rect(4.0, .40, 2.45), rect(4.0, .26, 2.50), bottom=True)
    for x in (-2, 0, 2):
        a = .5 if x else .36
        solid(b, "concrete", rect(a, .46, 0, x), rect(a - .04, .42, 2.52, x), rect(a - .16, .30, 2.60, x))
        b.tube("rust", [(x, 0, 2.55), (x, -.05, 2.92)], .018, 5)
    wire(b, [(-2, 0, 2.80), (2, 0, 2.80)])
    for z in (2.68, 2.92):
        b.tube("wire", [(-2, 0, z), (2, 0, z)], .006, 3, False)
    return b


def gate_post():
    b = Prop(60)
    solid(b, "concrete", rect(.80, .80, 0), rect(.74, .74, .25), rect(.70, .70, 2.75), top=False)
    solid(b, "concrete", rect(.86, .86, 2.75), rect(.86, .86, 2.88), rect(.30, .30, 3.08), bottom=True)
    b.tube("iron", [(0, 0, 3.05), (0, 0, 3.22)], .035, 8)
    b.tube("iron", [(0, 0, 3.22), (0, 0, 3.26)], .13, 12)
    b.tube("lamp_glass", [(0, 0, 3.26), (0, 0, 3.34), (0, 0, 3.46), (0, 0, 3.52)], [.09, .13, .12, .05], 12)
    b.tube("iron", [(0, 0, 3.51), (0, 0, 3.57)], [.15, .02], 12)
    return b


def gate_leaf():
    """One half of an iron gate, 2.3 m wide, with its hinge at the origin and the leaf towards +X."""
    b = Prop(61)
    for z in (.18, 1.15, 2.20):
        b.box("rust", (1.15, 0, z), (2.3, .05, .07))
    for x in (.03, 2.27):
        b.box("rust", (x, 0, 1.19), (.07, .06, 2.09))
    for i in range(14):
        x = .18 + i * .15
        b.tube("rust", [(x, 0, .18), (x, 0, 2.42), (x, 0, 2.52)], [.013, .013, .002], 5, False)
    b.tube("rust", [(.06, 0, .22), (2.24, 0, 1.12)], .018, 5)
    for z in (.4, 1.95):
        b.box("iron", (-.04, 0, z), (.16, .08, .08))
    return b


def guard_tower():
    """A lattice tower with its floor 5 m up. The ladder belongs at the back."""
    b = Prop(62)
    high, low, top = 5.0, 1.42, 1.12
    leg = lambda sx, sy, z: V((sx * (low + (top - low) * z / high), sy * (low + (top - low) * z / high), z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube("wood_dark", [leg(sx, sy, 0), leg(sx, sy, high)], .10, 6)
            solid(b, "concrete", rect(.42, .42, 0, sx * low, sy * low), rect(.36, .36, .18, sx * low, sy * low))
    for i in range(3):
        z0, z1 = .25 + i * 1.55, 1.75 + i * 1.55
        for a, c in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            if a == (1, 1):       # the way in for the ladder
                b.tube("wood_dark", [leg(*a, z1), leg(*c, z1)], .05, 5)
                continue
            b.tube("wood_dark", [leg(*a, z0), leg(*c, z1)], .042, 5)
            b.tube("wood_dark", [leg(*c, z0), leg(*a, z1)], .042, 5)
            b.tube("wood_dark", [leg(*a, z1), leg(*c, z1)], .05, 5)
    for y in (-1.1, 0, 1.1):
        b.box("wood_dark", (0, y, 4.86), (3.0, .14, .16), grain=0)
    for i in range(13):
        b.box("planks_grey", (-1.44 + i * .24, 0, 4.97), (.225, 3.0, .06), jitter=.004, grain=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box("wood_dark", (sx * 1.40, sy * 1.40, 6.15), (.11, .11, 2.35), grain=2)
    for z in (5.35, 5.62, 5.89):
        for s in (-1, 1):
            b.box("planks_grey", (s * 1.44, 0, z), (.04, 2.86, .20), jitter=.004, grain=1)
            if s < 0:
                b.box("planks_grey", (0, s * 1.44, z), (2.86, .04, .20), jitter=.004, grain=0)
            else:
                b.box("planks_grey", (-.90, 1.44, z), (1.06, .04, .20), jitter=.004, grain=0)
                b.box("planks_grey", (.90, 1.44, z), (1.06, .04, .20), jitter=.004, grain=0)
    # Hipped tin roof.
    for i, (p, q) in enumerate(zip(rect(3.7, 3.7, 7.22), rect(3.7, 3.7, 7.22)[1:] + rect(3.7, 3.7, 7.22)[:1])):
        flat(b, "corrugated", [p, q, (0, 0, 8.35)])
        flat(b, "wood_dark", [(0, 0, 8.28), q, p])
    b.tube("corrugated", [(0, 0, 8.30), (0, 0, 8.55)], [.10, .02], 8)
    searchlight_head(b, V((1.05, -1.62, 6.05)), 20)
    return b


def searchlight_head(b, c, angle, r=.24):
    m = turn(angle)
    d = m @ V((0, -1, -.35)).normalized()
    b.tube("paint_grey", [c + d * -.20, c + d * -.14, c + d * .02, c + d * .16], [r * .5, r * .86, r, r], 16)
    b.tube("lamp_glass", [c + d * .155, c + d * .17], r * .92, 16)
    for s in (-1, 1):
        x = m @ V((s * (r + .03), 0, 0))
        b.box("iron", c + x + V((0, 0, -.12)), (.03, .05, .34), m)
    b.box("iron", c + V((0, 0, -.29)), (r * 2.2, .06, .03), m)
    b.tube("iron", [c + V((0, 0, -.29)), c + V((0, 0, -.42))], .03, 8)


def searchlight():
    """On a stand, 1.5 m high."""
    b = Prop(63)
    searchlight_head(b, V((0, 0, 1.20)), 0, .30)
    for a in range(3):
        t = math.tau * a / 3 + .4
        b.tube("iron", [(0, 0, .82), (math.cos(t) * .42, math.sin(t) * .42, 0)], .022, 6)
    return b


def sentry_box():
    b = Prop(64)
    for s in (-1, 1):
        for y in (-1, 1):
            b.box("wood_dark", (s * .66, y * .66, 1.1), (.10, .10, 2.2), grain=2)
    b.box("wood_dark", (0, 0, .05), (1.4, 1.4, .10), grain=0)
    n = 6
    for i in range(n):
        x = 1.24 * ((i + .5) / n - .5)
        w = 1.24 / n - .008
        b.box("planks_grey", (x, .66, 1.1), (w, .04, 2.1), jitter=.002, grain=2)
        for s in (-1, 1):
            for z0, z1 in ((.08, 1.05), (1.75, 2.15)):
                b.box("planks_grey", (s * .66, x, (z0 + z1) / 2), (.04, w, z1 - z0), jitter=.002, grain=2)
        if abs(x) > .33:
            b.box("planks_grey", (x, -.66, 1.1), (w, .04, 2.1), jitter=.002, grain=2)
    b.box("planks_grey", (0, -.66, 2.05), (.70, .04, .22), grain=0)
    for s in (-1, 1):
        b.box("wood_dark", (s * .67, 0, 1.05), (.08, 1.3, .06), grain=1)
    ring = rect(1.86, 1.86, 2.16)
    for p, q in zip(ring, ring[1:] + ring[:1]):
        flat(b, "corrugated", [p, q, (0, 0, 2.88)])
        flat(b, "wood_dark", [(0, 0, 2.84), q, p])
    return b


def bars(b, x, z, w, h, y=0.0):
    """A barred window in a wall whose outside is at y."""
    b.box("dark", (x, y + .10, z), (w, .02, h))
    for s in (-1, 1):
        b.box("concrete", (x + s * (w / 2 + .05), y - .02, z), (.12, .16, h + .24))
        b.box("concrete", (x, y - .03, z + s * (h / 2 + .06)), (w + .30, .20, .13))
    n = max(int(w / .16), 2)
    for i in range(n):
        b.tube("iron", [(x + w * ((i + .5) / n - .5), y - .01, z - h / 2), (x + w * ((i + .5) / n - .5), y - .01, z + h / 2)], .014, 5, False)
    for k in (-.22, .22):
        b.box("iron", (x, y - .005, z + h * k), (w, .02, .03))


def on_side(b, make, centre, angle):
    """Runs a function that adds parts facing the front, and turns the result to another side."""
    start = len(b.verts)
    make()
    m = turn(angle)
    for i in range(start, len(b.verts)):
        b.verts[i] = V(centre) + m @ b.verts[i]
    first = next(i for i, f in enumerate(b.faces) if f[0] >= start) if start < len(b.verts) else len(b.faces)
    for i in range(first, len(b.normals)):
        b.normals[i] = [m @ n for n in b.normals[i]]


def embrasure(b, x, z, w, h, deep=.55, splay=.28):
    """A gun slit: a stepped funnel in a wall whose outside is at y = 0, with darkness behind it."""
    for k in range(3):
        a, c = k / 3, (k + 1) / 3
        w0, w1 = w / 2 + splay * (1 - a), w / 2 + splay * (1 - c)
        h0, h1 = h / 2 + splay * .5 * (1 - a), h / 2 + splay * .5 * (1 - c)
        y0, y1 = deep * a, deep * c
        for s in (-1, 1):
            flat(b, "concrete", [(x + s * w0, y0, z - h0), (x + s * w0, y1, z - h0), (x + s * w0, y1, z + h0), (x + s * w0, y0, z + h0)][::-s])
            flat(b, "concrete", [(x - w0, y0, z + s * h0), (x + w0, y0, z + s * h0), (x + w0, y1, z + s * h0), (x - w0, y1, z + s * h0)][::-s])
            flat(b, "concrete", [(x + s * w1, y1, z - h0), (x + s * w0, y1, z - h0), (x + s * w0, y1, z + h0), (x + s * w1, y1, z + h0)][::s])
            flat(b, "concrete", [(x - w1, y1, z + s * h1), (x + w1, y1, z + s * h1), (x + w1, y1, z + s * h0), (x - w1, y1, z + s * h0)][::s])
    flat(b, "dark", [(x - w / 2, deep, z - h / 2), (x + w / 2, deep, z - h / 2), (x + w / 2, deep, z + h / 2), (x - w / 2, deep, z + h / 2)])


SPLAY = .28


def slit_hole(x, z, w, h):
    return (x - w / 2 - SPLAY, x + w / 2 + SPLAY, z - h / 2 - SPLAY / 2, z + h / 2 + SPLAY / 2)


def steel_door(b, x, w=1.1, h=2.05, y=0.0):
    b.box("paint_grey", (x, y - .03, h / 2), (w, .08, h))
    for s in (-1, 1):
        b.box("concrete", (x + s * (w / 2 + .09), y - .04, h / 2 + .06), (.18, .20, h + .12))
        b.box("iron", (x - w * .32, y - .085, h * (.5 + s * .30)), (.40, .03, .07))
    b.box("concrete", (x, y - .06, h + .10), (w + .50, .30, .18))
    b.box("iron", (x + w * .34, y - .10, h * .5), (.05, .06, .26))
    for z in (.35, .75, 1.35, 1.75):
        for k in (-.42, .42):
            b.tube("iron", [(x + w * k, y - .07, z), (x + w * k, y - .085, z)], .02, 6)


def command_bunker():
    """13 x 9 m. A low block with a terrace 3.2 m up, and a casemate on its west half."""
    b = Prop(65)
    w, d, h = 13.0, 9.0, 3.2
    hole = slit_hole(-3.7, 2.0, 1.7, .42)
    for angle, length, away, holes in ((0, w, d / 2, (hole,)), (90, d, w / 2, ()), (180, w, d / 2, ()), (270, d, w / 2, (slit_hole(1.2, 2.0, 1.7, .42),))):
        def side(length=length, holes=holes, angle=angle):
            start = len(b.verts)
            wall(b, "concrete", length, h, .6, holes)
            for i in range(start, len(b.verts)):
                b.verts[i] = b.verts[i] + V((0, .3, 0))
            for x0, x1, z0, z1 in holes:
                embrasure(b, (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0 - 2 * SPLAY, z1 - z0 - SPLAY)
            b.box("concrete", (0, -.05, .14), (length + .1, .14, .28))
            b.box("concrete", (0, -.06, h - .12), (length + .12, .16, .24))
            if angle == 0:
                bars(b, 1.0, 1.75, .95, .85)
                bars(b, 4.7, 1.75, .95, .85)
            if angle == 90:
                steel_door(b, -1.6)
                bars(b, 1.6, 1.75, 1.0, .9)
            if angle == 180:
                bars(b, -3.5, 1.75, .95, .85)
                bars(b, 0, 1.75, .95, .85)
        m = turn(angle) @ V((0, -1, 0))
        on_side(b, side, m * away, angle)
    flat(b, "concrete_floor", rect(w, d, h))
    # Casemate.
    cx, cw, top = -3.3, 6.2, 2.75
    outline = lambda grow, z, cut=1.5: rect(cw + grow, d - .3 + grow, h + z, cx, 0, cut)
    solid(b, "concrete", outline(0, 0), outline(0, .72), top=False)
    solid(b, "concrete", outline(0, 1.30), outline(0, 1.60), outline(.16, 1.60), outline(.16, 2.05), outline(-.5, top), top_material="concrete_floor", bottom=False)
    low, high = outline(0, .72), outline(0, 1.30)
    for i in range(8):            # the band with the slits
        j = (i + 1) % 8
        p, q, r, s = V(low[i]), V(low[j]), V(high[j]), V(high[i])
        if i in (0, 2):
            a, c = p.lerp(q, .16), p.lerp(q, .84)
            up = V((0, 0, .58))
            inward = (Z.cross(q - p)).normalized() * .7
            flat(b, "concrete", [p, a, a + up, s])
            flat(b, "concrete", [c, q, r, c + up])
            flat(b, "concrete", [a, c, c + inward, a + inward])
            flat(b, "concrete", [a + up + inward, c + up + inward, c + up, a + up])
            flat(b, "concrete", [a + inward, a + up + inward, a + up, a])
            flat(b, "concrete", [c, c + up, c + up + inward, c + inward])
            flat(b, "dark", [a + inward, c + inward, c + up + inward, a + up + inward])
        else:
            flat(b, "concrete", [p, q, r, s])
    b.box("rust", (cx + .4, .4, h + top + .05), (.95, .95, .14), turn(8))
    b.tube("iron", [(cx - 1.4, 1.8, h + top), (cx - 1.4, 1.8, h + top + .45)], .10, 10)
    b.tube("iron", [(cx - 1.4, 1.8, h + top + .45), (cx - 1.4, 1.8, h + top + .55)], [.20, .05], 10)
    # A solid parapet to the north, rails to the south and east, open at the ladder.
    x0, x1 = cx + cw / 2 + .1, w / 2
    b.box("concrete", ((x0 + x1) / 2 + .1, d / 2 - .15, h + .45), (x1 - x0, .30, .90))
    b.box("concrete", (x1 - .15, 3.1, h + .45), (.30, 2.5, .90))
    def rail(points):
        for p, q in zip(points, points[1:]):
            p, q = V(p), V(q)
            for z in (.45, .95):
                b.tube("rust", [p + Z * z, q + Z * z], .022, 6)
            n = max(round((q - p).length / 1.5), 1)
            for i in range(n + 1):
                k = p.lerp(q, i / n)
                b.tube("rust", [k, k + Z * .95], .022, 6)
    rail([(x0 + .1, -d / 2 + .12, h), (x1 - .12, -d / 2 + .12, h), (x1 - .12, -1.0, h)])
    rail([(x1 - .12, .4, h), (x1 - .12, 1.8, h)])
    searchlight_head(b, V((x0 + 1.2, -d / 2 + .45, h + 1.15)), -25, .26)
    b.tube("iron", [(x0 + 1.2, -d / 2 + .45, h), (x0 + 1.2, -d / 2 + .45, h + .75)], .04, 8)
    return b


def store_bunker():
    """The ammunition bunker, 9.6 x 9 m outside, with a door in the south and one in the north."""
    w, d, h, t, cut = 9.6, 9.0, 3.3, .8, 1.7
    door = (-.70, .70, 0, 2.3)
    parts = []
    span = {0: w - 2 * cut, 90: d - 2 * cut}
    for name, angle, holes in (("WallSouth", 0, (door, )), ("WallEast", 90, (slit_hole(0, 1.75, 1.9, .5),)), ("WallNorth", 180, (door,)), ("WallWest", 270, ())):
        b = Prop(66)
        length = span[angle % 180]
        wall(b, "concrete", length, h, t, holes, inside="whitewash")
        if angle == 90:
            start = len(b.verts)
            embrasure(b, 0, 1.75, 1.9, .5, t - .02)
            for i in range(start, len(b.verts)):
                b.verts[i] = b.verts[i] + V((0, -t / 2, 0))
        if angle in (0, 180):
            for s in (-1, 1):
                b.box("concrete", (s * .85, -t / 2 - .04, 1.2), (.30, .22, 2.5))
            b.box("concrete", (0, -t / 2 - .16, 2.46), (2.3, .50, .26))
            b.box("chalk", (1.45, -t / 2 - .006, 1.7), (.5, .01, .32))
        away = (d if angle % 180 == 0 else w) / 2 - t / 2
        parts.append((name + "-col", b, turn(angle) @ V((0, -away, 0)), angle))
    for i, (sx, sy, angle) in enumerate(((1, -1, 45), (1, 1, 135), (-1, 1, 225), (-1, -1, 315))):
        b = Prop(67)
        # Built in place, then moved back, so its front is the slanting outside.
        a, c = w / 2, d / 2
        outline = [(sx * (a - cut), sy * c), (sx * a, sy * (c - cut)), (sx * (a - t), sy * (c - cut)), (sx * (a - cut), sy * (c - t))]
        if sx * sy > 0:
            outline.reverse()
        m = turn(angle)
        centre = V((sx * (a - cut / 2), sy * (c - cut / 2), 0))
        ring = lambda z: [m.inverted() @ (V((x, y, 0)) - centre) + Z * z for x, y in outline]
        solid(b, "concrete", ring(0), ring(h))
        parts.append((f"WallCorner{i}-col", b, centre, angle))
    b = Prop(68)
    solid(b, "concrete", rect(w - .1, d - .1, h, cut=cut), rect(w + .5, d + .5, h, cut=cut), rect(w + .5, d + .5, h + .75, cut=cut), rect(w - .5, d - .5, h + 1.35, cut=cut), top=False, bottom=True)
    # A flat roof behind a low rim.
    outer, inner = rect(w - .5, d - .5, h + 1.35, cut=cut), rect(w - 1.6, d - 1.6, h + 1.35, cut=cut * .8)
    low = [(x, y, h + 1.05) for x, y, _ in inner]
    for i in range(8):
        j = (i + 1) % 8
        flat(b, "concrete", [outer[i], outer[j], inner[j], inner[i]])
        flat(b, "concrete", [low[j], low[i], inner[i], inner[j]])
    flat(b, "concrete_floor", low)
    ring = [(x * .97, y * .97, h + 1.60) for x, y, _ in rect(w - 1.0, d - 1.0, 0, cut=cut * .9)]
    wire(b, ring + ring[:1], .26, 2.2)
    for x, y, z in ring:
        b.tube("rust", [(x, y, h + 1.3), (x, y, h + 1.9)], .02, 5)
    for x, y in ((-1.6, 1.4), (1.9, -1.2)):
        b.tube("iron", [(x, y, h + 1.05), (x, y, h + 1.65)], .12, 10)
        b.tube("iron", [(x, y, h + 1.62), (x, y, h + 1.75)], [.22, .06], 10)
    parts.append(("Roof-col", b, (0, 0, 0), 0))
    return parts


def brick_window(b, x, z, w=1.1, h=1.7, lit=False, arch=True):
    """A steel window, set back in a wall whose outside is at y = 0, with a stone sill and lintel."""
    b.box("lit_glass" if lit else "dark_glass", (x, .17, z), (w, .02, h))
    n, m = 3, 4
    for i in range(n + 1):
        b.box("steel_paint", (x + w * (i / n - .5), .14, z), (.035, .05, h))
    for i in range(m + 1):
        b.box("steel_paint", (x, .14, z + h * (i / m - .5)), (w, .05, .035))
    b.box("chalk", (x, -.05, z - h / 2 - .06), (w + .26, .22, .12))
    b.box("chalk" if not arch else "brick", (x, -.03, z + h / 2 + .10), (w + .30, .10, .20))


def office():
    """The harbour office: brick, two storeys, 11 x 11 m. Only seen from outside."""
    b = Prop(69)
    w, high = 11.0, 6.9
    columns = (-3.9, -1.3, 1.3, 3.9)
    for angle in (0, 90, 180, 270):
        def side(angle=angle):
            holes = []
            for row, z in ((0, 1.85), (1, 5.05)):
                for x in columns:
                    if angle == 90 and row == 0 and x == 1.3 or angle == 0 and row == 0 and x == -1.3:
                        continue
                    holes.append((x - .55, x + .55, z - .85, z + .85))
            gate = {90: (.2, 2.4, 0, 3.0), 0: (-1.95, -.65, 0, 2.5)}.get(angle)
            start = len(b.verts)
            wall(b, "brick", w, high, .4, holes + ([gate] if gate else []))
            for i in range(start, len(b.verts)):
                b.verts[i] = b.verts[i] + V((0, .2, 0))
            for x0, x1, z0, z1 in holes:
                brick_window(b, (x0 + x1) / 2, (z0 + z1) / 2, lit=(x0, z0) in ((-4.45, 4.2),) and angle == 0)
            b.box("chalk", (0, -.04, .28), (w + .08, .10, .56))
            b.box("chalk", (0, -.05, 3.42), (w + .10, .12, .22))
            b.box("chalk", (0, -.10, high - .08), (w + .30, .26, .30))
            for s in (-1, 1):
                b.box("brick", (s * (w / 2 - .30), -.05, high / 2), (.60, .10, high - .2))
            if gate:
                x0, x1, _, z1 = gate
                n = 6
                b.box("dark", ((x0 + x1) / 2, .30, z1 / 2), (x1 - x0, .02, z1))
                for i in range(n):
                    b.box("shutter", (x0 + (x1 - x0) * (i + .5) / n, .17, z1 / 2), ((x1 - x0) / n - .01, .06, z1), jitter=.002, grain=2)
                b.box("chalk", ((x0 + x1) / 2, -.05, z1 + .14), (x1 - x0 + .5, .16, .28))
                for s in (x0 - .12, x1 + .12):
                    b.box("chalk", (s, -.03, z1 / 2), (.24, .12, z1))
        on_side(b, side, turn(angle) @ V((0, -w / 2, 0)), angle)
    base, ridge = rect(w + 1.0, w + 1.0, high - .05), rect(4.2, .02, high + 3.3)
    for i in range(4):
        j = (i + 1) % 4
        flat(b, "slates", [base[i], base[j], ridge[j], ridge[i]])
    flat(b, "wood_dark", base[::-1])
    b.tube("slates", [(-2.1, 0, high + 3.32), (2.1, 0, high + 3.32)], .10, 8)
    for x, y in ((-2.4, 2.2), (2.8, 1.6)):
        b.box("brick", (x, y, high + 2.6), (.85, .60, 2.6))
        b.box("chalk", (x, y, high + 3.95), (1.0, .75, .14))
        for s in (-.2, .2):
            b.tube("roof_tiles", [(x + s, y, high + 4.0), (x + s, y, high + 4.35)], [.12, .10], 10)
    for s in (-1, 1):                 # drain pipes
        b.tube("iron", [(w / 2 - .75, -w / 2 - .12, .1), (w / 2 - .75, -w / 2 - .12, high)], .05, 7)
        b.tube("iron", [(w / 2 + .12, w / 2 - .75, .1), (w / 2 + .12, w / 2 - .75, high)], .05, 7)
    return b


def lean_to():
    """A low shed against a wall behind it, 3.4 x 2.4 m."""
    b = Prop(70)
    n = 14
    for i in range(n):
        x = 3.4 * ((i + .5) / n - .5)
        if not (.2 < x < 1.2):
            b.box("planks_grey", (x, -1.2, 1.1), (3.4 / n - .01, .05, 2.2), jitter=.003, grain=2)
    for i in range(10):
        y = -1.2 + 2.4 * (i + .5) / 10
        z = 2.2 + .7 * (i + .5) / 10
        for s in (-1, 1):
            b.box("planks_grey", (s * 1.7, y, z / 2), (.05, .23, z), jitter=.003, grain=2)
    b.box("dark", (.7, -1.1, 1.05), (1.0, .02, 2.1))
    b.box("wood_dark", (.7, -1.19, 1.05), (.98, .05, 2.05), grain=2)
    a, c = [(-1.9, -1.55, 2.14), (1.9, -1.55, 2.14), (1.9, 1.25, 2.98), (-1.9, 1.25, 2.98)], V((0, 0, -.05))
    flat(b, "corrugated", a)
    flat(b, "corrugated", [V(p) + c for p in a[::-1]])
    return b


def warehouse():
    """A brick shed on the quay, 7 m wide and 18 m long, with its gables in the south and north."""
    w, d, h, t, ridge = 7.0, 18.0, 3.5, .36, 5.9
    parts = []
    windows = (-7.0, -3.6, 0, 3.6, 7.0)
    for name, angle, length, away in (("WallSouth", 0, w, d / 2), ("WallEast", 90, d, w / 2), ("WallNorth", 180, w, d / 2), ("WallWest", 270, d, w / 2)):
        b = Prop(71)
        if angle % 180:
            holes = [(x - .60, x + .60, 1.15, 2.75) for x in windows if not (angle == 270 and x == 3.6)]
            if angle == 270:
                holes.append((2.9, 4.3, 0, 2.3))      # a door to the yard
        elif angle == 0:
            holes = [(-1.9, .5, 0, 2.7), (1.35, 2.55, 1.15, 2.75)]
        else:
            holes = [(-.65, .65, 0, 2.3), (1.4, 2.6, 1.15, 2.75), (-2.6, -1.4, 1.15, 2.75)]
        wall(b, "brick", length, h, t, holes, inside="whitewash")
        if angle % 180 == 0:
            # Gable.
            for y, m in ((-t / 2, "brick"), (t / 2, "whitewash")):
                points = [(-w / 2, y, h), (w / 2, y, h), (0, y, ridge)]
                flat(b, m, points if y < 0 else points[::-1])
            ring = [(math.cos(k) * .34, -t / 2 - .02, 4.65 + math.sin(k) * .34) for k in [math.tau * i / 16 for i in range(17)]]
            b.tube("chalk", ring, .06, 6, False)
            b.tube("dark", [(0, -t / 2 + .02, 4.65), (0, -t / 2 - .012, 4.65)], .33, 16)
            for s in (-1, 1):
                b.tube("chalk", [(s * (w / 2 + .05), -t / 2 - .02, h - .05), (0, -t / 2 - .02, ridge + .02)], .07, 5)
        for x0, x1, z0, z1 in holes:
            if z0 > 0:
                x, z, ww, hh = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
                b.box("dark_glass", (x, .02, z), (ww, .015, hh))
                for i in range(5):
                    b.box("steel_paint", (x + ww * (i / 4 - .5), 0, z), (.03, .05, hh))
                for i in range(5):
                    b.box("steel_paint", (x, 0, z + hh * (i / 4 - .5)), (ww, .05, .03))
                b.box("chalk", (x, -t / 2 - .04, z0 - .06), (ww + .24, .20, .12))
                b.box("chalk", (x, -t / 2 - .02, z1 + .11), (ww + .28, .10, .22))
            else:
                b.box("chalk", ((x0 + x1) / 2, -t / 2 - .02, z1 + .12), (x1 - x0 + .5, .10, .24))
        for x in [k for k in (-length / 2 + .22, length / 2 - .22)]:
            b.box("brick", (x, -t / 2 - .05, h / 2), (.44, .10, h))
        b.box("chalk", (0, -t / 2 - .04, .14), (length + .06, .10, .28)) if not any(o[2] == 0 for o in holes) else None
        if angle == 0:                 # sliding door, open
            b.box("iron", (.25, -t / 2 - .10, 2.86), (5.0, .06, .08))
            for i in range(9):
                b.box("shutter", (.70 + i * .26, -t / 2 - .11, 1.38), (.25, .06, 2.70), jitter=.002, grain=2)
            for z in (.45, 1.4, 2.4):
                b.box("shutter", (1.74, -t / 2 - .15, z), (2.32, .03, .15), grain=0)
        parts.append((name + "-col", b, turn(angle) @ V((0, -away + t / 2, 0)), angle))
    b = Prop(72)
    x, y, eave = w / 2 + .45, d / 2 + .35, h - .28
    top = ridge + .10
    for s in (-1, 1):
        a, c, e, f = (s * x, -y * s, eave), (s * x, y * s, eave), (0, y * s, top), (0, -y * s, top)
        flat(b, "corrugated", [a, c, e, f])
        down = V((0, 0, -.06))
        flat(b, "wood_dark", [V(f) + down, V(e) + down, V(c) + down, V(a) + down])
        flat(b, "corrugated", [V(a) + down, V(c) + down, c, a])
        slope = math.atan2(top - eave, x)
        lean = turn(s * math.degrees(slope), "Y")
        n = V((s * math.sin(slope), 0, math.cos(slope)))
        for k in (-5.4, 0, 5.4):       # skylights
            p = V((s * x * .5, k + s * .9, (eave + top) / 2))
            b.box("iron", p + n * .05, (1.5, .95, .12), lean)
            b.box("dark_glass", p + n * .115, (1.36, .80, .02), lean)
            b.box("iron", p + n * .12, (1.36, .03, .03), lean)
        b.tube("iron", [(s * (x + .05), -y, eave - .02), (s * (x + .05), y, eave - .02)], .07, 8, False)
    b.tube("corrugated", [(0, -y, top + .02), (0, y, top + .02)], .14, 8)
    for q in (-6.4, -2.4, 3.2):
        z = top - (top - eave) * 1.1 / x
        b.tube("rust", [(1.1, q, z - .1), (1.1, q, z + .75)], .09, 10)
        b.tube("rust", [(1.1, q, z + .72), (1.1, q, z + .88)], [.19, .04], 10)
    for q in (-6, -3, 0, 3, 6):        # trusses
        b.box("wood_dark", (0, q, h - .12), (w - .4, .14, .18), grain=0)
        b.box("wood_dark", (0, q, (h + ridge) / 2 - .1), (.12, .12, ridge - h - .1), grain=2)
        for s in (-1, 1):
            b.tube("wood_dark", [(s * (w / 2 - .2), q, h - .05), (0, q, ridge - .15)], .07, 5, False)
    parts.append(("Roof-col", b, (0, 0, 0), 0))
    return parts


def submarine_pen():
    """26 x 16 m, open to the sea in the east. The basin runs in from there."""
    w, d, h, t = 26.0, 16.0, 6.6, 1.2
    parts = []
    def side(name, angle, length, away, holes, extra=None):
        b = Prop(73)
        wall(b, "concrete", length, h, t, holes, inside="concrete")
        n = int(length / 4.4)
        for i in range(n + 1):         # buttresses
            x = -length / 2 + .45 + (length - .9) * i / n
            if not any(o[0] - .5 < x < o[1] + .5 and o[2] < 1 for o in holes):
                solid(b, "concrete", rect(.9, .7, 0, x, -t / 2 - .15), rect(.9, .5, h - 1.0, x, -t / 2 - .05), rect(.9, .02, h - .2, x, -t / 2 + .05), top=False)
        for x0, x1, z0, z1 in holes:
            if z0 == 0:
                for s in (x0 - .16, x1 + .16):
                    b.box("concrete", (s, -t / 2 - .06, z1 / 2 + .1), (.32, .30, z1 + .2))
                b.box("concrete", ((x0 + x1) / 2, -t / 2 - .22, z1 + .20), (x1 - x0 + 1.1, .70, .36))
        if extra:
            extra(b)
        parts.append((name + "-col", b, turn(angle) @ V((0, -away + t / 2, 0)), angle))
    slits = [(x - .7, x + .7, 4.3, 4.8) for x in (-6, 0, 5, 10)]
    side("WallSouth", 0, w, d / 2, [(-10.6, -8.2, 0, 2.6)] + slits)
    side("WallNorth", 180, w, d / 2, [(8.6, 10.0, 0, 2.3)])
    side("WallWest", 270, d - 2 * t, w / 2, [])
    b = Prop(74)                       # above the entrance for the boats
    wall(b, "concrete", d - 2 * t, h, t, [(-7, 7, 0, 4.6)])
    for i in range(7):
        b.tube("iron", [(-5.4 + i * 1.8, -t / 2 - .02, 4.55), (-5.4 + i * 1.8, -t / 2 - .02, 4.1)], .03, 5)
    parts.append(("WallEast-col", b, V((w / 2 - t / 2, 0, 0)), 90))
    b = Prop(75)
    solid(b, "concrete", rect(w + 1.0, d + 1.0, h, cut=.8), rect(w + 1.0, d + 1.0, h + 1.1, cut=.8), rect(w - .6, d - .6, h + 1.9, cut=.8), top_material="concrete_floor", bottom=True)
    for i in range(5):
        x = -10 + i * 5
        solid(b, "concrete", rect(.8, d - 1.6, h + 1.85, x), rect(.6, d - 1.8, h + 2.2, x))
    for x, y in ((-7.5, 3), (2.5, -3), (7.5, 3.5)):
        solid(b, "concrete", rect(1.4, 1.4, h + 1.85, x, y), rect(1.2, 1.2, h + 2.7, x, y), rect(1.6, 1.6, h + 2.7, x, y), rect(1.6, 1.6, h + 2.9, x, y))
        for s in (-1, 1):
            b.box("dark", (x, y + s * .61, h + 2.35), (.7, .02, .4))
    parts.append(("Roof-col", b, (0, 0, 0), 0))
    # Walkways around the basin, which is 20.2 m long, 8 m wide and open to the east.
    b = Prop(76)
    deep = -4.0
    x0, x1, y0, y1, bx, by = -w / 2 + .4, w / 2, -d / 2 + .4, d / 2 - .4, -7.2, 4.0
    for points in ([(x0, y0), (bx, y0), (bx, y1), (x0, y1)], [(bx, y0), (x1, y0), (x1, -by), (bx, -by)], [(bx, by), (x1, by), (x1, y1), (bx, y1)]):
        flat(b, "concrete_floor", [(x, y, .01) for x, y in points])
    flat(b, "concrete", [(bx, -by, deep), (x1, -by, deep), (x1, -by, 0), (bx, -by, 0)][::-1])
    flat(b, "concrete", [(bx, by, deep), (x1, by, deep), (x1, by, 0), (bx, by, 0)])
    flat(b, "concrete", [(bx, by, deep), (bx, -by, deep), (bx, -by, 0), (bx, by, 0)][::-1])
    for s, y0_, y1_ in ((-1, -d / 2, -by), (1, by, d / 2)):
        flat(b, "concrete", [(x1, y0_, deep), (x1, y1_, deep), (x1, y1_, 0), (x1, y0_, 0)])
        flat(b, "concrete", [(-4, s * d / 2, deep), (x1, s * d / 2, deep), (x1, s * d / 2, .3), (-4, s * d / 2, .3)][::-s])
    for y in (-by - .12, by + .12):
        b.box("iron", ((bx + x1) / 2, y, .03), (x1 - bx, .22, .08))
        for i in range(5):
            b.tube("iron", [(bx + 2 + i * 4, y * 1.05, 0), (bx + 2 + i * 4, y * 1.05, .28)], [.10, .15], 10)
        for i in range(9):
            b.box("wood_dark", (bx + 1 + i * 2.3, math.copysign(by - .08, y), -1.2), (.24, .18, 2.2), grain=2)
    b.box("iron", (bx - .12, 0, .03), (.22, 2 * by + .4, .08))
    parts.append(("Floor-col", b, (0, 0, 0), 0))
    return parts


def hull(b, stations, below, above, water=0.05):
    """Port and starboard sides through (y, half beam at deck, deck height, half beam at chine, chine height, keel)."""
    for s in (-1, 1):
        for material, rows in ((above, [[(s * k, y, dz), (s * (k * .45 + c * .55), y, (dz + cz) / 2 + .1), (s * c, y, cz)] for y, k, dz, c, cz, keel in stations]),
                               (below, [[(s * c, y, cz), (0, y, keel)] for y, k, dz, c, cz, keel in stations])):
            b.grid(material, rows, flip=s > 0)


def patrol_boat():
    """A motor launch, 17 m long. Its waterline is at the origin."""
    b = Prop(77)
    g = "paint_grey"
    st = [(-8.6, .05, 1.75, .02, 1.0, .9), (-7.6, .72, 1.62, .22, .50, .1), (-6.2, 1.35, 1.46, .72, .25, -.4), (-4.2, 1.85, 1.28, 1.35, .10, -.6), (-1.5, 2.08, 1.14, 1.75, .02, -.65),
          (1.8, 2.08, 1.06, 1.82, 0, -.6), (5.0, 1.95, 1.04, 1.72, 0, -.5), (8.0, 1.70, 1.06, 1.50, 0, -.4)]
    hull(b, st, "rust", g)
    y, k, dz, c, cz, keel = st[-1]
    flat(b, g, [(-c, y, cz), (-k, y, dz), (k, y, dz), (c, y, cz)][::-1])
    flat(b, g, [(-c, y, cz), (c, y, cz), (0, y, keel)][::-1])
    for p, q in zip(st, st[1:]):
        flat(b, "deck", [(-p[1], p[0], p[2]), (p[1], p[0], p[2]), (q[1], q[0], q[2]), (-q[1], q[0], q[2])])
    for s in (-1, 1):
        b.tube(g, [(s * p[1], p[0], p[2] + .02) for p in st], .055, 6)
        b.tube("rust", [(s * (p[1] * .75 + p[3] * .25 + .03), p[0], p[2] * .72) for p in st[1:]], .04, 5)
        posts = [V((s * (p[1] - .07), p[0], p[2])) for p in st[1:]]
        stations = [posts[0]] + [posts[i].lerp(posts[i + 1], t) for i in range(len(posts) - 1) for t in (.5, 1)]
        for p in stations:
            b.tube("steel", [p, p + Z * .85], .018, 5, False)
        for z in (.42, .84):
            b.tube("steel", [p + Z * z for p in stations], .010, 4, False)
    # Wheelhouse with a sloping front, an open bridge above it and a trunk cabin behind.
    top = lambda y: 1.15
    house = lambda z, grow=0.0, front=0.0: [(x, y, z) for x, y in ((-.95 - grow, -2.3 - grow + front), (.95 + grow, -2.3 - grow + front), (1.30 + grow, -1.7 + front * .5), (1.30 + grow, 1.1 + grow), (-1.30 - grow, 1.1 + grow), (-1.30 - grow, -1.7 + front * .5))]
    solid(b, g, house(1.05), house(2.15, 0, .10), top=False)
    solid(b, "dark_glass", house(2.15, -.04, .10), house(2.75, -.07, .25), top=False)
    for p, q in zip(house(2.15, 0, .10), house(2.75, -.03, .25)):
        b.tube(g, [p, q], .045, 5, False)
    for s in (-.42, .42, 0):
        b.tube(g, [(s, -2.2, 2.15), (s, -2.05, 2.75)], .03, 5, False)
    for s in (-1, 1):
        for y in (-.9, -.1, .6):
            b.tube(g, [(s * 1.30, y, 2.15), (s * 1.27, y, 2.75)], .035, 5, False)
    solid(b, g, house(2.72, .0, .2), house(2.76, .12, .1), house(2.86, .12, .1), bottom=True)
    solid(b, g, house(2.86, -.10, .5), house(3.45, -.06, .4), top=False)
    solid(b, g, house(3.45, -.10, .5)[::-1], house(2.88, -.14, .55)[::-1], top=False)
    flat(b, "deck", house(2.90, -.12, .5))
    flat(b, "dark_glass", [(-.85, -1.80, 3.45), (.85, -1.80, 3.45), (.80, -1.62, 3.80), (-.80, -1.62, 3.80)], True)
    b.box(g, (0, -1.35, 3.25), (.5, .35, .75))
    b.tube("iron", [(0, -1.35, 3.62), (0, -1.35, 3.70)], [.14, .10], 12)
    # Mast.
    b.tube(g, [(0, 1.0, 2.8), (0, 1.15, 6.4)], [.07, .035], 8)
    for s in (-1, 1):
        b.tube(g, [(s * .8, .9, 2.86), (0, 1.09, 5.0)], .030, 6)
        b.tube("wire", [(0, 1.15, 6.2), (s * 1.6, 6.5, 1.1)], .008, 3, False)
        b.tube("wire", [(s * .9, 1.12, 5.4), (s * 1.5, 1.6, 1.1)], .006, 3, False)
    b.tube(g, [(-1.0, 1.12, 5.4), (1.0, 1.12, 5.4)], .025, 6)
    b.tube("wire", [(0, 1.15, 6.35), (0, -8.3, 1.8)], .008, 3, False)
    b.box("lamp_glass", (0, 1.05, 5.75), (.10, .10, .16))
    ring = [(.34 * math.cos(t), 1.15, 6.0 + .34 * math.sin(t)) for t in [math.tau * i / 16 for i in range(17)]]
    b.tube("iron", ring, .012, 4, False)
    # Trunk cabin, hatches, ventilators and lockers.
    solid(b, g, rect(1.7, 3.0, 1.0, 0, 3.0), rect(1.6, 2.9, 1.62, 0, 3.0), rect(1.4, 2.7, 1.70, 0, 3.0))
    for y in (2.0, 2.8, 3.6):
        for s in (-1, 1):
            b.tube("dark_glass", [(s * .80, y, 1.36), (s * .835, y, 1.36)], .11, 12)
            b.tube("brass", [(s * .81, y, 1.36), (s * .825, y, 1.36)], .14, 12)
    b.box("deck", (0, 2.6, 1.73), (.8, .9, .10), grain=1)
    for x, y in ((-.55, 4.05), (.55, 1.75), (.75, -3.6), (-.75, -3.6)):
        z = 1.65 if y > 0 else 1.2
        b.tube(g, [(x, y, z), (x, y, z + .45), (x, y - .06, z + .58), (x, y - .22, z + .62)], [.08, .08, .10, .15], 10)
        b.tube("dark", [(x, y - .20, z + .62), (x, y - .225, z + .62)], .13, 10)
    b.box(g, (0, -4.2, 1.40), (1.0, .9, .30))
    b.box("deck", (0, -4.2, 1.57), (.9, .8, .04), grain=1)
    b.box("canvas_olive", (1.2, 5.6, 1.28), (.7, 1.4, .46))
    crate(b, (.8, .7, .55), (-1.0, 5.3, 1.04), 8)
    crate(b, (.7, .7, .5), (-1.05, 6.2, 1.04), -6)
    for s in (-1, 1):                  # a raft on each side of the bridge
        b.tube("canvas", [(s * 1.5, y0, z0) for y0, z0 in ((-.6, 2.5), (-.6, 2.0), (.6, 2.0), (.6, 2.5), (-.6, 2.5))], .07, 7, False)
        for y in (-7.0, 7.4):
            b.tube("iron", [(s * (.45 if y < 0 else 1.2), y, 1.1), (s * (.45 if y < 0 else 1.2), y, 1.75 if y < 0 else 1.28)], .06, 8)
    boat_gun(b, V((0, -5.55, 1.40)), 1)
    boat_gun(b, V((0, 6.9, 1.05)), -1)
    b.tube("iron", [(0, -8.55, 1.75), (0, -8.75, 2.6)], .02, 5)
    for i, y in enumerate((-3.2, .4, 3.8)):    # tyres as fenders, towards the pier
        c = V((-2.12 if i else -1.98, y, .55))
        b.tube("rubber", [c + V((0, .24 * math.cos(t), .24 * math.sin(t))) for t in [math.tau * j / 12 for j in range(13)]], .085, 6, False)
        b.tube("rope", [c + V((.06, 0, .24)), c + V((.12, 0, .75))], .012, 4, False)
    return b


def boat_gun(b, c, way):
    m = turn(0 if way > 0 else 180)
    q = lambda x, y, z: c + m @ V((x, y, z))
    b.tube("paint_grey", [q(0, 0, -.35), q(0, 0, .45), q(0, 0, .75)], [.36, .20, .16], 12)
    b.box("iron", q(0, .1, .90), (.16, .8, .18), m)
    b.tube("iron", [q(0, -.25, .92), q(0, -1.55, 1.12), q(0, -1.75, 1.15)], [.05, .035, .05], 8)
    for s in (-1, 1):
        flat(b, "paint_grey", [q(s * .10, -.32, .50), q(s * .62, -.22, .50), q(s * .58, -.16, 1.25), q(s * .10, -.26, 1.35)], True)
    b.box("iron", q(0, .55, .80), (.40, .05, .30), m)


def submarine():
    """A coastal submarine, 24 m long. Its waterline is at the origin."""
    b = Prop(78)
    g = "paint_grey"
    rows = []
    for y, r, sink in ((-12, .12, -.1), (-11.2, .55, -.3), (-9.5, 1.05, -.6), (-7, 1.55, -.9), (-3, 1.95, -1.1), (3, 1.95, -1.1), (7, 1.55, -.9), (10, .9, -.5), (12, .15, -.2)):
        rows.append([(math.cos(t) * r * 1.05, y, sink + math.sin(t) * r) for t in [math.tau * k / 20 for k in range(21)]])
    b.grid(g, rows, closed=True, flip=True)
    deck = [(-11.9, .10, .62), (-10, .42, .74), (-6, .72, .92), (0, .85, .98), (6, .72, .92), (10, .40, .72), (11.6, .12, .55)]
    for p, q in zip(deck, deck[1:]):
        flat(b, "deck", [(-p[1], p[0], p[2]), (p[1], p[0], p[2]), (q[1], q[0], q[2]), (-q[1], q[0], q[2])])
        for s in (-1, 1):
            flat(b, g, [(s * p[1], p[0], p[2]), (s * p[1] * 1.25, p[0], 0), (s * q[1] * 1.25, q[0], 0), (s * q[1], q[0], q[2])][::s], True)
    # Tower.
    oval = lambda a, c, z, y=0.0: [(math.cos(t) * a * (1 if math.sin(t) > -.2 else .85), y + math.sin(t) * c, z) for t in [math.tau * k / 16 for k in range(16)]]
    solid(b, g, oval(.85, 1.7, .9), oval(.80, 1.6, 2.1), oval(.95, 1.75, 2.2), oval(.95, 1.75, 3.0), top=False)
    solid(b, g, oval(.88, 1.66, 3.0)[::-1], oval(.88, 1.66, 2.25)[::-1], top=False)
    flat(b, "deck", oval(.9, 1.7, 2.25))
    rail = [V(p) for p in ((-.75, 1.5, 0), (-.95, 2.6, 0), (-.6, 3.5, 0), (.6, 3.5, 0), (.95, 2.6, 0), (.75, 1.5, 0))]
    flat(b, g, [p + Z * 2.2 for p in rail][::-1], True)
    for z in (2.7, 3.15):
        b.tube("steel", [p + Z * z for p in rail], .018, 5, False)
    for p in rail:
        b.tube("steel", [p + Z * 2.2, p + Z * 3.15], .018, 5, False)
    b.tube(g, [(0, .3, 2.3), (0, .3, 4.6)], .09, 8)
    b.tube("steel", [(0, .3, 4.6), (0, .3, 5.3), (0, .1, 5.36)], .045, 8)
    b.tube(g, [(.2, .9, 2.3), (.2, .9, 4.1)], .07, 8)
    b.tube("steel", [(.2, .9, 4.1), (.2, .9, 4.7)], .035, 8)
    boat_gun(b, V((0, 2.7, 2.35)), -1)
    b.tube(g, [(0, -3.6, .9), (0, -3.6, 1.35)], [.40, .22], 12)
    b.box("iron", (0, -3.4, 1.52), (.26, 1.1, .28))
    b.tube("iron", [(0, -3.8, 1.55), (0, -6.0, 1.80)], [.08, .05], 10)
    b.tube("wire", [(0, -11.8, .8), (0, -1.6, 3.1)], .012, 3, False)
    b.tube("wire", [(0, 3.5, 3.1), (0, 11.4, .7)], .012, 3, False)
    for s in (-1, 1):
        for i in range(12):
            y = -8 + i * 1.4
            b.box("dark", (s * (1.05 - abs(y) * .035), y, .48), (.10, .55, .07))
    return b


def pier():
    """Four metres of a wooden pier along X, 3 m wide. The deck is at the origin."""
    b = Prop(79)
    n = 17
    for i in range(n):
        b.box("planks_grey", (4 * ((i + .5) / n - .5), b.rng.uniform(-.03, .03), -.04), (4 / n - .018, 3.0 + b.rng.uniform(-.06, .08), .08), turn(b.rng.uniform(-.5, .5)), .005, 1)
    for y in (-1.15, 0, 1.15):
        b.box("wood_dark", (0, y, -.21), (4.0, .20, .26), grain=0)
    for x in (-1.0, 1.0):
        b.box("wood_dark", (x, 0, -.42), (.24, 3.3, .22), grain=1)
        for s in (-1, 1):
            high = b.rng.choice((.18, .62, .55))
            b.tube("wood_dark", [(x, s * 1.62, -4.0), (x, s * 1.60, high)], [.17, .15], 9)
            b.tube("iron", [(x, s * 1.60, high - .06), (x, s * 1.60, high + .02)], [.165, .12], 9)
        b.tube("wood_dark", [(x, -1.5, -.6), (x, 1.5, -2.6)], .07, 5)
    return b


def quay():
    """Four metres of a quay wall along X, facing the water at the front. Its top is at the origin."""
    b = Prop(80)
    x = -2.0
    for w in (1.05, .95, 1.10, .90):
        b.box("quay_stone", (x + w / 2, .42, -.16), (w - .015, .92, .36), jitter=.006)
        x += w
    z = -.34
    for row in range(5):
        x, first = -2.0, True
        while x < 1.99:
            w = min(b.rng.uniform(.7, 1.25) * (.6 if first and row % 2 else 1), 2.0 - x)
            if 2.0 - x - w < .3:
                w = 2.0 - x
            b.box("quay_stone", (x + w / 2, .40 + b.rng.uniform(-.015, .015), z - .29), (w - .02, .80, .56), jitter=.006)
            x, first = x + w, False
        z -= .58
    b.box("wood_dark", (-1.4, -.09, -1.35), (.26, .16, 2.4), grain=2)
    b.box("wood_dark", (.6, -.09, -1.35), (.26, .16, 2.4), grain=2)
    return b


def bollard():
    b = Prop(81)
    b.tube("iron", [(0, 0, 0), (0, 0, .05), (0, 0, .07), (0, 0, .34), (0, 0, .40), (0, 0, .50), (0, 0, .55)], [.25, .25, .15, .13, .22, .22, .10], 14)
    return b


def rope_coil():
    b = Prop(82)
    points = []
    for i in range(15 * 6 + 1):
        t, turnn = math.tau * i / 15, i / 15
        r = .46 - .035 * abs((turnn % 3) - 1.5) + b.rng.uniform(-.012, .012)
        points.append((math.cos(t) * r, math.sin(t) * r, .035 + turnn * .042))
    points += [(.55, -.25, .06), (.9, -.35, .03), (1.15, -.1, .03), (1.0, .2, .03)]
    b.tube("rope", points, .033, 6)
    return b


def drum(b, c, material, lying=None):
    c = V(c)
    z = [0, .02, .28, .30, .32, .56, .58, .60, .86, .88]
    r = [.285, .295, .285, .305, .285, .285, .305, .285, .295, .285]
    axis = V((0, 0, 1)) if lying is None else turn(lying) @ V((1, 0, 0))
    b.tube(material, [c + axis * v for v in z], r, 16)


def oil_drums():
    """A group of four, one of them on its side."""
    b = Prop(83)
    drum(b, (-.35, .1, 0), "rust")
    drum(b, (.30, .28, 0), "metal_green")
    drum(b, (.12, -.38, 0), "rust")
    drum(b, (.75, -.55, .30), "metal_green", 28)
    return b


def oil_drum():
    b = Prop(84)
    drum(b, (0, 0, 0), "rust")
    return b


def tarp_stack():
    """Crates under a tarpaulin tied down with rope."""
    b = Prop(85)
    r, rows = b.rng, []
    w, d, h = 2.6, 1.7, 1.45
    for i in range(9):
        y = d * (i / 8 - .5)
        lower = .10 if i in (0, 8) else 0
        row = []
        for k in range(15):
            t = k / 14
            side = min(t, 1 - t) * 2
            x = w * (t - .5) * (1.06 if side < .1 else 1)
            z = h if .25 < t < .75 else h * min(side / .5, 1) ** .55
            x = max(min(x * 1.55, w / 2), -w / 2) if side < .5 else x
            row.append((x + r.uniform(-.03, .03), y * (1.05 if i in (0, 8) else 1) + r.uniform(-.02, .02), max(z - lower * 1.5 + r.uniform(-.05, .05), .02)))
        rows.append(row)
    b.grid("canvas_olive", rows)
    for s, i in ((-1, 0), (1, 8)):
        foot = [(p[0], p[1] + s * .05, .02) for p in rows[i]]
        b.grid("canvas_olive", [rows[i], foot], flip=s < 0)
    for y in (-.45, .45):
        b.tube("rope", [(-w / 2 - .05, y, .05), (-w / 2 - .02, y, h * .75), (-w * .26, y, h + .04), (w * .26, y, h + .04), (w / 2 + .02, y, h * .75), (w / 2 + .05, y, .05)], .016, 5)
    return b


def crate_heap():
    """A big pile of crates, as unloaded from a ship."""
    b = Prop(86)
    r = b.rng
    for x, y, a, s in ((-1.25, -.7, 3, 1.15), (.05, -.8, -2, 1.15), (1.30, -.65, 4, 1.1), (-1.2, .62, -3, 1.15), (.08, .60, 2, 1.15), (1.32, .68, -5, 1.05)):
        crate(b, (s, s, s * .92), (x, y, 0), a)
    for x, y, a, s in ((-.95, -.45, 9, 1.1), (.35, -.35, -6, 1.1), (-.50, .70, 5, 1.05)):
        crate(b, (s, s, s * .9), (x, y, 1.05), a)
    crate(b, (1.5, .7, .55), (.95, .75, .98), 12)
    crate(b, (1.3, .65, .50), (-.35, .02, 2.02), -14)
    crate(b, (.85, .85, .8), (2.35, -.35, 0), 22)
    return b


def ammo_crates():
    """Flat green boxes with rope handles."""
    b = Prop(87)
    for x, y, z, a in ((-.55, -.25, 0, 2), (.50, -.22, 0, -3), (-.52, .36, 0, -1), (.52, .38, 0, 3), (-.35, .05, .34, 6), (.62, .10, .34, -4), (.05, .08, .68, 11)):
        m = turn(a)
        c = V((x, y, z))
        b.box("metal_green", c + Z * .16, (.95, .50, .30), m, .004)
        b.box("metal_green", c + Z * .325, (.98, .53, .03), m)
        for s in (-1, 1):
            b.box("metal_green", c + m @ V((s * .34, 0, .16)), (.06, .53, .32), m)
            b.tube("rope", [c + m @ V((s * .48, -.10, .22)), c + m @ V((s * .54, 0, .16)), c + m @ V((s * .48, .10, .22))], .012, 5, False)
    return b


def lamp_post():
    """A street lamp with its bulb at 4 m."""
    b = Prop(88)
    solid(b, "concrete", rect(.36, .36, 0), rect(.28, .28, .25))
    b.tube("iron", [(0, 0, .2), (0, 0, 4.2), (0, -.15, 4.45), (0, -.55, 4.50)], [.06, .04, .035, .03], 8)
    rows = [[(math.cos(t) * r, -.62 + math.sin(t) * r, z) for t in [math.tau * k / 16 for k in range(17)]] for r, z in ((.26, 4.28), (.18, 4.38), (.05, 4.50))]
    b.grid("iron", rows, closed=True)
    b.grid("cream", rows, closed=True, flip=True)
    b.tube("lamp_glass", [(0, -.62, 4.22), (0, -.62, 4.30), (0, -.62, 4.40)], [.03, .07, .03], 10)
    return b


def gangplank():
    """From a pier down to a deck, along X: 2.6 m long, falling .45 m."""
    b = Prop(89)
    lean = turn(10, "Y")
    b.box("planks_grey", (0, 0, -.20), (2.7, .8, .06), lean, grain=0)
    for i in range(6):
        x = -1.1 + i * .44
        b.box("wood_dark", (x, 0, -.155 - x * .176), (.05, .78, .04), lean)
    for s in (-1, 1):
        for x in (-1.2, 0, 1.2):
            b.tube("wood_dark", [(x, s * .38, -.2 - x * .176), (x, s * .38, .72 - x * .176)], .022, 5)
        b.tube("rope", [(-1.2, s * .38, .92), (-.6, s * .38, .74), (0, s * .38, .71), (.6, s * .38, .54), (1.2, s * .38, .50)], .013, 5, False)
    return b


def rangefinder():
    """Measures the distance for the coastal guns. The box at its foot holds the cable to cut."""
    b = Prop(94)
    g = "paint_grey"
    solid(b, "concrete", rect(.8, .8, 0), rect(.7, .7, .18))
    b.tube(g, [(0, 0, .18), (0, 0, 1.15)], [.16, .11], 12)
    b.tube(g, [(-1.25, 0, 1.32), (-1.05, 0, 1.32), (1.05, 0, 1.32), (1.25, 0, 1.32)], [.15, .115, .115, .15], 14)
    for s in (-1, 1):
        b.tube("dark_glass", [(s * 1.14, -.13, 1.32), (s * 1.14, -.165, 1.32)], .08, 12)
        b.tube("iron", [(s * .12, .10, 1.34), (s * .12, .26, 1.34)], [.04, .05], 10)
        b.tube("iron", [(s * .35, .08, 1.15), (s * .35, .26, 1.10)], .02, 6)
    b.box(g, (0, 0, 1.24), (.42, .30, .18))
    b.box("metal_green", (.0, .42, .34), (.46, .24, .56))
    b.box("black", (0, .545, .38), (.34, .012, .34))
    b.tube("black", [(.16, .42, .10), (.30, .55, .03), (.7, .8, .025), (1.5, .9, .025), (2.3, 1.4, .025)], .022, 6)
    b.tube("black", [(0, .36, .60), (0, .20, .85), (0, .12, 1.12)], .018, 6)
    return b


def hoist():
    """Lifts shells from the store to the guns: a motor, a chain and a tray."""
    b = Prop(95)
    for s in (-1, 1):
        b.box("steel", (s * .62, .10, 1.2), (.10, .12, 2.4))
        b.box("steel", (s * .62, .0, .05), (.16, .9, .10))
    b.box("steel", (0, .10, 2.42), (1.50, .16, .16))
    for s in (-1, 1):
        for i in range(12):
            b.box("iron", (s * .30, .10, 1.05 + i * .11), (.022 if i % 2 else .05, .05 if i % 2 else .022, .09))
    b.box("steel", (0, -.02, .86), (1.0, .55, .06))
    for i in range(4):
        x = -.33 + i * .22
        b.tube("brass", [(x, .20, .98), (x, -.15, .98)], .062, 10)
        b.tube("paint_grey", [(x, -.15, .98), (x, -.30, .98), (x, -.40, .98), (x, -.46, .98)], [.058, .056, .036, .004], 10)
    b.box("metal_green", (.0, .30, .36), (.75, .36, .62))
    b.tube("iron", [(.38, .30, .40), (.52, .30, .40)], [.18, .18], 14)
    b.box("black", (-.16, .10, .42), (.26, .03, .30))
    b.tube("cream", [(-.16, .085, .47), (-.16, .075, .47)], .05, 12)
    return b


def spruce(seed, high, wide):
    """Whorls of drooping branches around a straight trunk."""
    b = Prop(seed)
    r = b.rng
    b.tube("bark", [(0, 0, -.2), (0, 0, high * .5), (0, 0, high)], [high * .020, high * .012, .01], 7, False)
    n = int(high * 2.7)
    for i in range(n):
        k = i / (n - 1)
        z = high * (.09 + .89 * k ** .92)
        reach = wide * ((1 - k) ** .82 * .96 + .05) * r.uniform(.86, 1.08)
        count = 8 if k < .55 else 6 if k < .85 else 4
        spin = r.uniform(0, math.tau)
        for j in range(count):
            t = spin + math.tau * j / count + r.uniform(-.22, .22)
            out, side = V((math.cos(t), math.sin(t), 0)), V((-math.sin(t), math.cos(t), 0))
            length = reach * r.uniform(.80, 1.10)
            lift = .30 * (k - .35)
            a = Z * z
            c = a + out * length * .55 + Z * length * (lift * .55 + .02)
            d = a + out * length + Z * length * (lift - .30)
            w = length * .30 + .10
            tilt_ = Z * r.uniform(-.25, .25)
            wide_ = (side + tilt_).normalized() * w
            up = (Z * .75 + out * .55).normalized()
            for q, uv in (([a - wide_ * .75, c - wide_, c + wide_, a + wide_ * .75], [(0, 0), (.55, 0), (.55, 1), (0, 1)]), ([c - wide_, d - wide_ * .8, d + wide_ * .8, c + wide_], [(.55, 0), (1, 0), (1, 1), (.55, 1)])):
                b.poly(q, "spruce", uv, [up] * 4, True)
                b.poly(q[::-1], "spruce", uv[::-1], [up] * 4, True)
    return b


def crate(b, size, at=(0, 0, 0), angle=0.0):
    import build
    return build.crate(b, size, at, angle)


def spruce_texture():
    """One branch, from left to right, with its twigs and needles."""
    rng = random.Random(8)
    size = 512
    image = np.zeros((size, size, 4), np.float32)
    def needles(x0, y0, angle, length, shade):
        n = int(length / 3.2)
        for i in range(n):
            t = i / n
            x, y = x0 + math.cos(angle) * length * t, y0 + math.sin(angle) * length * t
            for s in (-1, 1):
                g = shade * rng.uniform(.75, 1.2) * (.8 + .35 * t)
                stamp(image, x, y, rng.uniform(13, 21) * (1.1 - .45 * t), 2.3, angle + s * rng.uniform(.45, .95), (.20 * g, .31 * g, .19 * g))
    twigs = []
    for i in range(30):
        t = .02 + .95 * i / 30
        for s in (-1, 1):
            length = size * .50 * math.sin(math.pi * min((t * .82 + .20), 1)) ** .8 * rng.uniform(.80, 1.02)
            twigs.append((t, s, length))
    rng.shuffle(twigs)
    for i, (t, s, length) in enumerate(twigs):
        needles(size * t * .98, size / 2, s * rng.uniform(.80, 1.12), min(length, size * .47 / math.sin(.95)), .55 + .55 * i / len(twigs))
    needles(0, size / 2, 0, size * .97, 1.1)
    save(image, "spruce")


def camo_texture():
    """A net of cord with strips of cloth, which can be repeated."""
    rng = random.Random(9)
    size = 512
    image = np.zeros((size, size, 4), np.float32)
    y, x = np.mgrid[0:size, 0:size]
    cell = size / 16
    cord = (np.abs((x + y) % cell - cell / 2) < 1.5) | (np.abs((x - y) % cell - cell / 2) < 1.5)
    image[cord] = (.23, .20, .12, 1)
    colours = ((.33, .33, .17), (.25, .28, .14), (.42, .36, .22), (.30, .24, .13))
    for i in range(720):
        px, py, a, c, g = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(0, math.pi), rng.choice(colours), rng.uniform(.6, 1.15)
        length, width = rng.uniform(26, 60), rng.uniform(5, 9)
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                if -70 < px + dx < size + 70 and -70 < py + dy < size + 70:
                    stamp(image, px + dx, py + dy, length, width, a, [v * g for v in c])
    save(image, "camo_net")


PROPS = {"truck": truck, "car": car, "sandbag_nest": sandbag_nest, "sandbag_wall": sandbag_wall, "flak": flak, "coastal_gun": coastal_gun, "shells": shells, "camo_net": camo_net,
         "yard_wall": yard_wall, "gate_post": gate_post, "gate_leaf": gate_leaf, "guard_tower": guard_tower, "searchlight": searchlight, "sentry_box": sentry_box,
         "command_bunker": command_bunker, "store_bunker": store_bunker, "office": office, "lean_to": lean_to, "warehouse": warehouse, "submarine_pen": submarine_pen,
         "patrol_boat": patrol_boat, "submarine": submarine, "pier": pier, "quay": quay, "bollard": bollard, "rope_coil": rope_coil, "oil_drums": oil_drums, "oil_drum": oil_drum,
         "tarp_stack": tarp_stack, "crate_heap": crate_heap, "ammo_crates": ammo_crates, "lamp_post": lamp_post, "gangplank": gangplank, "rangefinder": rangefinder, "hoist": hoist,
         "spruce_01": lambda: spruce(91, 10.5, 2.7), "spruce_02": lambda: spruce(92, 8.0, 2.2), "spruce_03": lambda: spruce(93, 5.0, 1.6)}

# As in build.py, but several boxes are possible: (width, depth, height, x, y, z, angle).
SOLID = {"truck": [(2.2, 6.3, 2.7, 0, 0, 0, 0)], "car": [(1.6, 3.6, 1.1, 0, 0, 0, 0)], "sandbag_wall": [(2.4, .7, .95, 0, 0, 0, 0)],
         "sandbag_nest": [(1.5, .65, .95, 2.55 * math.cos(math.radians(a)), 2.55 * math.sin(math.radians(a)), 0, a + 90) for a in range(-200, 21, 27)],
         "flak": [(1.2, 1.2, 1.3, 0, 0, 0, 0)], "coastal_gun": [(3.0, 3.0, .22, 0, 0, 0, 0), (2.6, 2.0, 2.4, 0, -.1, 0, 0)],
         "yard_wall": [(4, .44, 2.9, 0, 0, 0, 0)], "gate_post": [(.8, .8, 3, 0, 0, 0, 0)], "gate_leaf": [(2.3, .12, 2.3, 1.15, 0, 0, 0)],
         "guard_tower": [(3, 3, .16, 0, 0, 4.84, 0)] + [(.4, .4, 4.8, x, y, 0, 0) for x in (-1.35, 1.35) for y in (-1.35, 1.35)],
         "sentry_box": [(1.44, 1.44, 2.3, 0, 0, 0, 0)], "searchlight": [(.6, .6, 1.4, 0, 0, 0, 0)],
         "command_bunker": [(13, 9, 3.2, 0, 0, 0, 0), (6.2, 8.7, 2.6, -3.3, 0, 3.2, 0), (6.3, .3, .9, 3.3, 4.35, 3.2, 0), (.3, 2.5, .9, 6.35, 3.1, 3.2, 0)],
         "office": [(11.2, 11.2, 9, 0, 0, 0, 0)], "lean_to": [(3.5, 2.5, 2.6, 0, 0, 0, 0)], "patrol_boat": [(3.6, 15, 1.1, 0, .5, 0, 0), (2.6, 3.4, 3.4, 0, -.6, 0, 0)],
         "submarine": [(2.6, 22, .9, 0, 0, 0, 0), (1.8, 3.4, 3.0, 0, 0, 0, 0)], "pier": [(4, 3, .3, 0, 0, -.3, 0)], "bollard": [(.4, .4, .5, 0, 0, 0, 0)],
         "oil_drums": [(1.3, 1.1, .9, 0, 0, 0, 0)], "oil_drum": [(.6, .6, .9, 0, 0, 0, 0)], 
         "crate_heap": [(3.9, 2.6, 1.05, 0, 0, 0, 0), (2.6, 2.2, 2.0, -.2, 0, 0, 0)], "ammo_crates": [(2.1, 1.2, .8, 0, 0, 0, 0)], "lamp_post": [(.4, .4, 4, 0, 0, 0, 0)]}
