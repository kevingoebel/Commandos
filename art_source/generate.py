"""Makes the plants, stones, fences, props and buildings of the game from the numbers in their
tables, and writes them to assets/models/. The same numbers always give the same model.

    blender -b --factory-startup -P art_source/generate.py -- [names or categories]

Without names it makes everything, and also:
- art_source/library.blend, with every model in a collection of its category
- docs/ASSET_CATALOGUE.md, a record of every model and its numbers

To add a model, add a line to a table with a new name and seed. Do not edit the library: it is
written again every time."""
import math, os, sys
import bpy

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, folder) for folder in ("nature", "props", "buildings")]
import barn, farm, farmhouse, plants, rocks, tropics
from kit import Prop, ROOT

# Category: its tables and the most triangles a model may have.
CATEGORIES = {
    "vegetation/trees": ({**plants.TREES, **tropics.TREES}, 6500),
    "vegetation/bushes": ({**plants.BUSHES, **tropics.BUSHES}, 2000),
    "vegetation/grass": (plants.GRASS, 110),
    "vegetation/plants": ({**plants.PLANTS, **tropics.PLANTS}, 300),
    "vegetation/forest_floor": (plants.FOREST_FLOOR, 1000),
    "environment/rocks": ({**plants.PEBBLES, **rocks.ROCKS}, 1300),
    "environment/fences": (farm.FENCES, 2500),
    "environment/props": (farm.PROPS, 2500),
    "buildings/houses": (farmhouse.HOUSES, 20000),
    "buildings/barns": (barn.BARNS, 20000),
}

# Width, depth and height of the invisible box that stops people and sight. The rail fences have
# scenes of their own in levels/components/, because they only stop people.
SOLID = {
    "fence_board_2m": (2, .24, 1.5), "fence_board_4m": (4, .24, 1.5), "fence_board_4m_broken": (4, .24, 1.5), "gate_farm_3m": (3.3, .2, 1.3),
    "wall_stone_2m": (2, .5, 1.0), "wall_stone_4m": (4, .5, 1.0), "wall_stone_4m_broken": (4, .5, .9), "wall_stone_5m": (5, .5, 1.15),
    "wall_stone_6m": (6, .5, 1.15), "hedge_2m": (2, 1.1, 1.8), "hedge_4m": (4, 1.1, 1.8), "crate_large_02": (1.36, 1.36, 1.2), "crates_high_2m": (1.95, 1.95, 1.95), "crates_high_3m": (2.95, 1.45, 1.95),
    "log_pile": (2.5, 1.1, 1.2), "milk_churns": (.9, .7, .7), "grain_sacks": (2.2, 1.1, .5), "farm_crates": (2.0, 1.9, 1.1), "crate_large_01": (1.0, .85, .77),
    "crate_small_01": (.62, .5, .4), "barrel_01": (.7, .7, .95), "sandbags_2m": (2.2, .75, .9), "tree_stump_01": (.65, .65, .45), "tree_fallen_01": (4.2, .5, .45),
    "hay_cart": (3.9, 1.9, 1.4),
}
# These get a scene in levels/nature/, once: trees with the radius of their trunk, and bushes that
# hide whoever crouches in them with the radius of the hiding place.
TRUNKS = {"tree_oak_01": .32, "tree_oak_02": .42, "tree_beech_01": .34, "tree_birch_01": .2, "tree_birch_02": .17, "tree_poplar_01": .28, "tree_apple_01": .2, "tree_young_01": .1,
          "tree_dead_01": .28, "tree_fir_01": .24, "tree_fir_02": .25, "tree_fir_young_01": .12, "tree_pine_01": .28,
          "tree_palm_01": .2, "tree_palm_02": .2, "tree_palm_03": .2, "tree_banana_01": .2, "tree_banana_02": .2, "tree_bamboo_01": .8, "tree_bamboo_02": .6, "tree_rainforest_01": .4,
          "tree_rainforest_02": .35, "tree_banyan_01": 1.2}
HIDES = {"bush_hazel_01": 1.35, "bush_hazel_02": 1.15, "bush_hawthorn_01": 1.2, "bush_privet_01": 1.05, "bush_jungle_01": 1.3, "bush_jungle_02": 1.3}


def obstacle(name, maker, numbers):
    """The collision of a model, or nothing."""
    ending = "-convcolonly"         # Godot makes an invisible shape of it
    if name in SOLID:
        w, d, h = SOLID[name]
        box = Prop()
        box.box("dark", (.65 if name == "hay_cart" else 0, 0, h / 2), (w, d, h))
        return box.finish(name + ending)
    if name.startswith(("rock_medium", "rock_large")):
        return maker(**{**numbers, "detail": 2}).finish(name + ending)


def make(category, name, maker, numbers):
    """Returns the objects of a model, still at their places."""
    made = maker(**numbers)
    # Most models are one piece. Buildings have parts: (name, piece, place, degrees around the vertical axis).
    objects = []
    for part, piece, place, angle in made if isinstance(made, list) else [(name, made, (0, 0, 0), 0)]:
        o = piece.finish(part)
        o.location, o.rotation_euler.z = place, math.radians(angle)
        objects.append(o)
    shape = obstacle(name, maker, numbers)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects + ([shape] if shape else []):
        o.select_set(True)
    folder = os.path.join(ROOT, "assets", "models", category)
    os.makedirs(folder, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, name + ".glb"), export_format="GLB", use_selection=True, export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
    if shape:
        bpy.data.objects.remove(shape)
    if name in TRUNKS or name in HIDES:
        write_scene(category, name)
    return objects


def write_scene(category, name):
    path = os.path.join(ROOT, "levels", "nature", name + ".tscn")
    if os.path.exists(path):
        return
    hides = name in HIDES
    height, radius = (1.25, HIDES[name]) if hides else (3.0, TRUNKS[name])
    note = 'editor_description = "A large bush that hides whoever crouches in it: it blocks sight, but nobody\'s way."\ncollision_layer = 16\n' if hides else ""
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(f"""[gd_scene format=3]

[ext_resource type="PackedScene" path="res://assets/models/{category}/{name}.glb" id="model"]

[sub_resource type="CylinderShape3D" id="shape"]
height = {height}
radius = {radius}

[node name="{name.title().replace("_", "")}" type="StaticBody3D"]
{note}collision_mask = 0

[node name="CollisionShape3D" type="CollisionShape3D" parent="."]
position = Vector3(0, {height / 2}, 0)
shape = SubResource("shape")

[node name="Model" parent="." instance=ExtResource("model")]
""")


def main():
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    known = {n for c, (table, _) in CATEGORIES.items() for n in (c, *table)}
    if set(wanted) - known:
        sys.exit("Unknown: " + ", ".join(sorted(set(wanted) - known)))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    too_heavy, record, row = [], [], 0.0
    for category, (table, budget) in CATEGORIES.items():
        x, deepest, lines = 0.0, 0.0, []
        for name, (maker, numbers) in table.items():
            if wanted and name not in wanted and category not in wanted:
                continue
            objects = make(category, name, maker, numbers)
            triangles = sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
            corners = [o.matrix_basis @ v.co for o in objects for v in o.data.vertices]
            size = [max(c[i] for c in corners) - min(c[i] for c in corners) for i in range(3)]
            print(f"made {category}/{name}: {triangles} triangles, " + " x ".join(f"{s:.1f}" for s in size) + " m")
            if triangles > budget:
                too_heavy.append(f"{name}: {triangles} of {budget}")
            lines.append((name, triangles, size, maker, numbers))
            # Side by side in the library.
            x += size[0] / 2 + .5
            for o in objects:
                o.location.x += x
                o.location.y += row
                if o.name != name:
                    o.name = o.data.name = f"{name}.{o.name}"      # frees the name of the part
            x += size[0] / 2 + .5
            deepest = max(deepest, size[1])
            to_collection(category, objects)
        row -= deepest + 3
        record.append((category, budget, lines))
    if not wanted:
        save_library()
        write_catalogue(record)
    if too_heavy:
        sys.exit("Too many triangles: " + ", ".join(too_heavy))


def to_collection(category, objects):
    parent = bpy.context.scene.collection
    for i in range(category.count("/") + 1):
        path = "/".join(category.split("/")[:i + 1])
        collection = bpy.data.collections.get(path)
        if not collection:
            collection = bpy.data.collections.new(path)
            parent.children.link(collection)
        parent = collection
    for o in objects:
        bpy.context.scene.collection.objects.unlink(o)
        parent.objects.link(o)


def save_library():
    path = os.path.join(HERE, "library.blend")
    for m in bpy.data.materials:
        if m.name.startswith("twigs_"):         # shows leaves instead of cards
            nodes, links = m.node_tree.nodes, m.node_tree.links
            picture = nodes.new("ShaderNodeTexImage")
            picture.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", m.name + ".png"))
            shader = nodes["Principled BSDF"]
            links.new(picture.outputs["Color"], shader.inputs["Base Color"])
            links.new(picture.outputs["Alpha"], shader.inputs["Alpha"])
    # Only the scene. A normal save would add the window layout, with folders of whoever runs this.
    bpy.data.libraries.write(path, {bpy.context.scene}, path_remap="RELATIVE", compress=True)


def write_catalogue(record):
    text = ["# Asset catalogue", "", "Written by `art_source/generate.py`; do not edit. The numbers of a model are explained at the function that makes it.", ""]
    for category, budget, lines in record:
        text += [f"## {category}", "", f"At most {budget:,} triangles each.", "", "| Model | Triangles | Width x depth x height (m) | Made by | Numbers |", "|---|---|---|---|---|"]
        for name, triangles, size, maker, numbers in lines:
            how = ", ".join(f"{k} {v}" for k, v in numbers.items())
            text.append(f"| `{name}` | {triangles:,} | {' x '.join(f'{s:.1f}' for s in size)} | `{maker.__module__}.{maker.__name__}` | {how} |")
        text.append("")
    with open(os.path.join(ROOT, "docs", "ASSET_CATALOGUE.md"), "w", encoding="utf-8", newline="\n") as file:
        file.write("\n".join(text))


main()
