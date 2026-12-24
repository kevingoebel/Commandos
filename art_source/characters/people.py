"""The people in the game: bodies and heads from Microsoft Rocketbox, repainted as clothes
and uniforms of the time. Bodies and heads fit each other in any combination."""
import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from human import BONES
from recordings import NAMES, ROCKETBOX, fetch, load_frames, person_rest, rigid

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SIZE = 1024
MATERIAL = """[gd_resource type="StandardMaterial3D" format=3]

[ext_resource type="Texture2D" path="res://assets/textures/{0}_diff.jpg" id="1"]
[ext_resource type="Texture2D" path="res://assets/textures/{1}_nor.jpg" id="2"]

[resource]
resource_name = "{0}"
albedo_texture = ExtResource("1")
roughness = {2}
normal_enabled = true
normal_texture = ExtResource("2")
"""
# The same parts are in the same place of every picture: (left, top, right, bottom) in pixels.
LEGS = [(0, 0, 320, 440), (700, 0, 1024, 440)]
SLEEVES = [(0, 440, 330, 856), (700, 440, 1024, 856)]
TRUNK = [(290, 0, 735, 985)]
HANDS = [(0, 840, 234, 970), (0, 970, 214, 1024), (778, 840, 1024, 970), (798, 970, 1024, 1024)]
CUFFS = [(0, 794, 239, 840), (773, 794, 1024, 840)]
SOLES = [(240, 745, 335, 900), (690, 745, 780, 900)]
SHOES = [(234, 855, 435, 970), (214, 970, 435, 1024), (595, 855, 778, 970), (595, 970, 798, 1024)]
SHAFTS = [(20, 357, 262, 474), (762, 357, 1024, 474)]

OURS = {names[0]: bone for bone, names in NAMES.items()}


def load(person):
    """{material: object} on the skeleton of the game, with relaxed hands."""
    bpy.ops.import_scene.fbx(filepath=fetch(f"{ROCKETBOX}Avatars/{person}/Export/{os.path.basename(person)}.fbx"))
    whole = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    skeleton = next(o for o in bpy.context.selected_objects if o.type == "ARMATURE")
    names = [g.name.removeprefix("Bip01 ") for g in whole.vertex_groups]
    weights = np.zeros((len(whole.data.vertices), len(names)))
    for vertex in whole.data.vertices:
        for g in vertex.groups:
            weights[vertex.index, g.group] = g.weight
    weights /= weights.sum(1, keepdims=True)

    points = np.array([whole.matrix_world @ v.co for v in whole.data.vertices])
    points = relax_hands(points, names, weights)
    whole.parent = None
    whole.modifiers.clear()
    whole.matrix_world = Matrix.Identity(4)
    whole.data.vertices.foreach_set("co", points.ravel())
    bpy.data.objects.remove(skeleton)

    # Fingers follow the hand, and the face follows the head.
    whole.vertex_groups.clear()
    merged = {bone: np.zeros(len(points)) for bone in BONES}
    for i, name in enumerate(names):
        merged[OURS.get(name) or ("hand_" + name[0].lower() if "Finger" in name else "head")] += weights[:, i]
    for bone, column in merged.items():
        group = whole.vertex_groups.new(name=bone)
        for i in np.nonzero(column > .01)[0]:
            group.add([int(i)], float(column[i]), "REPLACE")

    bpy.ops.object.select_all(action="DESELECT")
    whole.select_set(True)
    bpy.context.view_layer.objects.active = whole
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    return {o.data.materials[o.data.polygons[0].material_index].name.split(".")[0]: o for o in bpy.context.selected_objects}


def relax_hands(points, names, weights):
    """Bends the stretched fingers as in a recording of someone who just stands there."""
    data = load_frames("m_idle_neutral_01")
    index = {str(b): i for i, b in enumerate(data["bones"])}
    rest, moved = person_rest(), points * 0
    ones = np.c_[points, np.ones(len(points))]
    for i, name in enumerate(names):
        bend = Matrix.Identity(4)
        if "Finger" in name:
            hand = name[0] + " Hand"
            pose = lambda bone: rigid(data["frames"][0][index[bone]])
            bend = rest[hand] @ pose(hand).inverted() @ pose(name) @ rest[name].inverted()
        moved += weights[:, i:i + 1] * (ones @ np.array(bend).T)[:, :3]
    return moved


# --- Pictures ---

def picture(person, name):
    """A texture of a person as [row][column][red, green, blue], from the top."""
    image = bpy.data.images.load(fetch(f"{ROCKETBOX}Avatars/{person}/Textures/{name}.tga"))
    image.colorspace_settings.name = "Non-Color"
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    k = width // SIZE
    return pixels.reshape(SIZE, k, SIZE, k, 4).mean((1, 3))[::-1, :, :3].copy()


def save(pixels, name):
    image = bpy.data.images.new(name, SIZE, SIZE)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.concatenate([np.clip(pixels, 0, 1), np.ones((SIZE, SIZE, 1))], -1)[::-1].astype(np.float32).ravel())
    image.filepath_raw = os.path.join(ROOT, "assets", "textures", name + ".jpg")
    image.file_format = "JPEG"
    image.save(quality=90)
    bpy.data.images.remove(image)


def places(areas):
    mask = np.zeros((SIZE, SIZE), bool)
    for left, top, right, bottom in areas:
        mask[top:bottom, left:right] = True
    return mask


def bright(pixels):
    return pixels @ np.array([.3, .59, .11], np.float32)


def repaint(pixels, mask, colour, folds=1.0):
    """Gives the cloth another colour, with its own folds and wear."""
    light = bright(pixels[mask])
    pixels[mask] = np.array(colour) * ((light / np.median(light)) ** folds)[:, None]


def cover(pixels, areas, step):
    """Hides a label under the cloth beside it."""
    for left, top, right, bottom in areas:
        pixels[top:bottom, left:right] = pixels[top:bottom, left + step:right + step]


def write(name, colours, relief=None, relief_of=None, roughness=.9):
    save(colours, name + "_diff")
    if relief is not None:
        save(relief, name + "_nor")
    with open(os.path.join(ROOT, "assets", "materials", name + ".tres"), "w", newline="\n") as file:
        file.write(MATERIAL.format(name, relief_of or name, roughness))


def material(name):
    """A stand-in for previews. The game uses the one from assets/materials/ with the same name."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    surface = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    surface.inputs["Roughness"].default_value = .85
    colour = nodes.new("ShaderNodeTexImage")
    colour.image = bpy.data.images.load(os.path.join(ROOT, "assets", "textures", name + "_diff.jpg"))
    links.new(colour.outputs[0], surface.inputs["Base Color"])
    return m


# --- Parts ---

def part(armature, person, kind, name, look):
    """Adds the "body" or "head" of a person as a part of the character, painted with a material."""
    parts = load(person)
    wanted = next(o for m, o in parts.items() if m.endswith(kind))
    for o in parts.values():
        if o != wanted:
            bpy.data.objects.remove(o)
    wanted.name = wanted.data.name = name
    wanted.data.materials.clear()
    wanted.data.materials.append(material(look))
    wanted.data.polygons.foreach_set("material_index", [0] * len(wanted.data.polygons))
    wanted.parent = armature
    wanted.modifiers.new("Armature", "ARMATURE").object = armature
    return wanted


def faces_in(o, areas, above=0.0):
    """Which faces have their place in these parts of the picture."""
    uv, points = o.data.uv_layers.active.data, o.data.vertices
    found = []
    for p in o.data.polygons:
        x, y = (sum(uv[i].uv[k] for i in p.loop_indices) / len(p.vertices) * SIZE for k in (0, 1))
        found.append(points[p.vertices[0]].co.z > above and any(left <= x <= right and top <= SIZE - y <= bottom for left, top, right, bottom in areas))
    return found


def replace_hands(body, person):
    """Hands and cuffs of someone else."""
    other = part(body.parent, person, "body", "Hands", body.data.materials[0].name)
    for o, areas, unwanted in ((body, HANDS, True), (other, HANDS + CUFFS, False)):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.context.view_layer.objects.active = o
        o.data.polygons.foreach_set("select", [inside == unwanted for inside in faces_in(o, areas, .80)])
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.delete(type="FACE")
        bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    other.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()


def narrow(body, areas, top, bottom, factor):
    """Pulls trousers or boots closer to the shins, between two heights."""
    for i in {i for p, inside in zip(body.data.polygons, faces_in(body, areas)) if inside for i in p.vertices}:
        v = body.data.vertices[i]
        if v.co.z < top:
            _parent, knee, ankle = BONES["shin_l" if v.co.x > 0 else "shin_r"]
            axis = V(knee).lerp(V(ankle), (knee[2] - v.co.z) / (knee[2] - ankle[2]))
            scale = 1 + (factor - 1) * min((top - v.co.z) / .10, 1)
            v.co = V((axis.x + (v.co.x - axis.x) * scale, axis.y + (v.co.y - axis.y) * scale, max(v.co.z, bottom)))


def tuck_neck(head):
    """Keeps the skin below the neck under any collar."""
    for v in head.data.vertices:
        k = 1 - .16 * min(max((1.50 - v.co.z) / .05, 0), 1)
        v.co = V((v.co.x * k, .012 + (v.co.y - .012) * k, v.co.z))


def flatten_hair(head):
    """Keeps the hair inside a helmet."""
    middle, size = V((0, -.024, 1.70)), V((.093, .109, .115))
    for v in head.data.vertices:
        d = V([(a - m) / s for a, m, s in zip(v.co, middle, size)])
        if d.z > 0 and d.length > 1:
            d.normalize()
            v.co = middle + V([a * s for a, s in zip(d, size)])


class Surface:
    """The outside of a body, to put belts and pouches on. They move with the cloth under them."""

    def __init__(self, body):
        points = [v.co.copy() for v in body.data.vertices]
        self.tree = BVHTree.FromPolygons(points, [p.vertices for p in body.data.polygons])
        self.near = KDTree(len(points))
        for i, p in enumerate(points):
            self.near.insert(p, i)
        self.near.balance()
        names = [g.name for g in body.vertex_groups]
        self.weights = [{names[g.group]: g.weight for g in v.groups} for v in body.data.vertices]

    def at(self, outside, middle=None):
        """(place, direction outwards) on the way from a point towards the middle of the body."""
        outside = V(outside)
        middle = V(middle or (outside.x, .012, min(outside.z, 1.40)))
        place, _normal, _face, _distance = self.tree.ray_cast(outside, (middle - outside).normalized())
        return place, (outside - middle).normalized()

    def weight(self, place):
        return self.weights[self.near.find(place)[1]]

    def strap(self, b, look, points, width, thickness=.007, closed=False):
        """A flat strap over the body through points outside it."""
        points = [V(p) for p in points]
        points = [a.lerp(c, k / 3) for a, c in zip(points, points[1:] + points[:1]) for k in range(3)][:None if closed else -2]
        places = [self.at(p, (0, .012, p.z) if closed else None) for p in points]
        first, n = len(b.verts), len(places)
        for i, (p, out) in enumerate(places):
            before, after = (places[(i + d) % n if closed else min(max(i + d, 0), n - 1)][0] for d in (-1, 1))
            side = (after - before).cross(out).normalized() * width / 2
            weights = self.weight(p)
            for q in (p - side - out * .012, p + side - out * .012, p + side + out * thickness, p - side + out * thickness):
                b.verts.append(q)
                b.weights.append(weights)
        for i in range(n if closed else n - 1):
            a, c = first + i * 4, first + (i + 1) % n * 4
            for j in range(4):
                b._face(look, (a + j, a + (j + 1) % 4, c + (j + 1) % 4, c + j))

    def pouch(self, b, look, angle, height, size, taper=1.0):
        """A box lying against the body, at an angle from straight ahead to the left. Size is
        width, depth, height."""
        angle = math.radians(angle)
        out = V((math.sin(angle), -math.cos(angle), 0))
        place, _out = self.at(out * .33 + V((0, .012, height)), (0, .012, height))
        turn = Matrix((V((0, 0, 1)).cross(out), -out, V((0, 0, 1)))).transposed()
        weights, centre = self.weight(place), place + out * size[1] * .4
        b.cushion(look, centre, size, weights, turn, taper)
        # The flap.
        b.cushion(look, centre + V((0, 0, size[2] * .30)), (size[0] * taper * 1.05, size[1] * taper * 1.10, size[2] * .46), weights, turn)
        # Bags close with two straps and buckles.
        for side in (-1, 1) if size[0] > .15 else ():
            front = centre + turn @ V((side * size[0] * .26, 0, 0)) + out * size[1] * .50
            b.cushion("leather", front + V((0, 0, size[2] * .16)), (.020, .016, size[2] * .62), weights, turn)
            b.cushion("metal", front + out * .006 + V((0, 0, -size[2] * .02)), (.028, .012, .022), weights, turn)
