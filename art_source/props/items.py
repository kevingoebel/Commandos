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


PROPS = {"cigarettes": cigarettes, "wine_bottle": wine_bottle, "first_aid": first_aid, "food_tin": food_tin}
