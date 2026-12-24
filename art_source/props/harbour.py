"""Models for the harbour: defences, vehicles, ships and quays. Built by build.py."""
from kit import *


def lamp(b, c, r, facing=(0, -1, 0), deep=1.6, paint="iron"):
    """A round lamp with a rim and glass."""
    c, d = V(c), V(facing).normalized()
    b.tube(paint, [c - d * r * deep, c - d * r * deep * .8, c - d * r * .35, c, c + d * r * .12], [r * .15, r * .62, r * .98, r, r * 1.06], 16)
    b.tube("lens", [c + d * r * .1, c + d * r * .22, c + d * r * .30], [r * .92, r * .72, r * .02], 16, False)


def wheel(b, centre, r, w, paint="paint_olive", lugs=0, bolts=5, sides=(-1, 1), n=22):
    """A tyre on an axle along X. Lugs are blocks of tread across it. Only the given sides have a rim."""
    c = V(centre)
    at = lambda x: c + V((x, 0, 0))
    b.tube("rubber", [at(x * w) for x in (-.5, -.47, -.36, -.30, .30, .36, .47, .5)], [r * k for k in (.62, .86, .97, 1.0, 1.0, .97, .86, .62)], n, False)
    for i in range(lugs):
        t = math.tau * i / lugs
        for s in (-1, 1):
            m = turn(math.degrees(t) + s * 180 / lugs / 2, "X")
            b.box("rubber", c + m @ V((s * w * .25, 0, r * 1.005)), (w * .42, r * 3.2 / lugs, r * .05), m)
    for s in sides:         # a dished rim with a hub and bolts
        rim = [(s * w * .47, .64), (s * w * .50, .62), (s * w * .47, .56), (s * w * .30, .50), (s * w * .34, .24), (s * w * .46, .20), (s * w * .47, .0001)]
        b.tube(paint, [at(x) for x, _ in rim], [r * k for _, k in rim], n - 4, False)
        b.tube("dark", [at(s * w * .28), at(s * w * .29)], r * .64, n - 4)
        b.tube("iron", [at(s * w * .44), at(s * w * .54), at(s * w * .56)], [r * .15, r * .14, r * .08], 10)
        for i in range(bolts):
            t = math.tau * i / bolts
            p = c + V((s * w * .37, math.cos(t) * r * .36, math.sin(t) * r * .36))
            b.tube("iron", [p, p + V((s * w * .06, 0, 0))], r * .045, 6)


def fender(b, material, centre, r, x0, x1, start, stop, lip=.05):
    """A rounded mudguard around an axle along X, between two angles measured from the front."""
    cy, cz = centre
    deep = lambda x, d: (x0 + (x1 - x0) * x, d)
    across = [deep(0, 0), deep(.12, .012), deep(.5, .022), deep(.84, .006), deep(.96, -.018), deep(1, -.018 - lip)]
    rows = []
    for i in range(15):
        t = math.radians(start + (stop - start) * i / 14)
        rows.append([(x, cy - math.cos(t) * (r + d), cz + math.sin(t) * (r + d)) for x, d in across])
    shell(b, material, rows, ((x0 + x1) / 2, cy, cz))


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
    """A canvas cover on hoops, sagging between them and gathered at its lower edge."""
    rows, n = [], (bows - 1) * 6
    for i in range(n + 1):
        t = i / n
        sag = .055 * math.sin(math.pi * (i % 6) / 6) ** 1.4
        a, top = w / 2 - sag * .6, high - sag
        side = [(-a - .025 - .018 * math.sin(i * 2.1), 0), (-a - .012 * math.sin(i * 2.1), .12), (-a, .35), (-a, .62)]
        row = [(x, low + (top - low) * k) for x, k in side]
        row += [(-math.cos(k) * a, low + (top - low) * (.68 + .32 * math.sin(k))) for k in [math.pi / 2 * j / 5 for j in range(1, 5)]]
        row += [(0, top)]
        row += [(-x, z) for x, z in row[-2::-1]]
        rows.append([(x, y0 + (y1 - y0) * t, z) for x, z in row])
    b.grid(material, rows, flip=False)
    b.grid("dark", [[(x * .98, y, z - .01) for x, y, z in r] for r in rows], flip=True)
    front = rows[0]
    flat(b, material, front[::-1])
    for i in range(0, n + 1, 6):             # the hoops show through
        b.tube(material, [(x * 1.004, y, z + .006) for x, y, z in rows[i][1:-1]], .022, 6, False)
    return rows


def truck():
    """A three-tonner with a canvas cover."""
    b = Prop(51)
    b.round = 2.6
    p = "paint_olive"
    for x in (-.42, .42):
        b.box("iron", (x, 0, .66), (.09, 6.1, .17))
    for s in (-1, 1):
        wheel(b, (s * .82, -2.15, .47), .47, .24, lugs=18, sides=(s,))
        for x in (.63, .89):
            wheel(b, (s * x, 1.75, .47), .47, .22, lugs=18, sides=(s,) if x > .8 else ())
        fender(b, p, (-2.15, .50), .60, s * .52, s * 1.06, -2, 172, .07)
        b.box(p, (s * .88, -1.02, .55), (.38, 1.35, .05))                         # running board
        for y in (-1.45, -.60):
            b.box("iron", (s * .70, y, .50), (.40, .05, .05))
        b.box(p, (s * .80, 1.75, 1.0), (.50, 1.30, .03))
        lamp(b, (s * .72, -2.92, 1.06), .125, paint=p)
        b.tube("iron", [(s * .72, -2.80, 1.02), (s * .72, -2.74, .82)], .02, 6)
        b.tube("iron", [(s * .98, -1.62, 1.5), (s * 1.14, -1.66, 1.62), (s * 1.14, -1.66, 1.70)], .010, 5)
        b.tube("iron", [(s * 1.14, -1.64, 1.72), (s * 1.14, -1.67, 1.72)], .085, 12)     # mirror
        b.tube("iron", [(s * .98, -3.12, .70), (s * .98, -3.12, 1.12)], .009, 5)      # shows the driver how wide the truck is
        b.tube("white_paint", [(s * .98, -3.12, 1.10), (s * .98, -3.12, 1.16)], .024, 8)
        b.box("rubber", (s * .76, 2.42, .50), (.50, .015, .42))                      # mud flap
        b.tube("iron", [(s * .40, -3.16, .62), (s * .40, -3.26, .62), (s * .40, -3.27, .67)], .025, 6)
    b.box("iron", (0, -3.12, .62), (2.08, .09, .19))
    b.box("chalk", (.0, -3.17, .62), (.42, .01, .11))
    # Bonnet with a seam along its top, slots for the hot air and a radiator behind bars.
    loft(b, p, [hood(-2.93, .74, .72, 1.42, .10), hood(-2.3, .86, .72, 1.50, .12), hood(-1.66, 1.12, .72, 1.58, .14)])
    b.tube("iron", [(0, -2.90, 1.425), (0, -2.3, 1.505), (0, -1.68, 1.585)], .012, 6)
    loft(b, p, [hood(-3.0, .72, .74, 1.38, .12), hood(-2.92, .80, .72, 1.45, .12)])
    b.box("dark", (0, -3.0, 1.04), (.58, .02, .54))
    for i in range(10):
        b.box(p, (-.27 + i * .06, -3.015, 1.04), (.020, .035, .56))
    b.tube("iron", [(0, -2.96, 1.44), (0, -2.96, 1.50), (0, -2.96, 1.52)], [.045, .045, .02], 10)
    for s in (-1, 1):
        for i in range(6):
            b.box("dark", (s * (.445 + .012 * i), -2.45 + i * .10, 1.16), (.02, .040, .30))
        b.box("iron", (s * .50, -1.86, 1.30), (.03, .05, .12))
    # Cab.
    solid(b, p, rect(1.86, 1.36, .70, 0, -1.02), rect(1.90, 1.36, 1.46, 0, -1.02), top=False)
    solid(b, "dark_glass", rect(1.78, 1.24, 1.46, 0, -1.02), rect(1.66, 1.08, 2.02, 0, -.98), top=False)
    for sx in (-1, 1):
        for y0, y1 in ((-1.68, -1.56), (-1.02, -1.02), (-.36, -.40)):
            b.tube(p, [(sx * .92, y0, 1.44), (sx * .86, y1, 2.05)], .048, 8, False)
        b.tube("iron", [(sx * .42, -1.705, 1.50), (sx * .30, -1.64, 1.80)], .008, 4, False)       # wiper
    b.tube(p, [(0, -1.67, 1.44), (0, -1.55, 2.05)], .03, 6, False)
    b.box(p, (0, -1.68, 1.47), (1.84, .06, .05))
    solid(b, p, rect(1.80, 1.28, 2.00, 0, -.98, .10), rect(1.88, 1.38, 2.05, 0, -.98, .12), rect(1.80, 1.30, 2.12, 0, -.98, .12), rect(1.50, 1.0, 2.18, 0, -.98, .12), rect(1.0, .6, 2.20, 0, -.98, .1), bottom=True)
    for s in (-1, 1):                                                              # doors
        for y, z, h in ((-1.60, 1.10, .70), (-.50, 1.10, .70)):
            b.box("dark", (s * .950, y, z), (.012, .014, h))
        for z in (.76, 1.45):
            b.box("dark", (s * .945, -1.05, z), (.016, 1.10, .014))
        b.box("iron", (s * .965, -.62, 1.30), (.035, .13, .03))
        for z in (.90, 1.32):
            b.box("iron", (s * .955, -1.58, z), (.03, .07, .05))
    # Load bed.
    b.box("planks_grey", (0, 1.42, 1.02), (2.16, 3.55, .10), grain=1)
    for s in (-1, 1):
        for i, z in enumerate((1.135, 1.29, 1.445)):
            b.box("planks_grey", (s * 1.06, 1.42, z), (.04, 3.55, .145), jitter=.003, grain=1)
        for y in (-.30, .55, 1.42, 2.29, 3.12):
            b.box("iron", (s * 1.09, y, 1.27), (.035, .07, .56))
            b.tube("iron", [(s * 1.09, y, .98), (s * 1.12, y, .98)], .03, 8)
    for y in (3.19, -.35):
        for z in (1.135, 1.29, 1.445):
            b.box("planks_grey", (0, y, z), (2.10, .04, .145), jitter=.003, grain=0)
    rows = tilt(b, -.36, 3.20, 2.14, 1.46, 2.78, 5)
    back = [V(q) for q in rows[-1]]
    flat(b, "dark", [q + V((0, -.02, 0)) for q in back])
    b.tube("canvas_olive", [(-.92, 3.20, 2.56), (-.45, 3.24, 2.60), (.1, 3.23, 2.58), (.5, 3.24, 2.61), (.92, 3.20, 2.56)], [.07, .10, .09, .10, .07], 9)     # the rolled up flap
    for x in (-.5, .5):
        b.tube("rope", [(x, 3.20, 2.74), (x, 3.35, 2.60), (x, 3.24, 2.48)], .010, 5, False)
    for s in (-1, 1):
        for i in range(8):
            y = -.16 + i * .455
            b.tube("rope", [(s * 1.11, y - .06, 1.40), (s * 1.115, y, 1.60), (s * 1.11, y + .06, 1.40)], .009, 4, False)
    b.box("metal_green", (-.86, .15, .72), (.34, .55, .36))                       # toolbox
    b.box("iron", (-1.035, .15, .76), (.015, .08, .10))
    for y in (.02, .26):                                                          # cans in a rack
        b.box("metal_green", (.92, y, .78), (.17, .20, .44))
        b.tube("iron", [(.92, y - .06, 1.01), (.92, y - .04, 1.05), (.92, y + .04, 1.05), (.92, y + .06, 1.01)], .010, 5, False)
    b.box("iron", (.92, .14, .72), (.22, .50, .03))
    b.tube("rubber", [(0, 2.88, .60), (0, 2.90, .60), (0, 3.04, .60), (0, 3.06, .60)], [.30, .36, .36, .30], 18)      # spare wheel under the tail
    b.tube("iron", [(0, 3.12, .80), (0, 3.30, .78)], .035, 8)
    return b


def car():
    """A light open car with ribbed sides, its hood folded back."""
    b = Prop(52)
    b.round = 2.4
    p, half = "paint_olive", .62
    # The body: outlines across the car from the nose to the tail, open between the two ends.
    ring = lambda y, w, low, high, r=.07: [(x, y, z) for x, z in ((-w, low), (w, low), (w, high - r), (w - r * .4, high - r * .3), (w - r * 1.3, high), (-w + r * 1.3, high), (-w + r * .4, high - r * .3), (-w, high - r))][::-1]
    loft(b, p, [ring(-1.76, .50, .46, .74), ring(-1.70, .56, .42, .80), ring(-1.20, .61, .36, .93), ring(-.80, .62, .34, 1.02), ring(-.66, .62, .34, 1.04)])
    loft(b, p, [ring(.80, .62, .34, 1.06), ring(1.22, .61, .36, 1.02), ring(1.62, .57, .44, .82), ring(1.72, .50, .48, .72)])
    b.box(p, (0, .07, .36), (1.24, 1.50, .05))
    for s in (-1, 1):
        b.box(p, (s * .61, .07, .68), (.045, 1.50, .68))
        for z in (.46, .57, .68, .79):                                              # pressed ribs
            b.box(p, (s * .635, -.32, z), (.035, .62, .045))
            b.box(p, (s * .635, .44, z), (.035, .62, .045))
        for y in (-.66, .06, .79):
            b.box("dark", (s * .632, y, .70), (.012, .014, .60))
        for y in (-.02, .70):
            b.box("iron", (s * .655, y, .91), (.035, .10, .025))
        b.box(p, (s * .61, .07, 1.03), (.075, 1.50, .035))
        wheel(b, (s * .70, -1.18, .34), .34, .18, lugs=16, sides=(s,))
        wheel(b, (s * .70, 1.12, .34), .34, .18, lugs=16, sides=(s,))
        fender(b, p, (-1.18, .36), .45, s * .56, s * .85, 0, 172)
        fender(b, p, (1.12, .36), .45, s * .56, s * .85, 8, 180)
        b.box(p, (s * .73, -.03, .33), (.22, 1.52, .035))
        lamp(b, (s * .70, -1.60, .86), .095, paint=p)
        b.tube("iron", [(s * .70, -1.50, .84), (s * .70, -1.44, .78)], .02, 6)
        # Seats: a frame with a cushion and a back.
        soft = lambda c, w, d, h, lean=0: b.grid("canvas_olive", [[V(c) + turn(lean, "X") @ V((math.copysign(abs(math.cos(t)) ** .35, math.cos(t)) * w / 2 * k, y * d, math.copysign(abs(math.sin(t)) ** .5, math.sin(t)) * h / 2 * k)) for t in [math.tau * i / 16 for i in range(17)]] for y, k in ((-.5, .05), (-.49, .80), (-.42, 1), (.42, 1), (.49, .80), (.5, .05))], closed=True, flip=True)
        soft((s * .29, -.18, .60), .46, .46, .15)
        soft((s * .29, .10, .85), .46, .13, .48, -10)
        if s > 0:
            soft((0, .52, .60), 1.08, .42, .15)
            soft((0, .75, .85), 1.08, .13, .48, -8)
        b.tube("iron", [(s * .60, -.70, 1.02), (s * .56, -.60, 1.46)], .022, 8)
        b.tube("iron", [(s * .28, -.725, 1.06), (s * .16, -.67, 1.28)], .007, 4, False)
    for z in (0, 1):
        b.tube("iron", [(-.60 + .04 * z, -.70 + .10 * z, 1.03 + .43 * z), (.60 - .04 * z, -.70 + .10 * z, 1.03 + .43 * z)], .022, 8)
    b.tube("iron", [(0, -.70, 1.03), (0, -.60, 1.46)], .014, 6)
    flat(b, "dark_glass", [(-.58, -.70, 1.04), (.58, -.70, 1.04), (.55, -.60, 1.45), (-.55, -.60, 1.45)], True)
    b.box("black", (0, -.62, .93), (1.16, .10, .16))
    for x in (-.40, -.25, .15):
        b.tube("cream", [(x, -.565, .94), (x, -.560, .94)], .04, 12)
    ring = [(-.29 + .19 * math.cos(t), -.42 + .10 * math.sin(t), .98 + .16 * math.sin(t)) for t in [math.tau * k / 18 for k in range(19)]]
    b.tube("black", ring, .016, 6, False)
    b.tube("iron", [(-.29, -.42, .98), (-.29, -.62, .72)], .016, 6)
    for x in (-.17, .17):
        b.tube("iron", [(-.29 + x, -.42, .98), (-.29, -.44, .97)], .009, 5)
    b.tube("iron", [(.06, -.30, .40), (.05, -.34, .78)], .012, 6)
    b.tube("black", [(.05, -.34, .76), (.05, -.34, .80), (.05, -.34, .82)], [.022, .026, .01], 8)
    # The hood, folded over its hoops behind the seats.
    for i, r in enumerate((.085, .10, .075)):
        b.tube("canvas_olive", [(-.64, .86 + i * .11, 1.08 + r * .2), (-.60, .87 + i * .11, 1.13 + r * .3), (-.2, .89 + i * .11, 1.15 + r * .3), (.25, .88 + i * .11, 1.14 + r * .3), (.60, .87 + i * .11, 1.13 + r * .3), (.64, .86 + i * .11, 1.08 + r * .2)], [r * .5, r, r * .92, r, r * .95, r * .5], 9)
    for x in (-.35, .35):
        b.tube("rope", [(x, .77, 1.14), (x, .90, 1.27), (x, 1.10, 1.25), (x, 1.18, 1.10)], .012, 5, False)
    # Spare wheel on the sloping nose.
    lean = turn(73, "X")
    c, up = V((0, -1.30, .915)), lean @ V((0, 1, 0))
    b.tube("rubber", [c + up * k for k in (.0, .02, .06, .12, .16, .175)], [.20, .27, .315, .315, .27, .20], 22, False)
    b.tube(p, [c + up * k for k in (.160, .165, .15, .10, .11, .16, .165)], [.205, .20, .185, .165, .08, .07, .0001], 18, False)
    b.box("iron", (0, -1.80, .50), (1.34, .06, .10))
    for s in (-1, 1):
        b.box("iron", (s * .42, -1.76, .50), (.06, .12, .08))
        b.tube("iron", [(s * .52, 1.72, .50), (s * .52, 1.80, .50)], .03, 8)
    b.box("iron", (0, 1.81, .50), (1.24, .05, .09))
    b.box("chalk", (0, -1.835, .50), (.36, .01, .09))
    b.tube("iron", [(.45, 1.55, .42), (.45, 1.86, .38)], .03, 8)
    b.box("wood", (.0, 1.40, 1.00), (.90, .035, .035), turn(4), grain=0)        # a spade on the engine cover
    b.box("iron", (-.52, 1.36, .995), (.22, .17, .02), turn(4))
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


def plate(b, material, points, thick):
    """Armour: a flat sheet with a thickness, so its edges catch the light."""
    points = [V(q) for q in points]
    n = (points[1] - points[0]).cross(points[-1] - points[0]).normalized() * thick / 2
    solid(b, material, [q - n for q in points], [q + n for q in points], bottom=True)


def flak():
    """A light anti-aircraft gun on a cross-shaped mount."""
    b = Prop(55)
    b.round = 1.4
    p = "paint_olive"
    for a in (45, 135):
        b.box(p, (0, 0, .12), (2.0, .17, .11), turn(a))
        for s in (-1, 1):
            c = turn(a) @ V((s * .95, 0, 0))
            b.tube("iron", [c + Z * .30, c + Z * .06], .025, 8)                       # levelling jacks
            b.tube("iron", [c + Z * .03, c + Z * .06], [.13, .06], 12)
            b.tube("iron", [c + Z * .30 + turn(a) @ V((0, -.09, 0)), c + Z * .30 + turn(a) @ V((0, .09, 0))], .012, 6)
    b.tube(p, [(0, 0, .10), (0, 0, .16), (0, 0, .20), (0, 0, .36), (0, 0, .40)], [.46, .46, .40, .36, .33], 24)
    b.tube("iron", [(0, 0, .40), (0, 0, .46), (0, 0, .47), (0, 0, .54)], [.30, .30, .25, .25], 20)
    for i in range(12):
        t = math.tau * i / 12
        b.tube("iron", [(math.cos(t) * .42, math.sin(t) * .42, .15), (math.cos(t) * .42, math.sin(t) * .42, .185)], .018, 6)
    for s in (-1, 1):
        solid(b, p, [(s * .20 + x, y, .50) for x, y in ((-.03, -.25), (.03, -.25), (.03, .35), (-.03, .35))], [(s * .20 + x, y, 1.22) for x, y in ((-.03, -.12), (.03, -.12), (.03, .12), (-.03, .12))])
        b.tube(p, [(s * .15, 0, 1.10), (s * .27, 0, 1.10), (s * .29, 0, 1.10)], [.11, .11, .06], 14)
        # Shield, folded back at its edge.
        plate(b, p, [(s * .13, -.42, .62), (s * .62, -.36, .62), (s * .62, -.32, 1.40), (s * .13, -.38, 1.55)], .032)
        plate(b, p, [(s * .62, -.36, .62), (s * .92, -.12, .68), (s * .92, -.08, 1.24), (s * .62, -.32, 1.40)], .032)
        for z in (.75, 1.05, 1.32):
            b.tube("iron", [(s * .56, -.36, z), (s * .56, -.385, z)], .016, 6)
            b.tube("iron", [(s * .19, -.41, z), (s * .19, -.435, z)], .016, 6)
        b.tube("iron", [(s * .24, -.05, .80), (s * .60, -.32, .90)], .018, 6)
        ring = [(s * .46, .05 + .15 * math.cos(t), .95 + .15 * math.sin(t)) for t in [math.tau * k / 18 for k in range(19)]]
        b.tube("iron", ring, .014, 6, False)
        for t in (0, 60, 120):
            m = turn(t, "X")
            b.tube("iron", [V((s * .46, .05, .95)) + m @ V((0, -.15, 0)), V((s * .46, .05, .95)) + m @ V((0, .15, 0))], .009, 5, False)
        b.tube("iron", [(s * .24, .05, .95), (s * .47, .05, .95)], .022, 8)
        b.tube("wood", [(s * .46, .20, .95), (s * .56, .20, .95)], .022, 8)
    lean = turn(24, "X")
    at = lambda y, z=0.0: V((0, 0, 1.10)) + lean.inverted() @ V((0, y, z))
    b.box("iron", at(.28), (.17, 1.05, .20), lean.inverted())
    b.box("iron", at(.28, -.14), (.11, 1.2, .08), lean.inverted())
    b.tube("iron", [at(-.2), at(-.45), at(-.46), at(-1.1), at(-1.75)], [.062, .062, .045, .040, .032], 12)
    for i in range(5):
        b.tube("iron", [at(-.24 - i * .045), at(-.262 - i * .045)], .074, 12)
    b.tube("iron", [at(-1.70), at(-1.72), at(-1.90), at(-1.94)], [.034, .056, .066, .050], 12)
    b.box("iron", at(.05, .22), (.10, .24, .30), lean.inverted())                      # magazine
    b.box("brass", at(.05, .375), (.07, .20, .02), lean.inverted())
    b.box("iron", (.12, .10, 1.42), (.05, .22, .07), lean.inverted())                  # sight
    sight = [V((.12, -.14, 1.50)) + V((.09 * math.cos(t), 0, .09 * math.sin(t))) for t in [math.tau * k / 14 for k in range(15)]]
    b.tube("iron", sight, .006, 5, False)
    b.tube("iron", [(.12, .02, 1.44), (.12, -.14, 1.41)], .008, 5)
    b.tube("canvas_olive", [(0, .72, .56), (0, .72, .60), (0, .72, .64)], [.18, .20, .16], 14)   # seat
    b.tube("iron", [(0, .30, .44), (0, .72, .56)], .035, 8)
    b.box("canvas_light", (0, .94, .82), (.36, .05, .34), turn(-12, "X"))
    b.tube("iron", [(0, .72, .56), (0, .93, .62), (0, .98, .82)], .018, 6)
    for x in (.75, .95):
        b.box("metal_green", (x, .85, .13), (.16, .42, .25), turn(12))
        b.tube("iron", [V((x, .85, .255)) + turn(12) @ V((0, y, z)) for y, z in ((-.08, 0), (-.05, .04), (.05, .04), (.08, 0))], .009, 5, False)
    return b


def coastal_gun():
    """A big gun with an armoured shield, on a round concrete base."""
    b = Prop(56)
    b.round = 1.8
    p = "paint_grey"
    b.tube("concrete", [(0, 0, 0), (0, 0, .17), (0, 0, .22)], [1.75, 1.75, 1.69], 32)
    b.tube("iron", [(0, 0, .22), (0, 0, .30), (0, 0, .32)], [1.18, 1.18, 1.14], 32)
    for i in range(20):
        t = math.tau * i / 20
        b.tube("iron", [(math.cos(t) * 1.08, math.sin(t) * 1.08, .32), (math.cos(t) * 1.08, math.sin(t) * 1.08, .37)], .035, 6)
    b.tube(p, [(0, 0, .32), (0, 0, .42), (0, 0, .46), (0, 0, .62), (0, 0, .95), (0, 0, 1.05)], [.92, .92, .78, .64, .54, .60], 24)
    for s in (-1, 1):
        solid(b, p, [(s * .48 - .07, -.5, 1.0), (s * .48 + .07, -.5, 1.0), (s * .48 + .07, .6, 1.0), (s * .48 - .07, .6, 1.0)],
              [(s * .48 - .07, -.28, 1.85), (s * .48 + .07, -.28, 1.85), (s * .48 + .07, .28, 1.85), (s * .48 - .07, .28, 1.85)])
        b.tube("iron", [(s * .54, 0, 1.62), (s * .60, 0, 1.62), (s * .62, 0, 1.62)], [.16, .16, .10], 16)
    # Shield: a sloping front, two cheeks and a roof, of thick plates with rivets along their edges.
    w, f, gap, thick = 1.35, .95, .24, .055
    faces = []
    for s in (-1, 1):
        faces += [[(s * gap, -1.15, .75), (s * f, -1.15, .75), (s * f * .9, -.75, 2.45), (s * gap, -.75, 2.45)],
                  [(s * f, -1.15, .75), (s * w, -.35, .80), (s * w * .92, -.10, 2.40), (s * f * .9, -.75, 2.45)],
                  [(s * w, -.35, .80), (s * w, .85, .85), (s * w * .92, .75, 2.35), (s * w * .92, -.10, 2.40)]]
    faces.append([(-f * .9, -.75, 2.45), (f * .9, -.75, 2.45), (w * .92, -.10, 2.40), (w * .92, .75, 2.35), (-w * .92, .75, 2.35), (-w * .92, -.10, 2.40)])
    middle = V((0, .1, 1.4))
    for q in faces:
        q = [V(v) for v in q]
        c = sum(q, V()) / len(q)
        if (q[1] - q[0]).cross(q[-1] - q[0]).dot(c - middle) < 0:
            q.reverse()
        plate(b, p, q, thick)
        n = (q[1] - q[0]).cross(q[-1] - q[0]).normalized()
        for a, e in zip(q, q[1:] + q[:1]):
            inside = n.cross(e - a).normalized() * .085
            count = max(int((e - a).length / .17), 1)
            for i in range(count):
                o = a.lerp(e, (i + .5) / count) + inside + n * thick / 2
                b.tube(p, [o, o + n * .012, o + n * .018], [.022, .018, .006], 6)
    b.box(p, (0, -.80, 2.33), (.54, .12, .26))
    b.box(p, (0, -1.13, .86), (.54, .12, .24))
    solid(b, p, rect(.62, .54, 2.42, .55, .30, .1), rect(.62, .54, 2.50, .55, .30, .1), rect(.50, .42, 2.54, .55, .30, .08))    # hatch and sight on the roof
    b.box("iron", (.55, .02, 2.51), (.22, .06, .05))
    solid(b, p, rect(.30, .30, 2.40, -.72, -.12), rect(.26, .26, 2.66, -.72, -.12))
    b.box("lens", (-.72, -.26, 2.57), (.17, .02, .09))
    lean = turn(-7, "X")
    at = lambda x, y, z: V((0, 0, 1.62)) + lean @ V((x, y, z))
    tube = lambda m, x, z, line, sides=18: b.tube(m, [at(x, y, z) for y, _ in line], [r for _, r in line], sides)
    tube(p, 0, 0, [(.9, .20), (-.9, .20), (-.92, .23), (-1.05, .23), (-1.07, .20), (-1.6, .16)])          # jacket
    tube(p, 0, 0, [(-1.5, .125), (-2.6, .110), (-2.62, .122), (-2.75, .122), (-2.77, .105), (-4.2, .092), (-4.80, .085)], 16)
    tube("iron", 0, 0, [(-4.78, .086), (-4.80, .112), (-5.00, .112), (-5.03, .095)], 16)
    b.tube("dark", [at(0, -5.03, 0), at(0, -5.035, 0)], .055, 12)
    for z in (.25, -.24):
        tube(p, 0, z, [(.4, .08), (-1.25, .08), (-1.27, .095), (-1.35, .095), (-1.38, .07)], 12)
    b.box("iron", at(0, 1.02, 0), (.42, .36, .42), lean)
    b.box("steel_bare", at(0, 1.22, 0), (.26, .05, .26), lean)
    b.tube("iron", [at(.26, 1.05, .05), at(.26, 1.35, .25), at(.26, 1.40, .27)], [.02, .02, .035], 8)
    for s in (-1, 1):
        c = V((s * .72, .35, 1.25))
        b.tube("iron", [c + V((0, .2 * math.cos(t), .2 * math.sin(t))) for t in [math.tau * k / 18 for k in range(19)]], .018, 6, False)
        for t in (0, 60, 120):
            b.tube("iron", [c + turn(t, "X") @ V((0, -.2, 0)), c + turn(t, "X") @ V((0, .2, 0))], .011, 5, False)
        b.tube("wood", [c + V((0, .2, 0)), c + V((s * .12, .2, 0))], .024, 8)
        b.tube("canvas_olive", [(s * .75, .62, .70), (s * .75, .62, .74), (s * .75, .62, .79)], [.17, .19, .15], 14)
        b.tube("iron", [(s * .55, .3, .5), (s * .75, .62, .70)], .035, 8)
    b.box("iron", (0, .95, .45), (1.7, .55, .03))                                   # platform for the crew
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
    b.joint = 2.0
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
    line = [(-.95, .0001), (-.93, .30), (-.80, .62), (-.55, .88), (-.12, 1), (-.10, 1.05), (.0, 1.05), (.02, 1), (.52, 1), (.54, 1.08), (.66, 1.08), (.68, .98), (.60, .94)]
    b.tube("paint_grey", [c + d * r * y for y, _ in line], [r * k for _, k in line], 20, False)
    b.tube("lamp_glass", [c + d * r * .58, c + d * r * .66, c + d * r * .72], [r * .95, r * .70, r * .02], 20, False)
    side, up = m @ V((1, 0, 0)), d.cross(m @ V((1, 0, 0)))
    for k in (-.5, 0, .5):                 # bars in front of the glass
        long = math.sqrt(1 - k * k) * r
        for a, e in ((side, up), (up, side)):
            b.tube("iron", [c + d * r * .73 + a * r * k - e * long, c + d * r * .73 + a * r * k + e * long], r * .025, 4, False)
    b.tube("paint_grey", [c - d * r * .45 + Z * r * .8, c - d * r * .45 + Z * r * 1.18, c - d * r * .45 + Z * r * 1.20, c - d * r * .45 + Z * r * 1.30], [r * .24, r * .24, r * .34, r * .20], 12)     # chimney
    for s in (-1, 1):                      # the fork it swings in
        x = side * s * (r * 1.12)
        b.box("iron", c + x + V((0, 0, -.12)), (.035, .06, .36), m)
        b.tube("iron", [c + x * .9, c + x * 1.18, c + x * 1.22], [.05, .05, .03], 10)
    b.box("iron", c + V((0, 0, -.30)), (r * 2.4, .07, .035), m)
    b.tube("iron", [c + V((0, 0, -.42)), c + V((0, 0, -.34)), c + V((0, 0, -.33)), c + V((0, 0, -.29))], [.035, .035, .07, .07], 12)


def searchlight():
    """On a stand, 1.5 m high."""
    b = Prop(63)
    searchlight_head(b, V((0, 0, 1.20)), 0, .30)
    b.tube("iron", [(0, 0, .55), (0, 0, .85)], .04, 10)
    for a in range(3):
        t = math.tau * a / 3 + .4
        out = V((math.cos(t), math.sin(t), 0))
        b.tube("iron", [Z * .80, out * .44 + Z * .02], .024, 8)
        b.tube("iron", [out * .25 + Z * .36, Z * .58], .012, 6)
        b.tube("iron", [out * .45, out * .45 + Z * .03], [.07, .05], 10)
    b.tube("rubber", [(.20, .24, 1.05), (.30, .38, .5), (.45, .55, .03), (.75, .62, .02), (.80, .95, .02)], .016, 6)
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
            b.tube("steel_bare", [p, p + Z * .85], .018, 5, False)
        for z in (.42, .84):
            b.tube("steel_bare", [p + Z * z for p in stations], .010, 4, False)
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
        b.tube("canvas_light", [(s * 1.5, y0, z0) for y0, z0 in ((-.6, 2.5), (-.6, 2.0), (.6, 2.0), (.6, 2.5), (-.6, 2.5))], .07, 7, False)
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
    b.round = 1.8
    g = "paint_grey"
    # y, radius, height of the middle; the points in between follow a smooth curve.
    line = [(-12, .12, -.1), (-11.2, .55, -.3), (-9.5, 1.05, -.6), (-7, 1.55, -.9), (-3, 1.95, -1.1), (3, 1.95, -1.1), (7, 1.55, -.9), (10, .9, -.5), (12, .15, -.2)]
    ys = np.concatenate([np.linspace(a[0], c[0], 4)[:-1] for a, c in zip(line, line[1:])] + [[12.0]])
    curve = lambda y, k: float(np.interp(y, [q[0] for q in line], [q[k] for q in line]))
    b.grid(g, [[(math.cos(t) * curve(y, 1) * 1.05, y, curve(y, 2) + math.sin(t) * curve(y, 1)) for t in [math.tau * k / 28 for k in range(29)]] for y in ys], closed=True, flip=True)
    for s in (-1, 1):                       # tanks along the sides
        b.grid(g, [[(s * (curve(y, 1) * .80 + math.cos(t) * .50 * k), y, curve(y, 2) + .55 + math.sin(t) * .62 * k) for t in [math.tau * i / 14 for i in range(15)]] for y, k in ((-6.4, .02), (-6.0, .45), (-5, .8), (-3, 1), (3, 1), (5, .8), (6.0, .45), (6.4, .02))], closed=True, flip=True)
    deck = [(-11.9, .10, .62), (-10, .42, .74), (-6, .72, .92), (0, .85, .98), (6, .72, .92), (10, .40, .72), (11.6, .12, .55)]
    at = lambda y, k: float(np.interp(y, [q[0] for q in deck], [q[k] for q in deck]))
    for p, q in zip(deck, deck[1:]):
        flat(b, "deck", [(-p[1], p[0], p[2]), (p[1], p[0], p[2]), (q[1], q[0], q[2]), (-q[1], q[0], q[2])])
        for s in (-1, 1):
            flat(b, g, [(s * p[1], p[0], p[2]), (s * p[1] * 1.25, p[0], 0), (s * q[1] * 1.25, q[0], 0), (s * q[1], q[0], q[2])][::s], True)
            b.tube(g, [(s * p[1], p[0], p[2]), (s * q[1], q[0], q[2])], .028, 6)
    slope = lambda y: (at(y, 1) * 1.10 + .012, at(y, 2) * .60)
    for s in (-1, 1):                       # rows of holes that let the water out, and rust below them
        for i in range(34):
            y = -10.0 + i * .6
            x, z = slope(y)
            b.box("dark", (s * x, y, z), (.05, .36, .10), turn(-s * 12, "Y"))
        for i in range(22):
            y = -9.4 + i * .9
            x, z = slope(y)
            b.box("dark", (s * (x + .055), y, z - .22), (.05, .18, .07), turn(-s * 12, "Y"))
        flat(b, g, [(s * .5, 9.2, -.35), (s * 1.9, 9.6, -.40), (s * 1.9, 10.3, -.40), (s * .4, 10.5, -.35)], True)      # planes
        flat(b, g, [(s * .4, -10.6, -.30), (s * 1.5, -10.3, -.34), (s * 1.5, -9.8, -.34), (s * .7, -9.6, -.30)], True)
        b.tube("steel_bare", [(s * .30, -10.6, .72), (s * .30, -10.6, .86), (s * .30, -10.35, .86), (s * .30, -10.35, .74)], .03, 6)
        for y in (-8.4, 5.4, 8.6):
            b.tube("iron", [(s * at(y, 1) * .75, y, at(y, 2)), (s * at(y, 1) * .75, y, at(y, 2) + .16), (s * at(y, 1) * .75, y, at(y, 2) + .18)], [.05, .05, .08], 10)
    for y in (-7.4, -4.9 + 7.2, 6.6):       # hatches
        z = at(y, 2)
        b.tube(g, [(0, y, z), (0, y, z + .10), (0, y, z + .12), (0, y, z + .16)], [.36, .36, .33, .20], 18)
        b.tube("iron", [(0, y - .16, z + .17), (0, y + .16, z + .17)], .018, 6)
    # Tower, with a rail around it to throw the spray aside and a platform behind.
    oval = lambda a, c, z, y=0.0: [(math.cos(t) * a * (1 if math.sin(t) > -.2 else .85), y + math.sin(t) * c, z) for t in [math.tau * k / 24 for k in range(24)]]
    solid(b, g, oval(.92, 1.8, .9), oval(.84, 1.66, 1.1), oval(.80, 1.6, 1.85), oval(.95, 1.75, 1.95), oval(.95, 1.75, 2.02), oval(.82, 1.62, 2.12), oval(.95, 1.75, 2.95), oval(1.0, 1.80, 3.0), top=False)
    solid(b, g, oval(1.0, 1.80, 3.0)[::-1], oval(.92, 1.70, 3.0)[::-1], oval(.90, 1.66, 2.25)[::-1], top=False)
    flat(b, "deck", oval(.9, 1.7, 2.25))
    for z in (1.15, 1.40, 1.65, 1.90, 2.4, 2.65, 2.9):      # rungs
        b.tube("steel_bare", [(.80, .75, z), (.93, .78, z), (.93, 1.02, z), (.76, 1.05, z)], .016, 5, False)
    b.tube("iron", [(0, .85, 2.25), (0, .85, 2.38), (0, .85, 2.42)], [.32, .32, .20], 16)
    b.tube(g, [(0, -1.15, 2.25), (0, -1.15, 3.12), (0, -1.15, 3.14), (0, -1.15, 3.22)], [.07, .07, .16, .14], 12)
    for s in (-1, 1):
        b.tube("dark_glass", [(s * .10, -1.10, 3.27), (s * .10, -1.36, 3.27)], .045, 8)
        b.tube("red" if s > 0 else "metal_green", [(s * .96, -.75, 2.55), (s * 1.03, -.75, 2.55)], .07, 8)
    rail = [V(p) for p in ((-.75, 1.5, 0), (-.95, 2.6, 0), (-.6, 3.5, 0), (.6, 3.5, 0), (.95, 2.6, 0), (.75, 1.5, 0))]
    flat(b, g, [p + Z * 2.2 for p in rail], True)
    flat(b, "deck", [p + Z * 2.215 for p in rail])
    for p in rail[1:5]:
        b.tube(g, [p * .9 + Z * 2.2, p * .45 + V((0, .9, 1.0))], .03, 6)
    for z in (2.7, 3.15):
        b.tube("steel_bare", [p + Z * z for p in rail], .022, 6, False)
    for p in rail:
        b.tube("steel_bare", [p + Z * 2.2, p + Z * 3.15], .022, 6, False)
    b.tube(g, [(0, .3, 2.3), (0, .3, 4.0), (0, .3, 4.02), (0, .3, 4.6)], [.13, .13, .09, .09], 12)
    b.tube("steel_bare", [(0, .3, 4.6), (0, .3, 5.3), (0, .1, 5.36)], .045, 8)
    b.tube(g, [(.2, .9, 2.3), (.2, .9, 4.1)], .07, 10)
    b.tube("steel_bare", [(.2, .9, 4.1), (.2, .9, 4.7)], .035, 8)
    b.tube("iron", [(-.32, .55, 2.3), (-.32, .55, 5.6)], [.02, .008], 6)
    boat_gun(b, V((0, 2.7, 2.35)), -1)
    # The gun on the foredeck.
    b.tube(g, [(0, -3.6, .95), (0, -3.6, 1.02), (0, -3.6, 1.05), (0, -3.6, 1.36)], [.52, .52, .34, .22], 18)
    b.box("iron", (0, -3.40, 1.52), (.24, 1.0, .26))
    b.tube("iron", [(0, y, 1.50 - (y + 3.6) * .10) for y in (-3.6, -4.3, -4.32, -5.9, -5.92, -6.1)], [.10, .10, .07, .05, .065, .065], 12)
    b.tube("iron", [(0, -3.2, 1.70), (0, -4.1, 1.78)], .05, 10)
    for s in (-1, 1):
        b.tube("iron", [(s * .28 + .14 * math.cos(t) * 0, -3.35 + .13 * math.cos(t), 1.45 + .13 * math.sin(t)) for t in [math.tau * k / 14 for k in range(15)]], .013, 5, False)
        b.tube("iron", [(s * .12, -3.35, 1.45), (s * .29, -3.35, 1.45)], .02, 6)
        b.tube("canvas_olive", [(s * .42, -3.05, 1.18), (s * .42, -3.05, 1.24)], [.15, .13], 12)
        b.tube("iron", [(s * .2, -3.4, 1.1), (s * .42, -3.05, 1.18)], .02, 6)
    for y0, z0, y1, z1 in ((-11.8, .8, -1.7, 3.1), (3.5, 3.1, 11.4, .7)):
        b.tube("wire", [(0, y0, z0), (0, (y0 + y1) / 2, (z0 + z1) / 2 - .06), (0, y1, z1)], .014, 4, False)
        for k in (.12, .18, .80):
            c = V((0, y0 + (y1 - y0) * k, z0 + (z1 - z0) * k - .04 * math.sin(math.pi * k)))
            b.tube("cream", [c - V((0, .05, 0)), c, c + V((0, .05, 0))], [.02, .04, .02], 8)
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
    line = [(0, .27), (.035, .27), (.05, .25), (.07, .17), (.14, .135), (.30, .135), (.36, .17), (.40, .235), (.44, .25), (.49, .235), (.53, .17), (.55, .08)]
    b.tube("iron", [(0, 0, z) for z, _ in line], [r for _, r in line], 22)
    for i in range(6):
        t = math.tau * i / 6
        b.tube("iron", [(math.cos(t) * .22, math.sin(t) * .22, .03), (math.cos(t) * .22, math.sin(t) * .22, .07)], .022, 6)
    return b


def rope_coil():
    b = Prop(82)
    points, r = [], b.rng
    for i in range(20 * 9 + 1):
        t, layer = math.tau * i / 20, i / 20
        out = .47 - .055 * (layer % 3) if int(layer / 3) % 2 == 0 else .36 + .055 * (layer % 3)
        points.append((math.cos(t) * (out + r.uniform(-.008, .008)), math.sin(t) * (out + r.uniform(-.008, .008)), .03 + int(layer / 3) * .055 + r.uniform(-.004, .004)))
    points += [(.52, .10, .09), (.62, -.08, .03), (.80, -.28, .03), (1.02, -.30, .03), (1.17, -.14, .03), (1.12, .06, .03), (.98, .16, .03)]
    b.tube("rope", points, .030, 6)
    return b


def drum(b, c, material, lying=None):
    c = V(c)
    line = [(.014, .262), (.012, .272), (0, .278), (0, .294), (.02, .296), (.03, .284), (.275, .284), (.288, .303), (.302, .303), (.315, .284), (.565, .284), (.578, .303), (.592, .303), (.605, .284), (.85, .284), (.86, .296), (.88, .294), (.88, .278), (.868, .272), (.866, .262)]
    axis = V((0, 0, 1)) if lying is None else turn(lying) @ V((1, 0, 0))
    side = axis.orthogonal().normalized()
    b.tube(material, [c + axis * v for v, _ in line], [k for _, k in line], 22)
    for s, k in ((1, .030), (-1, .018)):
        o = c + side * s * .19 + axis * .866
        b.tube("iron", [o, o + axis * .016, o + axis * .02], [k * 1.3, k * 1.3, k * .8], 8)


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
    r = b.rng
    w, d, h = 2.44, 1.52, 1.42
    around, phase = 56, [r.uniform(0, 6) for _ in range(6)]
    def corner(t, k):          # the outline of a box with round corners, k times its size
        x, y = math.cos(t), math.sin(t)
        x, y = [math.copysign(abs(v) ** .30, v) for v in (x, y)]
        return x * w / 2 * k, y * d / 2 * k
    def bump(x, y):            # crates of different heights below
        step = lambda v: 1 / (1 + math.exp(-v * 14))
        return -.20 * step(x - .45) - .07 * step(-y - .15) * step(-x + .1) + .015 * math.sin(x * 5 + phase[0]) * math.sin(y * 6 + phase[1])
    rows = []
    for k in (.02, .25, .50, .72, .88, .96):
        row = []
        for i in range(around + 1):
            t = math.tau * i / around
            x, y = corner(t, k)
            row.append((x, y, h + bump(x, y) - (.035 if k > .9 else 0) - .02 * k * k))
        rows.append(row)
    for down in (.06, .22, .42, .64, .84, 1.0):
        row = []
        for i in range(around + 1):
            t = math.tau * i / around
            x, y = corner(t, 1)
            top = h + bump(x, y) - .05
            fold = down * (.045 * math.sin(t * 9 + phase[2]) + .030 * math.sin(t * 17 + phase[3]))    # it hangs in folds
            flare = 1 + .035 * down + fold / 1.2
            hem = .05 + .05 * math.sin(t * 5 + phase[4]) + .02 * math.sin(t * 13)
            row.append((x * flare, y * flare, top + (hem - top) * down))
        rows.append(row)
    b.grid("canvas_olive", rows, closed=True, flip=True)
    edge = rows[-1]
    b.grid("canvas_olive", [edge, [(x * .97, y * .97, z + .12) for x, y, z in edge]], closed=True, flip=True)       # the inside of the hem
    crate(b, (1.1, 1.25, .5), (-.45, 0, 0), 2)
    for y in (-.42, .42):
        over = [(-w / 2 - .10, y, .03), (-w / 2 - .06, y, h * .55), (-w / 2 - .015, y, h * .93), (-w * .44, y, h + .015)]
        over += [(x, y, h + bump(x, y) + .012) for x in (-.7, -.2, .2, .4, .5, .62, .9)]
        over += [(w * .465, y, h - .20), (w / 2 + .02, y, h * .78), (w / 2 + .06, y, h * .45), (w / 2 + .10, y, .03)]
        b.tube("rope", over, .018, 6)
    b.tube("rope", [(-.15, -d / 2 - .09, .03), (-.15, -d / 2 - .015, h * .93), (-.15, -d * .4, h - .04), (-.15, 0, h + .02), (-.15, d * .4, h + .01), (-.15, d / 2 + .015, h * .95), (-.15, d / 2 + .09, .03)], .018, 6)
    return b


def ammo_crates():
    """Flat green boxes with rope handles."""
    b = Prop(87)
    for x, y, z, a in ((-.55, -.25, 0, 2), (.50, -.22, 0, -3), (-.52, .36, 0, -1), (.52, .38, 0, 3), (-.35, .05, .34, 6), (.62, .10, .34, -4), (.05, .08, .68, 11)):
        m = turn(a)
        c = V((x, y, z))
        k = b.rng.uniform(.82, 1.12)
        b.tint = (k, k * b.rng.uniform(.97, 1.03), k)
        b.box("metal_green", c + Z * .155, (.95, .50, .27), m, .003)
        b.box("metal_green", c + Z * .315, (.98, .53, .05), m)
        for s in (-1, 1):
            b.box("metal_green", c + m @ V((s * .32, 0, .165)), (.07, .535, .335), m)          # battens around it
            for e in (-1, 1):
                b.box("metal_green", c + m @ V((s * .485, e * .19, .15)), (.035, .06, .26), m)
            b.tube("rope", [c + m @ V((s * .48, -.12, .22)), c + m @ V((s * .53, -.08, .17)), c + m @ V((s * .545, 0, .15)), c + m @ V((s * .53, .08, .17)), c + m @ V((s * .48, .12, .22))], .015, 6, False)
            b.box("iron", c + m @ V((s * .14, -.262, .27)), (.05, .022, .10), m)                # latches
            b.box("iron", c + m @ V((s * .14, .262, .29)), (.08, .022, .05), m)
    b.tint = (1.0, 1.0, 1.0)
    return b


def lamp_post():
    """A street lamp with its bulb at 4 m."""
    b = Prop(88)
    solid(b, "concrete", rect(.38, .38, 0), rect(.30, .30, .22))
    line = [(.2, .13), (.26, .13), (.28, .105), (.75, .085), (.78, .10), (.84, .10), (.87, .065), (2.4, .055), (2.42, .068), (2.48, .068), (2.5, .052), (4.15, .042), (4.17, .06), (4.24, .06), (4.30, .02)]
    b.tube("iron", [(0, 0, z) for z, _ in line], [r for _, r in line], 14)
    b.box("iron", (0, -.10, .55), (.10, .03, .22))
    b.tube("iron", [(0, 0, 4.05), (0, -.10, 4.32), (0, -.28, 4.47), (0, -.50, 4.52), (0, -.62, 4.50)], .026, 10)
    b.tube("iron", [(0, -.02, 3.80), (0, -.22, 4.05), (0, -.36, 4.46)], .013, 6)
    shade = ((4.52, .045), (4.46, .05), (4.44, .09), (4.36, .20), (4.27, .275), (4.25, .285))
    rows = [[(math.cos(t) * r, -.62 + math.sin(t) * r, z) for t in [math.tau * k / 22 for k in range(23)]] for z, r in shade[::-1]]
    b.grid("iron", rows, closed=True)
    b.grid("cream", [[(x * .99, -.62 + (y + .62) * .99, z - .006) for x, y, z in row] for row in rows], closed=True, flip=True)
    b.tube("lamp_glass", [(0, -.62, 4.19), (0, -.62, 4.22), (0, -.62, 4.28), (0, -.62, 4.38)], [.02, .055, .065, .03], 12)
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
        b.box("steel_bare", (s * .62, .10, 1.2), (.10, .12, 2.4))
        b.box("steel_bare", (s * .62, .0, .05), (.16, .9, .10))
    b.box("steel_bare", (0, .10, 2.42), (1.50, .16, .16))
    for s in (-1, 1):
        for i in range(12):
            b.box("iron", (s * .30, .10, 1.05 + i * .11), (.022 if i % 2 else .05, .05 if i % 2 else .022, .09))
    b.box("steel_bare", (0, -.02, .86), (1.0, .55, .06))
    for i in range(4):
        x = -.33 + i * .22
        b.tube("brass", [(x, .20, .98), (x, -.15, .98)], .062, 10)
        b.tube("paint_grey", [(x, -.15, .98), (x, -.30, .98), (x, -.40, .98), (x, -.46, .98)], [.058, .056, .036, .004], 10)
    b.box("metal_green", (.0, .30, .36), (.75, .36, .62))
    b.tube("iron", [(.38, .30, .40), (.52, .30, .40)], [.18, .18], 14)
    b.box("black", (-.16, .10, .42), (.26, .03, .30))
    b.tube("cream", [(-.16, .085, .47), (-.16, .075, .47)], .05, 12)
    return b


def crate(b, size, at=(0, 0, 0), angle=0.0):
    import build
    return build.crate(b, size, at, angle)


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
         "tarp_stack": tarp_stack, "ammo_crates": ammo_crates, "lamp_post": lamp_post, "gangplank": gangplank, "rangefinder": rangefinder, "hoist": hoist}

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
         "ammo_crates": [(2.1, 1.2, .8, 0, 0, 0, 0)], "lamp_post": [(.4, .4, 4, 0, 0, 0, 0)]}
