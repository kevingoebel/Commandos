"""Renders the portraits of the operatives, as they look in the game, to
assets/ui/portrait_<name>.png. Run from the project folder, with the folder that holds the
downloads of the characters (see art_source/characters/recordings.py):

    blender -b --factory-startup -P art_source/ui/portraits.py -- <downloads> [folder for a test]"""
import math, os, sys
import bpy
from mathutils import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.dont_write_bytecode = True
import build, recordings

TURNS = {"green_beret": 16, "spy": -18, "informant": 14}       # of the camera, in degrees
LIGHTS = (((-1.45, -1.05, 2.2), 30, .6, (1, .93, .82)), ((1.3, .5, 2.1), 40, .5, (.72, .85, 1)), ((.9, -1.6, 1.5), 9, 1.2, (.85, .92, 1)), ((-1.2, .9, 1.9), 16, .5, (1, .85, .7)))


def look_at(o, place, target):
    o.location = place
    o.rotation_euler = (target - V(place)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def render(name, turn, folder):
    build.build(name, False)
    if "Cap" in bpy.data.objects:
        bpy.data.objects["Cap"].modifiers.new("smooth", "SUBSURF").render_levels = 2
    scene = bpy.context.scene
    target = V((0, 0, 1.635))
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens = 128
    t = math.radians(turn)
    look_at(camera, target + V((math.sin(t) * 1.42, -math.cos(t) * 1.42, .03)), target)
    scene.camera = camera
    for place, power, size, colour in LIGHTS:
        light = bpy.data.lights.new("light", "AREA")
        light.energy, light.size, light.color = power, size, colour
        look_at(bpy.data.objects.new("light", light), place, target)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 1.1, 1.6), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(build.human.make_material("wall", (.16, .18, .145), .9, 0))
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 96, True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = .35
    scene.render.resolution_x, scene.render.resolution_y = 288, 324
    scene.render.filepath = os.path.join(folder, f"portrait_{name}.png")
    bpy.ops.render.render(write_still=True)


recordings.folder, *rest = sys.argv[sys.argv.index("--") + 1:]
for name, turn in TURNS.items():
    render(name, turn, rest[0] if rest else os.path.join(ROOT, "assets", "ui"))
