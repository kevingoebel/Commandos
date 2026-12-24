"""Makes the buildings of the game and writes them to assets/models/buildings/.

    blender -b --factory-startup -P art_source/buildings/build.py -- [names]"""
import os, sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import barn, farmhouse
from parts import export

BUILDINGS = {"farmhouse_02_ground": ("houses", farmhouse.ground), "farmhouse_02_upper": ("houses", farmhouse.upper), "farmhouse_02_roof": ("houses", farmhouse.roof),
             "barn_02_ground": ("barns", barn.ground), "barn_02_roof": ("barns", barn.roof)}

names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for name, (folder, make) in BUILDINGS.items():
    if names and name not in names:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    export("buildings/" + folder, name, make())
