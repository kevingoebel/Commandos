"""Things people carry. About twice their real size, or nobody would see them from the camera."""
from kit import *


def cigarettes():
    b = Prop(301)
    m = turn(24)
    b.box("cream", (0, 0, .05), (.26, .36, .10), m)
    b.box("red", (0, 0, .052), (.265, .12, .102), m)
    for i in range(3):
        c = m @ V((-.07 + .07 * i, -.17 - .03 * i, .06))
        b.tube("paper", [c, c + m @ V((0, -.09, .01))], .022, 6)
    return b


def wine_bottle():
    b = Prop(302)
    b.tube("dark_glass", [(0, 0, 0), (0, 0, .34), (0, 0, .42), (0, 0, .58)], [.085, .085, .035, .032], 12)
    b.tube("paper", [(0, 0, .10), (0, 0, .27)], .088, 12, False)
    b.tube("red", [(0, 0, .52), (0, 0, .60)], .037, 10)
    return b


def first_aid():
    """A white cross on green, not the protected red one."""
    b = Prop(303)
    b.box("metal_green", (0, 0, .11), (.42, .30, .22))
    b.box("iron", (0, -.155, .15), (.08, .015, .05))
    for size in ((.20, .06, .006), (.06, .20, .006)):
        b.box("white_paint", (0, 0, .223), size)
    return b


def food_tin():
    b = Prop(304)
    b.tube("steel_bare", [(0, 0, 0), (0, 0, .20)], .11, 14)
    b.tube("paper", [(0, 0, .03), (0, 0, .17)], .113, 14, False)
    b.tube("red", [(0, 0, .08), (0, 0, .12)], .115, 14, False)
    return b


def alarm_clock():
    """Two bells on a round case, with a handle."""
    b = Prop(305)
    b.tube("red", [(0, .06, .20), (0, -.06, .20)], .15, 20)
    b.tube("paper", [(0, -.06, .20), (0, -.066, .20)], .13, 20)
    for tip, thick in (((.0, -.072, .29), .008), ((.06, -.072, .17), .010)):
        b.tube("dark", [(0, -.072, .20), tip], thick, 5)
    for s in (-1, 1):
        b.tube("brass", [(s * .10, 0, .335), (s * .115, 0, .365), (s * .13, 0, .39)], [.075, .06, .02], 12)
        b.tube("iron", [(s * .08, 0, .09), (s * .13, 0, 0)], .014, 6)
    b.tube("iron", [(-.05, 0, .37), (-.03, 0, .46), (.03, 0, .46), (.05, 0, .37)], .011, 6, False)
    return b


def wire_cutters():
    b = Prop(306)
    for s in (-1, 1):
        b.tube("red", [(s * .13, -.34, .03), (s * .10, -.18, .03), (s * .03, .02, .03)], [.026, .026, .020], 8)
        b.tube("steel_bare", [(s * .03, .02, .03), (-s * .045, .10, .03), (-s * .012, .24, .03)], [.026, .034, .010], 7)
    b.tube("iron", [(0, .06, 0), (0, .06, .065)], .030, 10)
    return b


def lock_picks():
    """A roll of cloth with thin tools."""
    b = Prop(307)
    b.box("cream", (0, 0, .012), (.44, .30, .024))
    b.box("rubber", (0, -.05, .030), (.45, .05, .014))
    for i in range(5):
        x = -.16 + .08 * i
        b.tube("steel_bare", [(x, -.12, .034), (x, .12, .034), (x + .025 * (i % 3 - 1), .16, .036)], [.012, .008, .006], 5)
    return b


def sleeping_pills():
    b = Prop(308)
    b.tube("dark_glass", [(0, 0, 0), (0, 0, .20), (0, 0, .23)], [.085, .085, .055], 14)
    b.tube("paper", [(0, 0, .04), (0, 0, .16)], .088, 14, False)
    b.tube("white_paint", [(0, 0, .23), (0, 0, .29)], .065, 14)
    for x, y in ((.16, -.03), (.13, -.13), (.21, -.10)):
        b.tube("white_paint", [(x, y, 0), (x, y, .022)], .028, 10)
    return b


PROPS = {"cigarettes": cigarettes, "wine_bottle": wine_bottle, "first_aid": first_aid, "food_tin": food_tin,
         "alarm_clock": alarm_clock, "wire_cutters": wire_cutters, "lock_picks": lock_picks, "sleeping_pills": sleeping_pills}
