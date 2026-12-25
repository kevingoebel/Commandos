"""Paints the pictures and materials of the people, from the originals."""
import numpy as np
from people import CUFFS, HANDS, LEGS, SHAFTS, SHOES, SIZE, SLEEVES, SOLES, TRUNK, bright, cover, picture, places, repaint, write

WOOD, GARDENER, BUILDER, JACKET, TUNIC = "Professions/Wood_Male_01", "Professions/Gardener_Male_01", "Professions/Construction_Male_02", "Adults/Male_Adult_03", "Adults/Male_Adult_15"
UNIFORMS = "guard_body"
# Where the picture shows a cap.
BERET = [(570, 650, 1024, 1024), (430, 940, 690, 1024)]


def heads():
    """name: (person, picture, colour of the skin compared with the original)"""
    for name, person, number, tint in (("green_beret_head", "Professions/Police_Male_04", "m173", (.93, .90, .88)), ("spy_head", "Professions/Sports_Male_01", "m021", (.95, .93, .92)),
                                       ("informant_head", TUNIC, "m204", (1, 1, 1)), ("guard_head_1", "Adults/Male_Adult_11", "m001", (.93, .90, .88)), ("guard_head_2", "Adults/Male_Adult_16", "m019", (.92, .88, .85)),
                                       ("guard_head_3", "Adults/Male_Adult_13", "m010", (.95, .95, .95)), ("camp_guard_head_1", "Adults/Male_Adult_10", "m024", (.98, .96, .96)), ("camp_guard_head_2", "Professions/Business_Male_02", "m008", (.90, .86, .80))):
        colours = picture(person, number + "_head_color")
        colours *= np.array(tint, np.float32)
        if name == "green_beret_head":
            beret = places(BERET) & (colours[..., 0] > colours[..., 1] * 1.5)
            repaint(colours, beret, (.095, .165, .11))
        write(name, colours, picture(person, number + "_head_normal"), roughness=.75)


def green_beret():
    colours = picture(WOOD, "m110_body_color")
    cloth = colours[..., 2] > colours[..., 0] * .97
    repaint(colours, places(LEGS) & cloth, (.33, .31, .20), .8)
    repaint(colours, places(SLEEVES + TRUNK) & cloth, (.45, .41, .27), 1.2)
    repaint(colours, places(SHOES + SOLES) & ~cloth, (.12, .095, .08))
    write("green_beret_body", colours, picture(WOOD, "m110_body_normal"))


def spy():
    colours = picture(JACKET, "m004_body_color")
    red = colours[..., 0] > colours[..., 1] * 1.9
    repaint(colours, red & places(TRUNK + SLEEVES + [(0, 840, 280, 892), (730, 840, 1024, 892)]), (.74, .71, .64), .7)
    repaint(colours, places(LEGS), (.23, .20, .175), .6)
    write("spy_body", colours, picture(JACKET, "m004_body_normal"))


def informant():
    colours = picture(TUNIC, "m204_body_color")
    repaint(colours, places(LEGS), (.37, .33, .26))
    repaint(colours, places(SLEEVES + TRUNK) & (bright(colours) > .3), (.66, .61, .50))
    write("informant_body", colours, picture(TUNIC, "m204_body_normal"))


def uniform(name, jacket, trousers, collar, boots, shafts=None):
    """The body of every guard: a jacket, and trousers tucked into boots. The hands of the original
    wear gloves, so they are replaced by those of someone with the same jacket."""
    colours, relief = picture(GARDENER, "m106_body_color"), picture(GARDENER, "m106_body_normal")
    hands, hands_relief = picture(BUILDER, "m101_body_color"), picture(BUILDER, "m101_body_normal")
    for pixels in (colours, relief):
        cover(pixels, [(860, 126, 878, 158), (646, 573, 668, 606)], 24)
    red, blue, light = colours[..., 0], colours[..., 2], bright(colours)
    boot = red - blue > .10
    white = (np.abs(red - blue) < .10) & (light > .22)
    repaint(colours, places(TRUNK) & white, collar)
    repaint(colours, places(TRUNK + SLEEVES) & ~white & ~places(SOLES + SHOES), jacket)
    repaint(colours, places(LEGS) & ~places(SHAFTS), trousers, .75)
    if shafts:                 # cloth wound around the shins
        mask = places(SHAFTS) & boot
        repaint(colours, mask, shafts, .5)
        turn = ((np.arange(SIZE)[:, None] + np.arange(SIZE)[None] * .06) / 17) % 1
        colours[mask] *= (.72 + .36 * np.clip(turn * 3, 0, 1) * (1 - .35 * turn))[mask][:, None]
    repaint(colours, places(SHOES + ([] if shafts else SHAFTS)) & boot, boots)
    repaint(hands, places(CUFFS), jacket, .8)
    hands[places(HANDS)] *= np.array((.93, .90, .88), np.float32)
    for whole, other in ((colours, hands), (relief, hands_relief)):
        whole[places(HANDS + CUFFS)] = other[places(HANDS + CUFFS)]
    if name == UNIFORMS:
        write(name, colours, relief)
    else:                      # the folds are the same
        write(name, colours, relief_of=UNIFORMS)


def paint():
    heads()
    green_beret()
    spy()
    informant()
    uniform(UNIFORMS, (.36, .39, .35), (.30, .315, .305), (.21, .24, .21), (.105, .095, .09))
    uniform("camp_guard_body", (.55, .47, .30), (.50, .43, .285), (.68, .63, .50), (.23, .15, .095), (.50, .44, .29))
    uniform("officer_body", (.45, .48, .455), (.35, .365, .365), (.15, .17, .16), (.085, .078, .075))
    uniform("camp_officer_body", (.46, .42, .29), (.43, .39, .27), (.74, .70, .60), (.20, .12, .075))
    uniform("underwear", (.74, .70, .62), (.74, .70, .62), (.70, .66, .58), (.40, .37, .33))
