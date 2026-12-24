"""The shared skeleton and body of every person in the game. Blender 5.3, metres, facing -Y."""
import bpy, math
from mathutils import Matrix, Quaternion, Vector as V

ANKLE = 0.09
# name: (parent, head, tail)
BONES = {
    "hips": (None, (0, 0, 0.96), (0, 0, 1.08)),
    "spine": ("hips", (0, 0, 1.08), (0, 0, 1.22)),
    "chest": ("spine", (0, 0, 1.22), (0, 0, 1.47)),
    "neck": ("chest", (0, 0.01, 1.47), (0, 0, 1.56)),
    "head": ("neck", (0, 0, 1.56), (0, 0, 1.80)),
    "weapon": ("chest", (-0.2, -0.2, 1.0), (-0.2, -0.2, 1.3)),
}
for side, s in (("l", 1), ("r", -1)):
    BONES |= {
        "upper_arm_" + side: ("chest", (0.18 * s, 0.01, 1.43), (0.36 * s, 0.01, 1.215)),
        "forearm_" + side: ("upper_arm_" + side, (0.36 * s, 0.01, 1.215), (0.52 * s, 0.0, 1.01)),
        "hand_" + side: ("forearm_" + side, (0.52 * s, 0.0, 1.01), (0.62 * s, 0.0, 0.88)),
        "thigh_" + side: ("hips", (0.095 * s, 0, 0.93), (0.10 * s, -0.01, 0.50)),
        "shin_" + side: ("thigh_" + side, (0.10 * s, -0.01, 0.50), (0.105 * s, 0.01, ANKLE)),
        "foot_" + side: ("shin_" + side, (0.105 * s, 0.01, ANKLE), (0.115 * s, -0.17, 0.03)),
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


def build_body(b, coat_length=0.80, sleeves="clothes", trousers="trousers", gaiters=False):
    """Everything below the hat. A longer coat has a smaller coat_length, the height of its hem."""
    H, S, C = {"hips": 1}, {"spine": 1}, {"chest": 1}
    # Jacket: broad shoulders, narrow waist.
    b.loft("clothes", [
        ((0, 0, 0.90), x(.165), y(.115), H), ((0, 0, 0.99), x(.168), y(.118), H),
        ((0, 0, 1.07), x(.155), y(.108), {"hips": 1, "spine": 1}), ((0, -.003, 1.15), x(.158), y(.110), S),
        ((0, -.008, 1.24), x(.175), y(.122), {"spine": 1, "chest": 2}), ((0, -.010, 1.33), x(.192), y(.128), C),
        ((0, -.002, 1.40), x(.180), y(.112), C), ((0, .004, 1.440), x(.148), y(.095), C), ((0, .008, 1.470), x(.100), y(.080), C),
        ((0, .010, 1.49), x(.07), y(.066), C)], 20)
    # Skirt of the jacket, following both thighs.
    steps = 4
    rings = []
    for i in range(steps + 1):
        t = i / steps
        z = 1.05 + (coat_length - 1.05) * t
        rings.append(((0, 0, z), x(.166 + .062 * t), y(.118 + .072 * t),
                      {"hips": 1 - .5 * t, "thigh_l": .25 * t, "thigh_r": .25 * t}))
    first = len(b.verts)
    b.loft("clothes", rings, 20, caps=False)
    for i in range(first, len(b.verts)):
        side = b.verts[i].x / .2
        t = (1.05 - b.verts[i].z) / max(1.05 - coat_length, .01)
        b.weights[i] = {"hips": 1 - .8 * t, "thigh_l": .8 * t * min(max(.5 + side, 0), 1),
                        "thigh_r": .8 * t * min(max(.5 - side, 0), 1)}
    # Collar, belt and buckle, pockets, buttons.
    b.loft("clothes", [((0, .008, 1.462), x(.088), y(.082), C), ((0, .012, 1.515), x(.072), y(.070), {"chest": 2, "neck": 1})], 14, False)
    b.loft("leather", [((0, 0, 1.045), x(.170), y(.121), {"hips": 1, "spine": 1}), ((0, 0, 1.09), x(.168), y(.119), {"hips": 1, "spine": 1})], 20, False)
    b.box("metal", (0, -.122, 1.067), (.05, .012, .04), {"hips": 1, "spine": 1})
    for s in (1, -1):
        b.box("clothes", (.085 * s, -.130, 1.315), (.085, .018, .085), C)
        b.box("clothes", (.095 * s, -.118, .955), (.10, .02, .10), H)
    for z in (1.40, 1.33, 1.26, 1.19):
        b.box("metal", (0, -.137 + abs(1.33 - z) * .12, z), (.014, .008, .014), C if z > 1.24 else S)
    for side, s in (("l", 1), ("r", -1)):
        th, sh, ft = "thigh_" + side, "shin_" + side, "foot_" + side
        ua, fa, hd = "upper_arm_" + side, "forearm_" + side, "hand_" + side
        b.tube(trousers, [((.080 * s, 0, .97), .085, H), ((.092 * s, 0, .88), .092, {"hips": 1, th: 2}),
                          ((.097 * s, -.004, .72), .082, {th: 1}), ((.10 * s, -.010, .56), .066, {th: 3, sh: 1}),
                          ((.10 * s, -.012, .50), .063, {th: 1, sh: 1}), ((.10 * s, -.004, .44), .062, {th: 1, sh: 3}),
                          ((.103 * s, .008, .33), .062, {sh: 1})])
        top, boot = (.20, "gaiters") if gaiters else (.37, "boots")
        b.tube(boot, [((.103 * s, .010, .37 if not gaiters else .35), .070 if not gaiters else .066, {sh: 1}),
                      ((.104 * s, .014, .26), .064, {sh: 1}), ((.105 * s, .012, .16), .050, {sh: 1}),
                      ((.105 * s, .010, .08), .050, {sh: 1, ft: 1})])
        # Shoe: rings from heel to toe, with a sole.
        for part, z0, zs in (("boots", .052, 1.0), ("sole", .012, .25)):
            b.loft(part, [((.105 * s, .072, z0), x(.030), (0, 0, .034 * zs), {ft: 1}), ((.105 * s, .045, z0 + .008 * zs), x(.042), (0, 0, .046 * zs), {ft: 1}),
                          ((.107 * s, -.03, z0 + .012 * zs), x(.043), (0, 0, .050 * zs), {ft: 1}), ((.111 * s, -.11, z0 - .004 * zs), x(.049), (0, 0, .038 * zs), {ft: 1}),
                          ((.114 * s, -.165, z0 - .010 * zs), x(.043), (0, 0, .030 * zs), {ft: 1}), ((.115 * s, -.195, z0 - .014 * zs), x(.022), (0, 0, .020 * zs), {ft: 1})], 12)
        shoulder, elbow, wrist = V(BONES[ua][1]), V(BONES[fa][1]), V(BONES[hd][1])
        at = lambda a, c, t: tuple(a.lerp(c, t))
        b.tube(sleeves, [((.100 * s, .004, 1.400), .058, C), ((.150 * s, .006, 1.398), .070, {"chest": 2, ua: 1}),
                         ((.190 * s, .008, 1.382), .072, {"chest": 1, ua: 2}), ((.222 * s, .009, 1.352), .068, {ua: 1}),
                         (at(shoulder, elbow, .45), .062, {ua: 1}), (at(shoulder, elbow, .8), .054, {ua: 1}),
                         (tuple(elbow), .052, {ua: 1, fa: 1}), (at(elbow, wrist, .25), .051, {fa: 1}),
                         (at(elbow, wrist, .8), .042, {fa: 1}), (at(elbow, wrist, .97), .043, {fa: 1})])
        # Hand: palm, curled fingers and thumb.
        tip = V(BONES[hd][2])
        b.tube("skin", [(at(elbow, wrist, .95), .026, {fa: 1, hd: 1}), (at(wrist, tip, .2), .034, {hd: 1}), (at(wrist, tip, .55), .040, {hd: 1}),
                        (tuple(wrist.lerp(tip, .85) + V((-.012 * s, 0, 0))), .035, {hd: 1}), (tuple(wrist.lerp(tip, 1.0) + V((-.035 * s, 0, .002))), .022, {hd: 1})], 10, .62)
        b.tube("skin", [(tuple(wrist.lerp(tip, .25) + V((0, -.02, 0))), .014, {hd: 1}), (tuple(wrist.lerp(tip, .55) + V((-.01 * s, -.048, 0))), .013, {hd: 1}),
                        (tuple(wrist.lerp(tip, .8) + V((-.02 * s, -.050, 0))), .010, {hd: 1})], 8)
    build_head(b)


def build_head(b):
    N, D = {"neck": 1}, {"head": 1}
    b.tube("skin", [((0, .012, 1.45), .060, {"chest": 1, "neck": 1}), ((0, .010, 1.52), .056, N), ((0, .008, 1.59), .056, D)], 14)
    # Skull and jaw, chin to crown.
    b.loft("skin", [((0, -.052, 1.552), x(.024), y(.022), D), ((0, -.036, 1.566), x(.046), y(.052), D), ((0, -.018, 1.592), x(.060), y(.074), D),
                    ((0, -.006, 1.625), x(.069), y(.089), D), ((0, .002, 1.665), x(.074), y(.096), D), ((0, .006, 1.705), x(.077), y(.099), D),
                    ((0, .008, 1.745), x(.074), y(.094), D), ((0, .010, 1.780), x(.058), y(.074), D), ((0, .010, 1.802), x(.030), y(.040), D)], 18)
    b.loft("skin", [((0, -.090, 1.700), x(.010), (0, .010, 0), D), ((0, -.106, 1.672), x(.013), (0, .014, 0), D),
                    ((0, -.116, 1.648), x(.019), (0, .018, 0), D), ((0, -.098, 1.638), x(.014), (0, .012, 0), D)], 8)
    b.box("mouth", (0, -.094, 1.606), (.044, .012, .008), D)
    for s in (1, -1):
        b.box("eyes", (.030 * s, -.0905, 1.683), (.020, .012, .010), D)
        b.box("hair", (.031 * s, -.0945, 1.702), (.036, .012, .009), D)
        b.loft("skin", [((.074 * s, .012, 1.640), y(.010), (0, 0, .006), D), ((.083 * s, .016, 1.665), y(.018), (0, 0, .028), D), ((.078 * s, .012, 1.668), y(.010), (0, 0, .018), D)], 8)
    # Short hair at the back and sides.
    b.loft("hair", [((0, .030, 1.605), x(.056), y(.066), D), ((0, .024, 1.650), x(.077), y(.086), D), ((0, .020, 1.700), x(.081), y(.092), D),
                    ((0, .014, 1.750), x(.080), y(.097), D), ((0, .012, 1.790), x(.062), y(.078), D), ((0, .012, 1.815), x(.032), y(.042), D)], 18)


def build_steel_helmet(b, material="helmet"):
    D = {"head": 1}
    first = len(b.verts)
    b.loft(material, [((0, .006, 1.672), x(.128), y(.155), D), ((0, .006, 1.690), x(.112), y(.138), D), ((0, .006, 1.725), x(.102), y(.124), D),
                      ((0, .008, 1.775), x(.098), y(.118), D), ((0, .010, 1.815), x(.082), y(.098), D), ((0, .010, 1.842), x(.050), y(.060), D), ((0, .010, 1.850), x(.012), y(.014), D)], 24)
    # Raised at the brow, low over ears and neck.
    for i in range(first, first + 48):
        v = b.verts[i]
        front = max(0.0, -(v.y - .006) / .155)
        v.z += .038 * front ** 2 - .030 * (1 - front) * (1 if i < first + 24 else .5)
    b.box("leather", (.070, -.028, 1.60), (.008, .014, .11), D, Matrix.Rotation(.45, 3, "Y"))
    b.box("leather", (-.070, -.028, 1.60), (.008, .014, .11), D, Matrix.Rotation(-.45, 3, "Y"))


def build_round_helmet(b, material="helmet"):
    """A plain dome with a short brim all around."""
    D = {"head": 1}
    b.loft(material, [((0, .006, 1.692), x(.118), y(.138), D), ((0, .006, 1.704), x(.108), y(.128), D), ((0, .006, 1.735), x(.102), y(.121), D), ((0, .008, 1.785), x(.094), y(.111), D),
                      ((0, .010, 1.825), x(.074), y(.087), D), ((0, .010, 1.850), x(.042), y(.050), D), ((0, .010, 1.857), x(.010), y(.012), D)], 24)
    for s in (1, -1):
        b.box("leather", (.076 * s, -.020, 1.635), (.008, .012, .13), D, Matrix.Rotation(.30 * s, 3, "Y"))
    b.box("leather", (0, -.062, 1.560), (.09, .012, .010), D)


def build_beret(b):
    D = {"head": 1}
    b.loft("leather", [((0, .004, 1.735), x(.086), y(.106), D), ((0, .004, 1.752), x(.087), y(.107), D)], 20, False)
    # Pulled down over the right ear.
    b.loft("beret", [((0, .004, 1.748), x(.086), y(.106), D), ((-.022, .008, 1.768), (.118, 0, .022), y(.126), D), ((-.030, .010, 1.788), (.124, 0, .030), y(.130), D),
                     ((-.024, .010, 1.812), (.096, 0, .022), y(.104), D), ((-.016, .010, 1.824), (.040, 0, .008), y(.046), D)], 22)
    b.box("metal", (.040, -.112, 1.775), (.026, .010, .032), D)


def build_flat_cap(b):
    D = {"head": 1}
    b.loft("cap", [((0, .006, 1.728), x(.088), y(.108), D), ((0, .000, 1.755), x(.104), y(.128), D), ((0, -.006, 1.785), x(.102), y(.128), D), ((0, .004, 1.812), x(.070), y(.090), D), ((0, .008, 1.820), x(.02), y(.03), D)], 20)
    b.loft("cap", [((0, -.085, 1.744), x(.076), (0, .02, 0), D), ((0, -.150, 1.728), x(.058), (0, .022, 0), D), ((0, -.168, 1.724), x(.030), (0, .012, 0), D)], 14)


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
