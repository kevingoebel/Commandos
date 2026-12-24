"""Renders one picture with every animation side by side, to judge poses without opening Godot."""
import bpy, math
from mathutils import Vector as V


def sheet(armature, clips, path, hide=""):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_specular_highlight = False
    scene.display.shading.show_cavity = True
    scene.display.shading.background_type = "VIEWPORT"
    scene.display.shading.background_color = (.55, .57, .6)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 1.0
    scene.display.shading.show_shadows = True
    shots = [("idle", .0, 25), ("idle", .0, 200)] + [(n, t, 60) for n in clips for t in ((.0, .3) if clips[n][2] and n not in ("idle", "down") else (.3, .6) if n != "down" else (0,)) if n != "idle"]
    columns = 8
    copies = []
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != hide]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = True
    for i, (name, t, angle) in enumerate(shots):
        action = next(a for a in bpy.data.actions if a.name in (name, name + "-loop"))
        armature.animation_data.action = action
        if action.slots:
            armature.animation_data.action_slot = action.slots[0]
        frame = t * clips[name][1] * 30
        scene.frame_set(int(frame), subframe=frame % 1)
        graph = bpy.context.evaluated_depsgraph_get()
        for o in meshes:
            copy = bpy.data.objects.new("copy", bpy.data.meshes.new_from_object(o.evaluated_get(graph)))
            copy.location = (i % columns * 1.7, 0, -(i // columns) * 2.3)
            copy.rotation_euler.z = math.radians(angle - 25 if angle > 100 else -angle)
            scene.collection.objects.link(copy)
            copies.append(copy)
    armature.animation_data.action = None
    rows = (len(shots) + columns - 1) // columns
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.collection.objects.link(camera)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(columns * 1.7, rows * 2.3 * 1.0)
    camera.location = ((columns - 1) * .85, -30, -(rows - 1) * 1.15 + .85 + 8)
    camera.rotation_euler = (math.radians(75), 0, 0)
    scene.camera = camera
    scene.render.resolution_x, scene.render.resolution_y = 1700, int(1700 * rows * 2.35 / (columns * 1.7))
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in copies + [camera]:
        bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        o.hide_render = False
