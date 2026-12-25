"""The shared skeleton of every person in the game, and the parts they wear. Blender 5.3, metres,
facing -Y. The joints are those of the people in people.py, so downloaded movements fit exactly."""
import bpy, math
from mathutils import Matrix, Quaternion, Vector as V

ANKLE = 0.1016
# name: (parent, head, tail)
BONES = {
    "hips": (None, (0, 0, .8952), (0, .0016, 1.0154)),
    "spine": ("hips", (0, .0016, 1.0154), (0, .0086, 1.1685)),
    "belly": ("spine", (0, .0086, 1.1685), (0, .0197, 1.3212)),
    "chest": ("belly", (0, .0197, 1.3212), (0, .0122, 1.5208)),
    "neck": ("chest", (0, .0122, 1.5208), (0, -.0081, 1.5871)),
    "head": ("neck", (0, -.0081, 1.5871), (0, -.0081, 1.80)),
    "weapon": ("chest", (-0.2, -0.2, 1.0), (-0.2, -0.2, 1.3)),
}
for side, s in (("l", 1), ("r", -1)):
    BONES |= {
        "shoulder_" + side: ("chest", (.0728 * s, .0236, 1.4594), (.2104 * s, .0254, 1.4281)),
        "upper_arm_" + side: ("shoulder_" + side, (.2104 * s, .0254, 1.4281), (.4161 * s, .0192, 1.2299)),
        "forearm_" + side: ("upper_arm_" + side, (.4161 * s, .0192, 1.2299), (.5876 * s, -.0809, 1.0456)),
        "hand_" + side: ("forearm_" + side, (.5876 * s, -.0809, 1.0456), (.6668 * s, -.1284, .9158)),
        "thigh_" + side: ("hips", (.0884 * s, 0, .8952), (.1095 * s, -.0163, .4970)),
        "shin_" + side: ("thigh_" + side, (.1095 * s, -.0163, .4970), (.1170 * s, .0145, ANKLE)),
        "foot_" + side: ("shin_" + side, (.1170 * s, .0145, ANKLE), (.1511 * s, -.1193, .0024)),
        "toe_" + side: ("foot_" + side, (.1511 * s, -.1193, .0024), (.1650 * s, -.1900, .0024)),
    }


class Builder:
    """Collects rings of vertices with bone weights into one mesh per part."""

    def __init__(self, armature, materials):
        self.armature, self.materials = armature, materials
        self.start("Body")

    def start(self, name):
        self.name, self.verts, self.faces, self.mats, self.weights = name, [], [], [], []

    def loft(self, material, rings, segments=14, caps=True):
        """rings: (centre, x axis, y axis, weights), the axes being the half sizes."""
        first = len(self.verts)
        for centre, ax, ay, weights in rings:
            for i in range(segments):
                a = 2 * math.pi * i / segments
                self.verts.append(V(centre) + V(ax) * math.cos(a) + V(ay) * math.sin(a))
                self.weights.append(weights)
        for r in range(len(rings) - 1):
            for i in range(segments):
                j = (i + 1) % segments
                a, b = first + r * segments, first + (r + 1) * segments
                self._face(material, (a + i, a + j, b + j, b + i))
        if caps:
            self._face(material, tuple(first + i for i in reversed(range(segments))))
            last = first + (len(rings) - 1) * segments
            self._face(material, tuple(last + i for i in range(segments)))

    def tube(self, material, points, segments=12, squash=1.0):
        """points: (centre, radius, weights) along a limb."""
        rings = []
        for i, (centre, radius, weights) in enumerate(points):
            before, after = V(points[max(i - 1, 0)][0]), V(points[min(i + 1, len(points) - 1)][0])
            along = (after - before).normalized()
            ax = along.cross(V((0, 1, 0))).normalized()
            ay = along.cross(ax)
            rings.append((centre, ax * radius, ay * radius * squash, weights))
        self.loft(material, rings, segments)

    def box(self, material, centre, size, weights, rotation=None, taper=1.0):
        first, half = len(self.verts), V(size) / 2
        rotation = rotation or Matrix.Identity(3)
        for z in (-1, 1):
            k = 1.0 if z < 0 else taper
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                self.verts.append(V(centre) + rotation @ V((x * half.x * k, y * half.y * k, z * half.z)))
                self.weights.append(weights)
        for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self._face(material, tuple(first + i for i in f))

    def cushion(self, material, centre, size, weights, rotation, taper=1.0):
        """A box with round edges."""
        first, n = len(self.verts), 16
        rounded = lambda v: math.copysign(abs(v) ** .4, v)
        rings = [(-.5, .86), (-.44, 1), (.44, taper), (.5, taper * .86)]
        for z, k in rings:
            for i in range(n):
                a = math.tau * (i + .5) / n
                self.verts.append(V(centre) + rotation @ V((rounded(math.cos(a)) * size[0] / 2 * k, rounded(math.sin(a)) * size[1] / 2 * k, z * size[2])))
                self.weights.append(weights)
        for r in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                self._face(material, (first + r * n + i, first + r * n + j, first + r * n + n + j, first + r * n + n + i))
        self._face(material, tuple(first + i for i in reversed(range(n))))
        self._face(material, tuple(first + (len(rings) - 1) * n + i for i in range(n)))

    def _face(self, material, indices):
        self.faces.append(indices)
        self.mats.append(material)

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        used = sorted(set(self.mats))
        for m in used:
            mesh.materials.append(self.materials[m])
        for polygon, m in zip(mesh.polygons, self.mats):
            polygon.material_index = used.index(m)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        for bone in BONES:
            obj.vertex_groups.new(name=bone)
        for i, weights in enumerate(self.weights):
            total = sum(weights.values())
            for bone, w in weights.items():
                if w > 0:
                    obj.vertex_groups[bone].add([i], w / total, "REPLACE")
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
        obj.parent = self.armature
        obj.modifiers.new("Armature", "ARMATURE").object = self.armature
        return obj


def make_material(name, colour, roughness=0.85, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in colour]
    shader.inputs["Base Color"].default_value = (*linear, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    m.diffuse_color = (*linear, 1)
    return m


def make_armature():
    data = bpy.data.armatures.new("Human")
    obj = bpy.data.objects.new("Human", data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (parent, head, tail) in BONES.items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = head, tail
        if parent:
            bone.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for bone in obj.pose.bones:
        bone.rotation_mode = "QUATERNION"
    return obj


def x(v): return (v, 0, 0)
def y(v): return (0, v, 0)


def dome(b, material, rings, segments=28):
    """Something on the head, from rings (height, half width, half depth, shift backwards)."""
    b.loft(material, [((0, -.024 + (r[3] if len(r) > 3 else 0), r[0]), x(r[1]), y(r[2]), {"head": 1}) for r in rings], segments)


def chin_strap(b, height, lean):
    for s in (1, -1):
        b.box("leather", (.080 * s, -.030, height), (.006, .012, .12), {"head": 1}, Matrix.Rotation(lean * s, 3, "Y"))


def build_steel_helmet(b, material="steel"):
    dome(b, material, [(1.668, .131, .157), (1.688, .115, .140), (1.720, .107, .128), (1.765, .103, .122), (1.800, .090, .106), (1.825, .063, .074), (1.838, .034, .040), (1.842, .008, .010)])
    # Raised at the brow, low over ears and neck.
    for i, v in enumerate(b.verts[:56]):
        front = max(0.0, -(v.y + .024) / .157)
        v.z += .060 * front ** 2 - .026 * (1 - front) * (1 if i < 28 else .5)
    chin_strap(b, 1.600, .28)


def build_round_helmet(b, material="steel_khaki"):
    """A plain dome with a short brim all around."""
    dome(b, material, [(1.700, .121, .141), (1.712, .110, .130), (1.745, .105, .125), (1.790, .095, .113), (1.822, .073, .086), (1.841, .040, .048), (1.847, .008, .010)])
    chin_strap(b, 1.635, .28)


def build_flat_cap(b):
    dome(b, "tweed", [(1.716, .088, .109), (1.732, .097, .119, -.003), (1.750, .105, .129, -.007), (1.764, .104, .128, -.007), (1.790, .094, .117, -.004), (1.810, .070, .088), (1.821, .034, .042, .002), (1.822, .006, .008, .002)])
    for v in b.verts:          # lower at the front
        v.z += .12 * (v.y + .02) * (1 if v.z > 1.74 else .5)
    b.loft("tweed", [((0, -.112, 1.724), x(.078), (0, .010, .007), {"head": 1}), ((0, -.142, 1.715), x(.070), (0, .012, .005), {"head": 1}), ((0, -.166, 1.705), x(.044), (0, .010, .004), {"head": 1})], 14)


def build_peaked_cap(b, material="cap_grey"):
    """An officer's cap: a stiff band, a wide crown and a leather peak."""
    dome(b, material, [(1.712, .090, .112), (1.752, .092, .115), (1.768, .112, .138, -.006), (1.786, .118, .146, -.008), (1.800, .100, .124, -.006), (1.806, .050, .062, -.004), (1.807, .008, .010, -.004)])
    for v in b.verts:          # higher at the front
        if v.z > 1.76:
            v.z -= .16 * (v.y + .02)
    b.loft("leather", [((0, -.024, z), x(w), y(d), {"head": 1}) for z, w, d in ((1.714, .0935, .1155), (1.722, .0945, .1165), (1.730, .0935, .1155))], 28, False)
    b.loft("leather", [((0, -.112, 1.732), x(.080), (0, .008, .005), {"head": 1}), ((0, -.148, 1.722), x(.070), (0, .008, .004), {"head": 1}), ((0, -.172, 1.712), x(.042), (0, .006, .003), {"head": 1})], 14)


def build_submachine_gun(b):
    """Lies like the rifle, but is a hand shorter: a tube with a wooden stock and a magazine."""
    W = {"weapon": 1}
    o = V(BONES["weapon"][1])
    r = lambda along, up, half_x, half_y: ((o.x, o.y + up, o.z + along), x(half_x), y(half_y), W)
    b.loft("wood", [r(.08, .035, .018, .056), r(.13, .032, .020, .054), r(.28, .012, .016, .032), r(.36, .004, .016, .025), r(.44, .002, .021, .028), r(.66, .0, .019, .022)], 10)
    b.loft("metal", [r(.40, -.022, .017, .017), r(.68, -.022, .017, .017)], 10)
    b.loft("metal", [r(.68, -.022, .020, .020), r(.88, -.022, .020, .020), r(.885, -.022, .010, .010)], 10)
    b.box("metal", (o.x + .10, o.y - .022, o.z + .60), (.17, .020, .034), W)
    b.loft("leather", [r(along, sag, .010, .002) for along, sag in ((.12, .080), (.32, .090), (.52, .075), (.72, .030))], 6)


def build_rifle(b):
    """A bolt-action rifle lying along the weapon bone: butt at its head, muzzle 1.1 m further."""
    W = {"weapon": 1}
    o = V(BONES["weapon"][1])
    r = lambda along, up, half_x, half_y: ((o.x, o.y + up, o.z + along), x(half_x), y(half_y), W)
    b.loft("wood", [r(0, .035, .019, .062), r(.05, .032, .021, .060), r(.22, .012, .017, .036), r(.32, .004, .017, .026), r(.40, .002, .022, .030), r(.62, .0, .021, .025), r(.92, -.002, .014, .017)], 10)
    b.loft("metal", [r(.40, -.022, .013, .013), r(.60, -.022, .012, .012), r(.62, -.020, .009, .009), r(1.10, -.018, .008, .008)], 8)
    b.box("metal", (o.x - .035, o.y - .012, o.z + .44), (.06, .012, .012), W)
    b.box("metal", (o.x, o.y + .035, o.z + .42), (.012, .03, .09), W)
    b.box("metal", (o.x, o.y - .035, o.z + 1.07), (.004, .02, .012), W)
    # The sling, between the butt and the front of the stock.
    b.loft("leather", [r(along, sag, .010, .002) for along, sag in ((.10, .085), (.30, .095), (.55, .080), (.80, .030))], 6)
