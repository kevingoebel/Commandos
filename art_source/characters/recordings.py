"""The movements and the people that the characters are made of. They are downloaded once to a
folder outside the project, because the originals take 600 MB.

Microsoft Rocketbox (MIT licence): people, and most movements. Mesh2Motion (CC0): climbing,
swimming, throwing, kneeling, punches and falls. Both are pinned to one version."""
import bpy, os, urllib.request
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V

ROCKETBOX = "https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/"
MESH2MOTION = "https://raw.githubusercontent.com/Mesh2Motion/mesh2motion-app/342da14956893dab0d2a4687588c2ce09f423e01/static/assets/human/animations/"
STEPS = ("walk", "run", "crouch_in", "crouch_out")

# Bone of the game: (bone in Rocketbox, bone in Mesh2Motion).
NAMES = {"hips": ("Pelvis", "pelvis"), "spine": ("Spine", "spine_01"), "belly": ("Spine1", "spine_02"), "chest": ("Spine2", "spine_03"), "neck": ("Neck", "neck_01"), "head": ("Head", "head")}
for _side in "lr":
    NAMES |= {bone + "_" + _side: (f"{_side.upper()} {rocketbox}", f"{mesh2motion}_{_side}") for bone, rocketbox, mesh2motion in (
        ("shoulder", "Clavicle", "clavicle"), ("upper_arm", "UpperArm", "upperarm"), ("forearm", "Forearm", "lowerarm"), ("hand", "Hand", "hand"),
        ("thigh", "Thigh", "thigh"), ("shin", "Calf", "calf"), ("foot", "Foot", "foot"), ("toe", "Toe0", "ball"))}

folder = ""


def fetch(url):
    path = os.path.join(folder, os.path.basename(url))
    if not os.path.exists(path):
        print("downloading", os.path.basename(url))
        os.makedirs(folder, exist_ok=True)
        request = urllib.request.Request(url, headers={"User-Agent": "asset-fetch/1.0"})
        with urllib.request.urlopen(request, timeout=120) as answer, open(path + ".part", "wb") as file:
            file.write(answer.read())
        os.replace(path + ".part", path)
    return path


def rigid(m):
    """A bone without the scale of the file, in metres."""
    m = Matrix(m.tolist() if isinstance(m, np.ndarray) else m)
    return Matrix.LocRotScale(m.to_translation(), m.to_quaternion(), None)


def import_file(path):
    """Everything in a file, as {type: [objects]}, and the actions in it."""
    actions = set(bpy.data.actions)
    before = set(bpy.data.objects)
    (bpy.ops.import_scene.fbx if path.endswith(".fbx") else bpy.ops.import_scene.gltf)(filepath=path)
    new = {}
    for o in set(bpy.data.objects) - before:
        new.setdefault(o.type, []).append(o)
    return new, [a for a in bpy.data.actions if a not in actions]


def remove(new, actions=()):
    for o in sum(new.values(), []):
        bpy.data.objects.remove(o)
    for action in actions:
        bpy.data.actions.remove(action)


def load_frames(name):
    """Every bone in every frame of a recording, kept for the next time."""
    cache = os.path.join(folder, "cache", name + ".npz")
    if not os.path.exists(cache):
        rocketbox = name.startswith("m_")
        kind = "motextr_xy/" if name[2:].startswith(STEPS) else "motextr_static/"
        scene = bpy.context.scene
        kept = scene.render.fps, scene.frame_start, scene.frame_end
        new, actions = import_file(fetch(ROCKETBOX + "Animations/all_animations_max_" + kind + name + ".max.fbx" if rocketbox else MESH2MOTION + name + ".glb"))
        armature = new["ARMATURE"][0]
        action = next(a for a in actions if "Footsteps" not in a.name and "MotionExtraction" not in a.name)
        bones = [b for b in armature.data.bones if "Nub" not in b.name]
        first, last = (round(f) for f in action.frame_range)
        frames = []
        for frame in range(first, last + 1):
            scene.frame_set(frame)
            frames.append([armature.matrix_world @ armature.pose.bones[b.name].matrix for b in bones])
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        np.savez_compressed(cache, bones=[b.name.removeprefix("Bip01 ") for b in bones], frames=np.array(frames, np.float32),
                            rest=np.array([armature.matrix_world @ b.matrix_local for b in bones], np.float32), fps=scene.render.fps)
        remove(new, actions)
        scene.render.fps, scene.frame_start, scene.frame_end = kept
    return np.load(cache)


def person_rest():
    """The bones of a person at rest. They are the same for all of them."""
    cache = os.path.join(folder, "cache", "rest.npz")
    if not os.path.exists(cache):
        new, actions = import_file(fetch(ROCKETBOX + "Avatars/Professions/Gardener_Male_01/Export/Gardener_Male_01.fbx"))
        armature = new["ARMATURE"][0]
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        np.savez(cache, bones=[b.name.removeprefix("Bip01 ") for b in armature.data.bones],
                 rest=np.array([armature.matrix_world @ b.matrix_local for b in armature.data.bones], np.float32))
        remove(new, actions)
    data = np.load(cache)
    return {str(b): rigid(m) for b, m in zip(data["bones"], data["rest"])}


class Recording:
    """A recording on the skeleton of the game: for each frame the turn of every bone away from
    its rest, and the place of the hips."""

    def __init__(self, name, person_rest, rest_heads):
        data = load_frames(name)
        index = {str(b): i for i, b in enumerate(data["bones"])}
        self.fps = float(data["fps"])
        rocketbox = name.startswith("m_")
        column = {bone: index[names[0 if rocketbox else 1]] for bone, names in NAMES.items()}
        rest = {bone: rigid(data["rest"][i]) for bone, i in column.items()}
        # Rocketbox recordings have the bones of our people. For others, first bring our rest into theirs.
        if rocketbox:
            offset = {bone: person_rest[NAMES[bone][0]].to_quaternion().inverted() for bone in NAMES}
        else:
            offset = {}
            for bone in NAMES:
                part, side = bone[:-2], bone[-2:]
                # A hand continues its forearm.
                start, end = {"upper_arm": ("upper_arm", "forearm"), "forearm": ("forearm", "hand"), "hand": ("forearm", "hand"),
                              "thigh": ("thigh", "shin"), "shin": ("shin", "foot"), "foot": ("foot", "toe")}.get(part, ("", ""))
                align = Quaternion()
                if end:
                    align = (rest_heads[end + side] - rest_heads[start + side]).rotation_difference(rest[end + side].translation - rest[start + side].translation)
                offset[bone] = rest[bone].to_quaternion().inverted() @ align
        size = rest_heads["hips"].z / rest["hips"].translation.z
        self.turns, self.hips = [], []
        for frame in data["frames"]:
            bones = {bone: rigid(frame[i]) for bone, i in column.items()}
            self.turns.append({bone: m.to_quaternion() @ offset[bone] for bone, m in bones.items()})
            self.hips.append(bones["hips"].translation * (1.0 if rocketbox else size))
        # Whoever walks through the recording has to stay in place, because the game moves them.
        self.travel = self.hips[-1] - self.hips[0]
        self.travel.z = 0
        if name[2:].startswith(STEPS):
            last = len(self.hips) - 1
            self.hips = [p - self.travel * (i / last) for i, p in enumerate(self.hips)]
        start = V((self.hips[0].x, self.hips[0].y, rest_heads["hips"].z))
        self.hips = [p - start for p in self.hips]
        self.seconds = (len(self.hips) - 1) / self.fps

    def at(self, seconds):
        """{"recorded": turns, "hips": offset from standing}. Holds the last pose after the end."""
        place = min(max(seconds, 0), self.seconds) * self.fps
        i = min(int(place), len(self.hips) - 2)
        return mix({"recorded": self.turns[i], "hips": self.hips[i]}, {"recorded": self.turns[i + 1], "hips": self.hips[i + 1]}, place - i)


def mix(a, b, part):
    """Between two recorded poses."""
    return {"recorded": {bone: near(q, b["recorded"][bone], part) for bone, q in a["recorded"].items()}, "hips": V(a["hips"]).lerp(V(b["hips"]), part)}


def near(a, b, part):
    b = b if a.dot(b) >= 0 else -b
    return a.slerp(b, part)
