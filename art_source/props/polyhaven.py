"""Turns scanned models from Poly Haven into light game models. Their materials are written to
assets/materials/ under the same name. Run from the project folder, with a folder that holds each
model's glTF download as <name>/<name>.gltf:

    blender -b --factory-startup -P art_source/props/polyhaven.py -- <folder>"""
import os, sys
import bpy

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FOLDER = sys.argv[sys.argv.index("--") + 1]
# Name: (source, faces, picture size, scale, solid, objects to keep). An empty list keeps all of them.
MOSS = "rock_moss_set_01"
MODELS = {"rock_07": ("rock_07", 420, 1024, 7, True, []), "rock_09": ("rock_09", 420, 1024, 14, True, []),
          "rock_moss_1": (MOSS, 500, 1024, 1, True, [MOSS + "_rock01"]), "rock_moss_2": (MOSS, 500, 1024, 1, True, [MOSS + "_rock04"]), "rock_moss_3": (MOSS, 500, 1024, 1, True, [MOSS + "_rock05"]),
          "fern": ("fern_02", 900, 1024, 1, False, ["fern_02_a"]), "old_tyre": ("old_tyre", 500, 512, 1, False, []), "wine_barrel": ("wine_barrel_01", 700, 512, 1, True, []),
          "metal_office_desk": ("metal_office_desk", 900, 512, 1, True, []), "worn_metal_rack": ("worn_metal_rack", 700, 512, 1, True, []),
          "lifebuoy": ("lifebuoy", 500, 512, 1, False, []), "metal_jerrycan": ("metal_jerrycan_green", 500, 512, 1, False, [])}
MATERIAL = """[gd_resource type="ORMMaterial3D" format=3]

[ext_resource type="Texture2D" path="res://assets/textures/{0}_diff.jpg" id="1"]
[ext_resource type="Texture2D" path="res://assets/textures/{0}_nor.jpg" id="2"]
[ext_resource type="Texture2D" path="res://assets/textures/{0}_arm.jpg" id="3"]

[resource]
resource_name = "{0}"
albedo_texture = ExtResource("1")
orm_texture = ExtResource("3")
normal_enabled = true
normal_texture = ExtResource("2")
"""

for name, (origin, faces, size, scale, is_solid, keep) in MODELS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source = os.path.join(FOLDER, origin)
    bpy.ops.import_scene.gltf(filepath=os.path.join(source, origin + ".gltf"))
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and (not keep or o.name in keep)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = o.data.name = name
    ratio = faces / max(len(o.data.polygons), 1)
    if ratio < 1 and name != "fern":
        m = o.modifiers.new("light", "DECIMATE")
        m.ratio = ratio
        bpy.ops.object.modifier_apply(modifier=m.name)
    # The origin goes under the middle.
    xs, ys, zs = ([v.co[k] for v in o.data.vertices] for k in range(3))
    for v in o.data.vertices:
        v.co.x -= (min(xs) + max(xs)) / 2
        v.co.y -= (min(ys) + max(ys)) / 2
        v.co.z -= min(zs)
        v.co *= scale
    m = bpy.data.materials.new(origin + "_shared")
    o.data.materials.clear()
    o.data.materials.append(m)
    pictures = {p.split("_1k")[0][len(origin) + 1:]: os.path.join(source, "textures", p) for p in os.listdir(os.path.join(source, "textures"))}
    for old in list(bpy.data.materials):
        if old != m:
            bpy.data.materials.remove(old)
    m.name = origin
    for part, target in (("diff", "diff"), ("nor_gl", "nor"), ("arm", "arm"), ("rough", "arm")):
        if part in pictures:
            image = bpy.data.images.load(pictures[part])
            image.colorspace_settings.name = "Non-Color"
            image.scale(size, size)
            if part == "rough":        # occlusion, roughness and metal in one picture
                pixels = list(image.pixels)
                pixels[0::4], pixels[2::4] = [1.0] * (size * size), [0.0] * (size * size)
                image.pixels = pixels
            image.filepath_raw = os.path.join(ROOT, "assets", "textures", f"{origin}_{target}.jpg")
            image.file_format = "JPEG"
            image.save(quality=88)
    with open(os.path.join(ROOT, "assets", "materials", origin + ".tres"), "w", newline="\n") as file:
        file.write(MATERIAL.format(origin))
    selected = [o]
    if is_solid:
        block = o.copy()
        block.data = o.data.copy()
        block.name = name + "-convcolonly"
        block.data.materials.clear()
        bpy.context.scene.collection.objects.link(block)
        selected.append(block)
    bpy.ops.object.select_all(action="DESELECT")
    for p in selected:
        p.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "props", name + ".glb"), use_selection=True, export_format="GLB", export_yup=True)
    print("built", name, len(o.data.polygons), "faces", tuple(round(v, 2) for v in o.dimensions))
