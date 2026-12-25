"""Builds every character and writes assets/models/characters/*.glb. With "paint" it first writes
their pictures and materials. The first run downloads the originals (600 MB) to the given folder,
which must be outside the project.

    blender -b --factory-startup -P art_source/characters/build.py -- <folder> [paint] [names]"""
import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import animations, human, looks, people, recordings
from people import Surface, flatten_hair, narrow, part, replace_hands

OUT = os.path.join(HERE, "..", "..", "assets", "models", "characters")
COLOURS = {"leather": (.17, .115, .075), "metal": (.40, .40, .40), "wood": (.30, .175, .10), "steel": (.23, .26, .235), "steel_khaki": (.40, .365, .24), "webbing": (.47, .43, .30), "canvas": (.40, .37, .26), "tweed": (.31, .27, .22), "tin": (.27, .30, .27), "cap_grey": (.42, .45, .43), "cap_khaki": (.42, .38, .26)}
# Shiny ones: roughness and metal.
SURFACES = {"metal": (.45, .7), "steel": (.55, .1), "steel_khaki": (.6, .1), "leather": (.6, 0), "wood": (.6, 0)}


def belt(b, surface, look, height, width, thickness=.008):
    surface.strap(b, look, [(.33 * math.sin(a), -.33 * math.cos(a), height) for a in (math.tau * i / 16 for i in range(16))], width, thickness, True)


def braces(b, surface, look, belt_height, width, apart=.085):
    """Straps from the front of the belt over the shoulders to the back."""
    for s in (1, -1):
        front = [(apart * s, -.4, belt_height + (1.36 - belt_height) * i / 6) for i in range(7)]
        over = [((apart + .012) * s, .012 - .4 * math.cos(a), 1.40 + .4 * math.sin(a)) for a in (math.pi * i / 8 for i in range(1, 8))]
        back = [((apart - .045 * (1 - i / 6)) * s, .4, belt_height + (1.36 - belt_height) * i / 6) for i in reversed(range(7))]
        surface.strap(b, look, front + over + back, width)


def green_beret_kit(b, surface):
    belt(b, surface, "webbing", .985, .056)
    braces(b, surface, "webbing", 1.00, .036)
    for s in (1, -1):
        surface.pouch(b, "webbing", 38 * s, 1.045, (.085, .050, .115), .95)
        # Short gaiters between the trousers and the boots.
        shin = "shin_l" if s > 0 else "shin_r"
        b.loft("webbing", [((.1150 * s, y, z), (w, 0, 0), (0, d, 0), {shin: 1}) for y, z, w, d in ((.000, .085, .058, .078), (.008, .115, .054, .064), (.010, .190, .057, .062), (.008, .265, .063, .067))], 18)
        for z in (.13, .22):
            b.box("leather", (.1150 * s + .056 * s, .010, z), (.006, .045, .014), {shin: 1})
    surface.pouch(b, "canvas", 180, 1.29, (.25, .11, .25), .93)
    surface.pouch(b, "webbing", -95, .925, (.085, .050, .14))
    surface.pouch(b, "leather", 100, .895, (.034, .026, .21))


def sling(b, surface):
    """The part of the rifle sling at the front of the shoulder, where the hand holds it."""
    over = [(-.150, .012 - .4 * math.cos(a), 1.37 + .4 * math.sin(a)) for a in (math.pi * i / 8 for i in range(1, 7))]
    surface.strap(b, "leather", [(-.158, -.4, 1.24), (-.152, -.4, 1.32)] + over, .024, .010)


def guard_kit(b, surface):
    sling(b, surface)
    belt(b, surface, "leather", 1.03, .048)
    braces(b, surface, "leather", 1.04, .026)
    b.box("metal", surface.at((0, -.4, 1.03))[0] + people.V((0, -.010, 0)), (.050, .012, .040), {"hips": 1, "spine": 1})
    for s in (1, -1):
        for angle in (27, 45, 66):
            surface.pouch(b, "leather", angle * s, 1.022, (.048, .036, .068), .92)
    surface.pouch(b, "canvas", -150, .985, (.17, .065, .14))
    place, _out = surface.at((.15, .4, .96), (0, .012, .96))
    b.loft("tin", [((place.x, place.y + .045, place.z + h), (.052, 0, 0), (0, .052, 0), {"hips": 1}) for h in (-.10, .10)], 14)


def camp_guard_kit(b, surface):
    sling(b, surface)
    belt(b, surface, "leather", 1.03, .044)
    b.box("metal", surface.at((0, -.4, 1.03))[0] + people.V((0, -.010, 0)), (.040, .010, .034), {"hips": 1, "spine": 1})
    for s in (1, -1):
        surface.pouch(b, "leather", 40 * s, 1.022, (.105, .042, .072), .94)
    surface.pouch(b, "canvas", -150, .97, (.17, .065, .15))
    surface.strap(b, "webbing", [(x, -.4, z) for x, z in ((-.17, 1.02), (-.10, 1.15), (0, 1.29), (.085, 1.40))] + [(.115, .012 - .4 * math.cos(a), 1.40 + .4 * math.sin(a)) for a in (math.pi * i / 6 for i in range(1, 6))] + [(x, .4, z) for x, z in ((.07, 1.36), (-.02, 1.22), (-.12, 1.08))], .024)
    place, _out = surface.at((.15, .4, .96), (0, .012, .96))
    b.loft("tin", [((place.x, place.y + .032, place.z + h), (w, 0, 0), (0, w * .62, 0), {"hips": 1}) for h, w in ((-.085, .048), (-.02, .056), (.06, .050), (.085, .022))], 14)


def officer_kit(b, surface):
    """A belt with a strap over the shoulder, a holster and a map case."""
    sling(b, surface)
    belt(b, surface, "leather", 1.03, .052)
    b.box("metal", surface.at((0, -.4, 1.03))[0] + people.V((0, -.010, 0)), (.046, .010, .044), {"hips": 1, "spine": 1})
    surface.strap(b, "leather", [(x, -.4, z) for x, z in ((.17, 1.04), (.10, 1.17), (0, 1.30), (-.085, 1.41))] + [(-.115, .012 - .4 * math.cos(a), 1.40 + .4 * math.sin(a)) for a in (math.pi * i / 6 for i in range(1, 6))] + [(x, .4, z) for x, z in ((-.07, 1.36), (.02, 1.22), (.12, 1.08))], .026)
    surface.pouch(b, "leather", 58, 1.000, (.095, .046, .125), .82)
    surface.pouch(b, "leather", -128, .940, (.185, .040, .165))


# name: (body, pictures of the body, heads, kit, separate parts, animations)
WOOD, TUNIC = looks.WOOD, looks.TUNIC
CHARACTERS = {
    "green_beret": (WOOD, "green_beret_body", {"green_beret_head": "Professions/Police_Male_04"}, green_beret_kit, {}, animations.OPERATIVE),
    "spy": (looks.JACKET, "spy_body", {"spy_head": "Professions/Sports_Male_01"}, None, {"Cap": human.build_flat_cap}, animations.OPERATIVE),
    "informant": (TUNIC, "informant_body", {"informant_head": TUNIC}, None, {}, animations.OPERATIVE),
    "guard": (looks.GARDENER, "guard_body", {"guard_head_1": "Adults/Male_Adult_11", "guard_head_2": "Adults/Male_Adult_16", "guard_head_3": "Adults/Male_Adult_13"},
              guard_kit, {"Helmet": human.build_steel_helmet, "Rifle": human.build_rifle}, animations.GUARD),
    "camp_guard": (looks.GARDENER, "camp_guard_body", {"camp_guard_head_1": "Adults/Male_Adult_10", "camp_guard_head_2": "Professions/Business_Male_02"},
                   camp_guard_kit, {"Helmet": human.build_round_helmet, "Rifle": human.build_rifle}, animations.GUARD),
    "officer": (looks.GARDENER, "officer_body", {"guard_head_3": "Adults/Male_Adult_13"},
                officer_kit, {"Helmet": human.build_peaked_cap, "Rifle": human.build_submachine_gun}, animations.GUARD),
    "camp_officer": (looks.GARDENER, "camp_officer_body", {"camp_guard_head_2": "Professions/Business_Male_02"},
                     officer_kit, {"Helmet": lambda b: human.build_peaked_cap(b, "cap_khaki"), "Rifle": human.build_submachine_gun}, animations.GUARD),
}


def build(name, moving=True):
    person, look, heads, kit, extra, clips = CHARACTERS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = animations.FPS
    armature = human.make_armature()
    body = part(armature, person, "body", "Body", look)
    if person == looks.GARDENER:
        replace_hands(body, looks.BUILDER)
        narrow(body, people.SHAFTS, .43, 0, .80 if name == "camp_guard" else .92)
    if name == "green_beret":
        narrow(body, people.LEGS, .40, .12, .62)
    for i, (head_look, head) in enumerate(heads.items()):
        head = part(armature, head, "head", f"Head{i + 1}", head_look)
        people.tuck_neck(head)
        if extra:                  # a hat or helmet
            flatten_hair(head)
    materials = {n: human.make_material(n, c, *SURFACES.get(n, (.9, 0))) for n, c in COLOURS.items()}
    b = human.Builder(armature, materials)
    if kit:
        b.start("Kit")
        kit(b, Surface(body))
        b.finish()
    for extra_part, make in extra.items():
        b.start(extra_part)
        make(b)
        b.finish()
    if moving:
        animations.bake(armature, clips)
    return armature


def export(name):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_optimize_animation_size=True,
                              export_def_bones=False, export_skins=True, export_materials="EXPORT", export_image_format="NONE")


if __name__ == "__main__":
    recordings.folder, *rest = sys.argv[sys.argv.index("--") + 1:]
    if "paint" in rest:
        looks.paint()
        rest.remove("paint")
    for name in rest or CHARACTERS:
        build(name)
        export(name)
        print("built", name, {o.name: len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"})
