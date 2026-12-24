"""Grows the plants of the game and writes them to assets/models/vegetation/.

    blender -b --factory-startup -P art_source/nature/build.py -- [names]"""
import os, sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plants
from kit import ROOT

FOLDERS = {"trees": plants.TREES, "bushes": plants.BUSHES, "grass": plants.GRASS}

names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for folder, makers in FOLDERS.items():
    out = os.path.join(ROOT, "assets", "models", "vegetation", folder)
    os.makedirs(out, exist_ok=True)
    for name, make in makers.items():
        if names and name not in names:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        o = make().finish(name)
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, name + ".glb"), export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
        print("built", name, sum(len(p.vertices) - 2 for p in o.data.polygons), "triangles", tuple(round(v, 1) for v in o.dimensions))
