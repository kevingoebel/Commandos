"""A barn of upright planks on a foot of stones, with a hayloft and a roof of old boards. It fits
the openings of levels/buildings/barn_02.tscn."""
from parts import *

FACE, INSIDE = -.10, .15
RIDGE, FOOT, EDGE, EAVE = 2.75, .05, 4.34, 3.42
SLOPE = (RIDGE - FOOT) / 3.0


def barn_wall(seed, length, openings=(), corner=True):
    b = Prop(seed)
    middle, thick = (FACE + INSIDE) / 2, INSIDE - FACE
    shell = Prop(seed)
    wall(shell, "planks_wall", length, 3.0, thick, openings)
    for points, uvs, normals in zip([[shell.verts[i] for i in f] for f in shell.faces], shell.uvs, shell.normals):
        b.poly([p + V((0, middle, 0)) for p in points], "planks_wall", uvs, normals)
    half = length / 2
    planks(b, "planks_old", -half, half, .42, 3.0, FACE, openings)
    foot = Prop(seed + 1)
    wall(foot, "stone", length + (.12 if corner else 0), .46, thick + .16, [o for o in openings if o[2] < .4])
    for points, uvs, normals in zip([[foot.verts[i] for i in f] for f in foot.faces], foot.uvs, foot.normals):
        b.poly([p + V((0, middle - .08, 0)) for p in points], "stone", uvs, normals)
    if corner:
        for s in (-1, 1):
            beam(b, "wood_dark", (s * (half - .06), FACE + .02, .4), (s * (half - .06), FACE + .02, 3.0), .22, .20)
    beam(b, "wood_dark", (-half, FACE - .05, 2.92), (half, FACE - .05, 2.92), .10, .16)
    for x0, x1, z0, z1 in openings:
        for x in (x0 - .07, x1 + .07):
            beam(b, "wood_dark", (x, FACE - .04, max(z0, .0) - (.06 if z0 > .4 else 0)), (x, FACE - .04, z1 + .02), .12, .15)
        beam(b, "wood_dark", (x0 - .22, FACE - .05, z1 + .09), (x1 + .22, FACE - .05, z1 + .09), .14, .17)
        if z0 > .4:
            beam(b, "wood_dark", (x0 - .16, FACE - .06, z0 - .06), (x1 + .16, FACE - .06, z0 - .06), .16, .10)
    return b


def ground():
    return [("WallSouth", barn_wall(21, 8.02), (0, -2.85, 0), 0),
            ("WallNorth", barn_wall(22, 8.02, [(1.4, 2.6, 1.0, 2.0)]), (0, 2.85, 0), 180),
            ("WallEast", barn_wall(23, 5.4, corner=False), (3.85, 0, 0), 90),
            ("WallWest", barn_wall(24, 5.4, [(-.65, .65, 0, 2.2)], False), (-3.85, 0, 0), -90)]


height = lambda y: RIDGE - abs(y) * SLOPE


def gable(b, front):
    """The triangle above an end wall. front: with the door of the hayloft."""
    top = lambda x: height(x) - .06
    door = [(-.62, .62, .32, 1.72)] if front else []
    # shortcut: planks end at the slope of the roof at their edges, good up to planks of 30 cm.
    planks(b, "planks_old", -2.95, 0, -.06, top, -3.95, door)
    planks(b, "planks_old", 0, 2.95, -.06, top, -3.95, door)
    for s in (-1, 1):
        flat(b, "planks_wall", [(0, -3.94, -.05), (s * 3.0, -3.94, -.05), (0, -3.94, RIDGE - .06)][::s])
        flat(b, "planks_wall", [(0, -3.80, -.05), (s * 3.0, -3.80, -.05), (0, -3.80, RIDGE - .06)][::-s])
    if not front:
        return
    b.box("dark", (0, -3.96, 1.02), (1.24, .02, 1.4))
    for s in (-1, 1):
        beam(b, "wood_dark", (s * .69, -4.0, .25), (s * .69, -4.0, 1.8), .12, .14)
    beam(b, "wood_dark", (-.85, -4.0, 1.80), (.85, -4.0, 1.80), .14, .16)
    beam(b, "wood_dark", (-.85, -4.02, .24), (.85, -4.02, .24), .20, .12)
    # One leaf closed, one open.
    planks(b, "planks_grey", -.60, 0, .32, 1.70, -3.99, low=.8, bright=1.1)
    beam(b, "wood_dark", (-.56, -4.05, .55), (-.04, -4.05, 1.45), .03, .10)
    leaf = Prop(41)
    planks(leaf, "planks_grey", 0, .60, .32, 1.70, 0, low=.8, bright=1.1)
    m = turn(62)
    for points, name, uvs, normals, colours in zip([[leaf.verts[i] for i in f] for f in leaf.faces], [leaf.names[k] for k in leaf.mats], leaf.uvs, leaf.normals, leaf.colours):
        points = [m @ V((-p.x, p.y, p.z)) + V((.66, -4.02, 0)) for p in points]
        points = [V((.66 + (.66 - p.x) * 1, p.y, p.z)) for p in points]
        b.poly(points, name, uvs, None, False, colours)
        b.poly(points[::-1], name, uvs[::-1], None, False, colours[::-1])
    # The beam with a pulley.
    beam(b, "wood_dark", (0, -3.6, 2.22), (0, -4.75, 2.22), .13, .15)
    b.tube("iron", [(-.05, -4.62, 2.02), (.05, -4.62, 2.02)], .11, 12)
    b.tube("rope", [(0, -4.73, 2.02), (0, -4.73, .9), (.02, -4.72, .5)], .014, 5)


def roof():
    b = Prop(31)
    r = b.rng
    for part, angle in ((gable, 0),):
        for front, way in ((True, -90), (False, 90)):
            g = Prop(32 + front)
            gable(g, front)
            m = turn(way)
            for points, name, uvs, normals, colours in zip([[g.verts[i] for i in f] for f in g.faces], [g.names[k] for k in g.mats], g.uvs, g.normals, g.colours):
                b.poly([m @ p for p in points], name, uvs, [m @ V(n) for n in normals], name in ("iron", "rope"), colours)
    long = math.hypot(EAVE, EAVE * SLOPE)
    for s in (-1, 1):
        up = V((0, -s * EAVE, EAVE * SLOPE)).normalized()
        out = V((0, s * SLOPE, 1)).normalized()
        foot = V((0, s * EAVE, height(EAVE)))
        q = [foot + V((-EDGE, 0, 0)), foot + V((EDGE, 0, 0)), V((EDGE, 0, RIDGE)), V((-EDGE, 0, RIDGE))]
        flat(b, "dark", q if s < 0 else q[::-1])
        flat(b, "wood_dark", [p - out * .04 for p in (q[::-1] if s < 0 else q)])
        for course, (a, c) in enumerate(((0, 1.62), (1.48, 3.10), (2.96, long + .02))):
            x = -EDGE
            while x < EDGE - .02:
                w = min(r.uniform(.17, .30), EDGE - x)
                if r.random() < .985:
                    fresh = r.random() < .07
                    v = r.uniform(1.25, 1.5) if fresh else r.uniform(.60, 1.12)
                    b.tint = (v * 1.05, v * .97, v * .84) if fresh else (v, v * .97, v * .92)
                    low, high = a + r.uniform(-.09, .06), min(c + .03, long)
                    lift = .035 + r.uniform(0, .022)
                    middle = foot + V((x + w / 2, 0, 0)) + up * (low + high) / 2 + out * (lift - .010 + .0)
                    tilt = Matrix((V((1, 0, 0)), up, V((1, 0, 0)).cross(up))).transposed()
                    lean = Matrix.Rotation(-.018 if s < 0 else .018, 3, "X") @ Matrix.Rotation(r.gauss(0, .007), 3, "Z")
                    b.box("planks_old", middle, (w - .010, high - low, .028), tilt @ lean, .004, grain=1)
                x += w
        b.tint = GREY(1.0)
        # Laths hold the boards down.
        for d in (.30, 1.75, 3.2):
            p = foot + up * d + out * .085
            beam(b, "wood_dark", p + V((-EDGE, 0, 0)), p + V((EDGE, 0, 0)), .06, .035)
        for x in (-EDGE + .03, EDGE - .03):
            beam(b, "wood_dark", foot + V((x, 0, -.09)), V((x, 0, RIDGE - .09)), .05, .20)
        for i in range(12):
            x = -4.0 + i * 8 / 11
            beam(b, "wood_dark", (x, s * 2.7, height(2.7) - .10), (x, s * (EAVE - .05), height(EAVE - .05) - .10), .09, .12)
    # A patch of sheet iron on the front, where the boards gave way.
    up, out, foot = V((0, EAVE, EAVE * SLOPE)).normalized(), V((0, -SLOPE, 1)).normalized(), V((0, -EAVE, height(EAVE)))
    for x, d, w, h in ((1.45, 1.1, 1.35, 1.7), (2.35, .75, .95, 1.55)):
        rows = []
        for e in (0, 1):
            rows.append([foot + V((x + w * k / 24, 0, 0)) + up * (d + h * e) + out * (.115 + .016 * math.sin(k * math.pi / 2) + (.02 if e == 0 else 0)) for k in range(25)])
        b.grid("corrugated", rows)
    for s in (-1, 1):
        beam(b, "planks_old", (-EDGE, s * .11, RIDGE + .015), (EDGE, s * .11, RIDGE + .015), .24, .035)
    return [("Roof", b, (0, 0, 0), 0)]


BARNS = {"barn_02_ground": (ground, {}), "barn_02_roof": (roof, {})}
