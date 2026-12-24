"""A French farmhouse of two storeys: flaking plaster, stone corners, a roof of clay tiles with a
terrace cut into its back. It fits the openings of levels/buildings/farmhouse_02.tscn."""
from parts import *

FACE, INSIDE = -.16, .15
DOOR, WINDOW = (-.65, .65, 0.0, 2.2), (-.6, .6, 1.0, 2.0)
at = lambda x, o: (x + o[0], x + o[1], o[2], o[3])


def house_wall(seed, length, doors=(), windows=(), ground=True, pipe=None):
    b = Prop(seed)
    r = b.rng
    openings = [at(x, DOOR) for x in doors] + [at(x, WINDOW) for x in windows]
    middle, thick = (FACE + INSIDE) / 2, INSIDE - FACE
    shell = Prop(seed)
    wall(shell, "plaster_old", length, 3.0, thick, openings, inside="plaster_wall")
    shift = V((r.uniform(0, 5), 0))
    for points, name, uvs, normals in zip([[shell.verts[i] for i in f] for f in shell.faces], [shell.names[m] for m in shell.mats], shell.uvs, shell.normals):
        b.poly([p + V((0, middle, 0)) for p in points], name, [(u + shift.x, v + (0 if ground else 3)) for u, v in uvs], normals)
    corner = length > 8
    for s in (-1, 1):
        if corner:
            corner_stones(b, s * length / 2, FACE, 3.0, .5 if ground else 0.0)
        else:
            # The long stones of the corners reach round to this side.
            corner_stones(b, s * (length / 2 + .02), FACE, 3.0, .5 if ground else 0.0, (.02, .20), .12)
    if ground:
        foot = Prop(seed + 1)
        wall(foot, "stone", length + (.10 if corner else 0), .52, thick + .06, openings)
        for points, uvs, normals in zip([[foot.verts[i] for i in f] for f in foot.faces], foot.uvs, foot.normals):
            b.poly([p + V((0, middle - .04, 0)) for p in points], "stone", uvs, normals)
    else:
        # A band of stone between the storeys.
        x = -length / 2
        while x < length / 2 - .01:
            w = min(r.uniform(.5, .9), length / 2 - x)
            shaded(b, .8, 1.1)
            b.box("cut_stone", (x + w / 2, FACE - .0, .0), (w - .01, .08, .13), jitter=.004)
            x += w
        b.tint = GREY(1.0)
    for x in windows:
        beam(b, "wood_dark", (x - .95, FACE + .02, 2.13), (x + .95, FACE + .02, 2.13), .12, .20, .8, 1.1, .012)
        shaded(b, .85, 1.1)
        b.box("cut_stone", (x, FACE, .90), (1.5, .20, .10), jitter=.006)
        b.tint = GREY(1.0)
    for x in doors:
        for s in (-1, 1):
            z, i = 0.0, 0
            while z < 2.2:
                h, w = min(r.uniform(.26, .34), 2.2 - z), (.20, .32)[i % 2]
                shaded(b, .78, 1.12)
                b.box("cut_stone", (x + s * (.65 + w / 2), FACE, z + h / 2), (w, .09, h - .012), jitter=.005)
                z, i = z + h, i + 1
        beam(b, "wood_dark", (x - 1.02, FACE + .02, 2.32), (x + 1.02, FACE + .02, 2.32), .14, .22, .8, 1.1, .012)
        shaded(b, .85, 1.05)
        b.box("cut_stone", (x, FACE - .22, .03), (1.75, .62, .09), jitter=.012)
        b.tint = GREY(1.0)
    if pipe is not None:
        b.tube("zinc", [(pipe, FACE - .09, .12 if ground else 0), (pipe, FACE - .09, 3.0 if ground else 2.62)] if ground else
               [(pipe, FACE - .09, 0), (pipe, FACE - .09, 2.35), (pipe, FACE - .44, 2.62)], .045, 8)
        for z in (.7, 2.2):
            b.tube("zinc", [(pipe, FACE - .09, z), (pipe, FACE - .09, z + .05)], .058, 8)
    return b


def ground():
    return [("WallSouth", house_wall(1, 10.02, (-1.5,), (3,), pipe=4.35), (0, -3.85, 0), 0),
            ("WallNorth", house_wall(2, 10.02, (1.5,), (-3,)), (0, 3.85, 0), 180),
            ("WallEast", house_wall(3, 7.4), (4.85, 0, 0), 90),
            ("WallWest", house_wall(4, 7.4), (-4.85, 0, 0), -90)]


def upper():
    return [("WallSouth", house_wall(5, 10.02, (), (-2, 3), False, 4.35), (0, -3.85, 0), 0),
            ("WallNorth", house_wall(6, 10.02, (), (-3,), False), (0, 3.85, 0), 180),
            ("WallEast", house_wall(7, 7.4, (), (0,), False), (4.85, 0, 0), 90),
            ("WallWest", house_wall(8, 7.4, (), (0,), False), (-4.85, 0, 0), -90)]


# The roof, from the top of the walls. The ridge is nearer to the front, so there is room for the terrace.
RIDGE_Y, RIDGE_Z, FOOT = -1.25, 2.12, .05
FRONT, BACK = -4.52, 4.45
EDGE = 5.36
TERRACE_X, TERRACE_Y = 3.2, -1.02
FRONT_SLOPE, BACK_SLOPE = (RIDGE_Z - FOOT) / (RIDGE_Y + 4), (RIDGE_Z - FOOT) / (4 - RIDGE_Y)


def height(y):
    return RIDGE_Z - (RIDGE_Y - y) * FRONT_SLOPE if y < RIDGE_Y else RIDGE_Z - (y - RIDGE_Y) * BACK_SLOPE


def roof():
    b = Prop(9)
    r = b.rng
    # Boards below the tiles, seen in gaps and from below.
    def boards(x0, x1, y0, y1):
        q = [(x0, y0, height(y0)), (x1, y0, height(y0)), (x1, y1, height(y1)), (x0, y1, height(y1))]
        flat(b, "dark", q)
        flat(b, "wood_dark", [(x, y, z - .05) for x, y, z in q][::-1])
    boards(-EDGE, EDGE, FRONT, RIDGE_Y)
    for s in (-1, 1):
        boards(min(s * EDGE, s * TERRACE_X), max(s * EDGE, s * TERRACE_X), RIDGE_Y, BACK)
    boards(-TERRACE_X, TERRACE_X, RIDGE_Y, TERRACE_Y)
    lift = .01
    tiles(b, (-EDGE, FRONT - .05, height(FRONT) + lift), (1, 0, 0), (0, 1, FRONT_SLOPE), EDGE * 2, math.hypot(RIDGE_Y - FRONT, height(RIDGE_Y) - height(FRONT)) + .02)
    long = math.hypot(BACK - RIDGE_Y, height(RIDGE_Y) - height(BACK))
    run = (BACK - RIDGE_Y) / long
    tiles(b, (EDGE, BACK + .05, height(BACK) + lift), (-1, 0, 0), (0, -1, BACK_SLOPE), EDGE * 2, long + .02,
          lambda x, y: abs(EDGE - x) > TERRACE_X + .1 or BACK - y * run < TERRACE_Y)
    ridge(b, (-EDGE - .02, RIDGE_Y, RIDGE_Z + .02), (EDGE + .02, RIDGE_Y, RIDGE_Z + .02))
    # Gables.
    for s in (-1, 1):
        x = s * 5.01
        outline = [(x, -4.01, -.02), (x, 4.01, -.02), (x, 4.01, height(4.0) - .05), (x, RIDGE_Y, RIDGE_Z - .05), (x, -4.01, height(-4.0) - .05)]
        b.poly(outline if s > 0 else outline[::-1], "plaster_old", [(p[1], p[2] + 6) for p in (outline if s > 0 else outline[::-1])])
        # A small window of the attic.
        b.box("dark", (s * 5.0, RIDGE_Y, .95), (.05, .42, .5))
        for y, z, sy, sz in ((-.27, .95, .10, .62), (.27, .95, .10, .62), (0, .64, .66, .09), (0, 1.27, .72, .12)):
            shaded(b, .85, 1.1)
            b.box("cut_stone", (s * 5.01, RIDGE_Y + y, z), (.10, sy, sz), jitter=.004)
        b.tint = GREY(1.0)
        # Boards along the edge of the roof, and the ends of the beams.
        beam(b, "wood_dark", (s * (EDGE - .03), FRONT, height(FRONT) - .08), (s * (EDGE - .03), RIDGE_Y, RIDGE_Z - .08), .04, .17)
        beam(b, "wood_dark", (s * (EDGE - .03), RIDGE_Y, RIDGE_Z - .08), (s * (EDGE - .03), BACK, height(BACK) - .08), .04, .17)
        for y in (-3.6, RIDGE_Y, 1.4, 3.6):
            beam(b, "wood_dark", (s * 4.9, y, height(y) - .17), (s * (EDGE - .04), y, height(y) - .17), .13, .15)
    x = -4.9
    while x < 5:
        beam(b, "wood_dark", (x, -3.7, height(-3.7) - .11), (x, FRONT + .04, height(FRONT + .04) - .11), .08, .12)
        if abs(x) > TERRACE_X + .1:
            beam(b, "wood_dark", (x, 3.7, height(3.7) - .11), (x, BACK - .04, height(BACK - .04) - .11), .08, .12)
        x += .7
    # Gutter at the front.
    g = height(FRONT) - .02
    rows = [[(x, FRONT - .12 + math.cos(t) * .075, g + math.sin(t) * .075) for t in [math.pi * (1 + k / 6) for k in range(7)]] for x in (-EDGE, 0, EDGE)]
    b.grid("zinc", rows)
    b.grid("zinc", rows, flip=True)
    # The terrace: the wall below the ridge, the sides, and a low wall towards the yard.
    t = TERRACE_X
    top = height(TERRACE_Y) - .02
    q = [(t, TERRACE_Y, 0), (-t, TERRACE_Y, 0), (-t, TERRACE_Y, top), (t, TERRACE_Y, top)]
    b.poly(q, "plaster_old", [(p[0], p[2]) for p in q])
    beam(b, "wood_dark", (-t, TERRACE_Y + .05, top - .02), (t, TERRACE_Y + .05, top - .02), .12, .14)
    for s in (-1, 1):
        for x, way in ((s * t, -s), (s * (t + .14), s)):
            q = [(x, TERRACE_Y, 0), (x, 4.0, 0), (x, 4.0, height(4.0) + .22), (x, TERRACE_Y, height(TERRACE_Y) + .16)]
            b.poly(q if way > 0 else q[::-1], "plaster_old", [(p[1], p[2]) for p in (q if way > 0 else q[::-1])])
        x = s * (t + .07)
        y = TERRACE_Y
        while y < 3.95:
            shaded(b, .8, 1.1)
            n = min(y + .5, 4.05)
            b.box("cut_stone", (x, (y + n) / 2, (height(y) + height(n)) / 2 + .20), (.24, math.hypot(n - y, height(n) - height(y)) - .01, .07), turn(-math.degrees(math.atan(BACK_SLOPE)), "X"))
            y = n
    b.tint = GREY(1.0)
    # Open where the ladder arrives.
    for x0, x1 in ((-t - .1, .35), (1.45, t + .1)):
        b.box("plaster_old", ((x0 + x1) / 2, 4.0, .16), (x1 - x0, .20, .40))
        x = x0
        while x < x1 - .02:
            w = min(r.uniform(.4, .6), x1 - x)
            shaded(b, .8, 1.1)
            b.box("cut_stone", (x + w / 2, 4.0, .39), (w - .01, .28, .07), jitter=.004)
            x += w
        b.tint = GREY(1.0)
    # Chimney.
    c = V((3.95, RIDGE_Y + .1, 0))
    b.box("brick", c + V((0, 0, 2.2)), (.92, .62, 1.9))
    for z, grow, h in ((3.1, .10, .08), (3.19, .18, .10)):
        shaded(b, .85, 1.0)
        b.box("cut_stone", c + V((0, 0, z)), (.92 + grow, .62 + grow, h), jitter=.004)
    for x in (-.22, .20):
        b.tint = (.95, .58, .42)
        b.tube("clay", [c + V((x, 0, 3.22)), c + V((x, 0, 3.55)), c + V((x, 0, 3.60))], [.12, .10, .125], 10)
    b.tint = GREY(1.0)
    b.box("zinc", c + V((0, 0, height(c.y - .3) + .05)), (1.06, .80, .10))
    return [("Roof", b, (0, 0, 0), 0)]


HOUSES = {"farmhouse_02_ground": (ground, {}), "farmhouse_02_upper": (upper, {}), "farmhouse_02_roof": (roof, {})}
