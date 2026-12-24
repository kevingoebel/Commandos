"""Builds every character and writes assets/models/characters/*.glb.

blender -b --factory-startup -P art_source/characters/build.py [-- preview_folder]
"""
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import animations, human

OUT = os.path.join(HERE, "..", "..", "assets", "models", "characters")
SHARED = {"skin": (.80, .60, .47), "eyes": (.10, .08, .07), "mouth": (.60, .36, .31), "leather": (.20, .13, .08), "metal": (.40, .40, .40), "sole": (.10, .08, .07), "wood": (.34, .20, .11)}


def green_beret(b):
    human.build_body(b, .86, gaiters=True)
    human.build_beret(b)
    chest, hips = {"chest": 1}, {"hips": 1}
    # Webbing, pouches and a small pack.
    for s in (1, -1):
        b.box("webbing", (.075 * s, -.137, 1.27), (.035, .012, .36), chest)
        b.box("webbing", (.085 * s, -.140, 1.13), (.09, .05, .11), {"spine": 1})
    b.box("webbing", (0, .165, 1.30), (.24, .10, .26), chest, taper=.9)
    b.box("webbing", (-.17, .02, .95), (.05, .09, .15), hips)
    b.box("leather", (.185, .0, .90), (.025, .035, .22), {"hips": 1, "thigh_l": 1})


def spy(b):
    human.build_body(b, .60)
    b.box("shirt", (0, -.126, 1.415), (.07, .02, .10), {"chest": 1}, taper=1.3)
    b.box("tie", (0, -.140, 1.40), (.024, .012, .12), {"chest": 1})


def guard(b):
    human.build_body(b, .74)
    for s in (1, -1):
        b.box("leather", (.085 * s, -.135, 1.045), (.10, .045, .065), {"hips": 1, "spine": 1})
        b.box("leather", (.075 * s, -.134, 1.25), (.020, .010, .34), {"chest": 1})
    b.box("clothes", (-.10, .135, .97), (.17, .07, .15), {"hips": 1})
    b.loft("metal", [((.13, .150, .90), (.042, 0, 0), (0, .042, 0), {"hips": 1}), ((.13, .150, 1.04), (.042, 0, 0), (0, .042, 0), {"hips": 1})], 12)


def camp_guard(b):
    human.build_body(b, .80, gaiters=True)
    for s in (1, -1):
        b.box("leather", (.080 * s, -.135, 1.045), (.095, .050, .070), {"hips": 1, "spine": 1})
        b.box("leather", (.070 * s, -.134, 1.25), (.020, .010, .34), {"chest": 1})
        for i in range(4):         # the turns of the cloth around the shins
            z = .14 + i * .055
            b.loft("webbing", [((.1045 * s, .012, z), (.058 + i * .003, 0, 0), (0, .058 + i * .003, 0), {("shin_l" if s > 0 else "shin_r"): 1}), ((.1045 * s, .012, z + .010), (.058 + i * .003, 0, 0), (0, .058 + i * .003, 0), {("shin_l" if s > 0 else "shin_r"): 1})], 12)
    b.box("webbing", (-.12, .130, .98), (.16, .07, .16), {"hips": 1})
    b.loft("helmet", [((.14, .140, .90), (.050, 0, 0), (0, .036, 0), {"hips": 1}), ((.14, .140, 1.05), (.044, 0, 0), (0, .034, 0), {"hips": 1})], 12)


def informant(b):
    human.build_body(b, .74, sleeves="clothes")
    # A cloth tied around the neck.
    b.loft("scarf", [((0, .008, 1.470), (.098, 0, 0), (0, .090, 0), {"chest": 1}), ((0, .006, 1.500), (.088, 0, 0), (0, .086, 0), {"chest": 1, "neck": 1}), ((0, .010, 1.525), (.066, 0, 0), (0, .066, 0), {"neck": 1})], 16, False)
    b.box("scarf", (.03, -.105, 1.44), (.05, .02, .10), {"chest": 1})
    # A headcloth, wound round twice and tied at the side.
    D = {"head": 1}
    ring = lambda lean, z, w, d: ((lean, .006, z - .014), (w, 0, lean * .8), (0, d, 0), D)
    b.loft("headcloth", [ring(0, 1.722, .084, .104), ring(.004, 1.732, .096, .117), ring(.004, 1.756, .099, .120), ring(-.004, 1.768, .092, .112), ring(-.006, 1.778, .097, .117), ring(-.006, 1.800, .092, .110), ring(0, 1.818, .070, .084), ring(0, 1.826, .02, .02)], 22)
    b.loft("headcloth", [((.095, .010, 1.752), (0, .020, 0), (0, 0, .018), D), ((.125, .012, 1.790), (0, .034, 0), (.008, 0, .016), D), ((.140, .014, 1.822), (0, .016, 0), (.004, 0, .006), D)], 8)


# name: (build, animations, colours)
CHARACTERS = {
    "green_beret": (green_beret, animations.OPERATIVE, {"clothes": (.36, .35, .23), "trousers": (.33, .32, .21), "gaiters": (.50, .46, .33), "boots": (.14, .10, .07), "webbing": (.52, .48, .34), "beret": (.13, .30, .17), "hair": (.23, .15, .09)}),
    "spy": (spy, animations.OPERATIVE, {"clothes": (.42, .33, .24), "trousers": (.23, .22, .22), "boots": (.12, .09, .07), "shirt": (.85, .82, .76), "tie": (.42, .12, .11), "cap": (.32, .27, .22), "helmet": (.24, .27, .24), "hair": (.12, .09, .07)}),
    "guard": (guard, animations.GUARD, {"clothes": (.36, .40, .36), "trousers": (.33, .35, .35), "boots": (.08, .07, .06), "helmet": (.24, .27, .24), "hair": (.45, .33, .20)}),
    "camp_guard": (camp_guard, animations.GUARD, {"clothes": (.58, .50, .32), "trousers": (.54, .47, .30), "gaiters": (.49, .43, .28), "webbing": (.44, .39, .26), "boots": (.27, .17, .10), "helmet": (.42, .39, .25), "hair": (.06, .05, .05), "skin": (.78, .58, .43)}),
    "informant": (informant, animations.OPERATIVE, {"clothes": (.66, .62, .50), "trousers": (.27, .30, .36), "boots": (.25, .18, .12), "scarf": (.50, .18, .13), "headcloth": (.62, .36, .30), "hair": (.07, .06, .06), "skin": (.66, .46, .32)}),
}


def build(name):
    make, clips, colours = CHARACTERS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = animations.FPS
    materials = {n: human.make_material(n, c, .45 if n in ("metal", "helmet", "boots") else .85, .7 if n == "metal" else 0) for n, c in (SHARED | colours).items()}
    armature = human.make_armature()
    b = human.Builder(armature, materials)
    make(b)
    b.finish()
    if name == "spy":
        b.start("Cap")
        human.build_flat_cap(b)
        b.finish()
        b.start("Helmet")
        human.build_steel_helmet(b)
        b.finish()
    if name in ("guard", "camp_guard"):
        b.start("Helmet")
        human.build_steel_helmet(b) if name == "guard" else human.build_round_helmet(b)
        b.finish()
        b.start("Rifle")
        human.build_rifle(b)
        b.finish()
    animations.bake(armature, clips)
    return armature, clips


def export(name):
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_optimize_animation_size=True,
                              export_def_bones=False, export_skins=True, export_materials="EXPORT")


if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in CHARACTERS:
        armature, clips = build(name)
        if extra:
            import preview
            preview.sheet(armature, clips, os.path.join(extra[0], name + ".png"), hide="Helmet" if name == "spy" else "")
        export(name)
        print("built", name, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces")
