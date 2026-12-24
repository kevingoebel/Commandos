"""Animations for the shared skeleton. Each is a function from time (0 to 1) to a pose. Most
poses come from downloaded animations. What has to be exact, such as hands on a rifle or a body over
a shoulder, is calculated and laid over the recording."""
import functools, math
from mathutils import Euler, Matrix, Quaternion, Vector as V
from human import ANKLE, BONES
from recordings import Recording, mix, near, person_rest

FPS = 30
TAU = 2 * math.pi
REST = {n: V(h) for n, (_p, h, _t) in BONES.items()}
TIP = {n: V(t) for n, (_p, _h, t) in BONES.items()}
LEN = {n: (TIP[n] - REST[n]).length for n in BONES}
S = {"l": 1, "r": -1}


def rot(pitch=0.0, yaw=0.0, roll=0.0):
    """Degrees. Pitch leans forward, yaw turns to the left, roll leans to the left."""
    return Euler((math.radians(pitch), math.radians(roll), math.radians(yaw)), "XYZ").to_quaternion()


def two_bones(root, target, a, b, pole):
    """Middle joint of a limb of lengths a and b from root to target, bending towards pole."""
    d = target - root
    dist = min(max(d.length, abs(a - b) + .001), (a + b) * .9995)
    d = d.normalized()
    side = (pole - d * pole.dot(d)).normalized()
    cosine = (a * a + dist * dist - b * b) / (2 * a * dist)
    return root + d * a * cosine + side * a * math.sqrt(max(0, 1 - cosine * cosine)), root + d * dist


def solve(p):
    """Turns a pose description into {bone: (head position, rotation from rest)}. The turns in the
    description come on top of the recording, if there is one."""
    out = {}
    recorded = p.get("recorded")
    raw = lambda bone: recorded[bone] if recorded else Quaternion()
    joint = lambda parent, bone: out[parent][0] + out[parent][1] @ (REST[bone] - REST[parent])
    added = p.get("hips_rot", rot())
    out["hips"] = (REST["hips"] + V(p.get("hips", (0, 0, 0))) + V(p.get("shift", (0, 0, 0))), added @ raw("hips"))
    for bone, parent in (("spine", "hips"), ("belly", "spine"), ("chest", "belly"), ("neck", "chest"), ("head", "neck")):
        added = added @ p.get(bone, rot())
        q = added @ raw(bone)
        if bone == "head" and p.get("level_head"):
            q = q.slerp(rot(*p.get("look", (0, 0, 0))) @ raw(bone), p["level_head"])
        if bone == "chest":
            chest_added = added
        out[bone] = (joint(parent, bone), q)
    chest_pos, chest_q = out["chest"]
    in_chest = lambda v: chest_pos + chest_q @ (V(v) - REST["chest"])

    if "weapon" in p:
        butt, muzzle, top = p["weapon"]
        butt, muzzle = in_chest(butt), in_chest(muzzle)
        along = (muzzle - butt).normalized()
        up = chest_q @ V(top)
        up = (up - along * up.dot(along)).normalized()
        # The rifle rests along +Z with its top towards -Y.
        m = Matrix((up.cross(along) * -1, -up, along)).transposed()
        if m.determinant() < 0:
            m = Matrix((up.cross(along), -up, along)).transposed()
        out["weapon"] = (butt, m.to_quaternion())
        grip = lambda d, drop: butt + along * d - up * drop
    else:
        out["weapon"] = (joint("chest", "weapon"), chest_q)

    walked = feet(p, recorded) if recorded else None
    for side, s in S.items():
        sr, ua, fa, hd = "shoulder_" + side, "upper_arm_" + side, "forearm_" + side, "hand_" + side
        th, sh, ft, to = "thigh_" + side, "shin_" + side, "foot_" + side, "toe_" + side
        arm = p.get("arm_" + side, ("fk", 5, 10, 15))
        free = recorded and "arm_" + side not in p
        out[sr] = (joint("chest", sr), chest_added @ raw(sr) if free else chest_q)
        shoulder = joint(sr, ua)
        if free:
            for bone, parent in ((ua, sr), (fa, ua), (hd, fa)):
                out[bone] = (joint(parent, bone), chest_added @ raw(bone))
        else:
            if arm[0] == "fk":       # swing forward, spread, bend of the elbow, optional turn inwards
                swing, spread, bend = (math.radians(v) for v in arm[1:4])
                turn = math.radians(arm[4]) if len(arm) > 4 else 0
                frame = chest_q @ Quaternion((0, 1, 0), -spread * s) @ Quaternion((1, 0, 0), -swing)
                frame_2 = frame @ Quaternion((0, 0, 1), -turn * s) @ Quaternion((1, 0, 0), -bend)
                elbow = shoulder + frame @ V((0, 0, -LEN[ua]))
                wrist = elbow + frame_2 @ V((0, 0, -LEN[fa]))
                hand_dir = frame_2 @ V((0, 0, -1))
            else:                    # ("ik", point in chest space) or ("grip", distance along the rifle), direction of the elbow and of the hand
                target = grip(arm[1], .02) if arm[0] == "grip" else in_chest(arm[1])
                pole = chest_q @ V(arm[2] if len(arm) > 2 else (.5 * s, .3, -1))
                back = (target - shoulder).normalized() * .07
                elbow, wrist = two_bones(shoulder, target - back, LEN[ua], LEN[fa], pole)
                hand_dir = chest_q @ V(arm[3]) if len(arm) > 3 else target - wrist
            chain(out, ua, sr, shoulder, elbow - shoulder)
            chain(out, fa, ua, elbow, wrist - elbow)
            chain(out, hd, fa, wrist, hand_dir)

        hip = joint("hips", th)
        hips_q = out["hips"][1]
        if recorded and "leg_" + side not in p:
            # The feet stay where the recording put them, however the hips have moved since.
            ankle, pole, turns = walked[side]
            knee, ankle = two_bones(hip, ankle, LEN[th], LEN[sh], pole)
            for bone, head, end in ((th, hip, knee), (sh, knee, ankle)):
                was = turns[bone] @ (TIP[bone] - REST[bone])
                out[bone] = (head, was.rotation_difference(end - head) @ turns[bone])
            out[ft] = (ankle, turns[ft])
            out[to] = (joint(ft, to), turns[to])
            continue
        leg = p.get("leg_" + side, ("foot", (0, 0, 0), 0))
        if leg[0] == "fk":       # swing forward, spread, bend of the knee, foot
            swing, spread, bend = (math.radians(v) for v in leg[1:4])
            frame = hips_q @ Quaternion((0, 1, 0), -spread * s) @ Quaternion((1, 0, 0), -swing)
            frame_2 = frame @ Quaternion((1, 0, 0), bend)
            knee = hip + frame @ V((0, 0, -LEN[th]))
            ankle = knee + frame_2 @ V((0, 0, -LEN[sh]))
            foot_dir = frame_2 @ Quaternion((1, 0, 0), math.radians(leg[4] if len(leg) > 4 else 0)) @ (TIP[ft] - REST[ft])
        else:                    # offset of the ankle from standing, and pitch of the foot
            target = V((.105 * s, .01, ANKLE)) + V(leg[1])
            yaw = Quaternion((0, 0, 1), math.radians(leg[3] if len(leg) > 3 else 8) * s)
            forward = hips_q @ V((0, -1, 0))
            forward.z = 0
            facing = V((0, -1, 0)) if forward.length < .3 else forward.normalized()
            knee, ankle = two_bones(hip, target, LEN[th], LEN[sh], yaw @ facing)
            foot_dir = yaw @ Quaternion((1, 0, 0), math.radians(leg[2])) @ (TIP[ft] - REST[ft])
        chain(out, th, "hips", hip, knee - hip)
        chain(out, sh, th, knee, ankle - knee)
        chain(out, ft, sh, ankle, foot_dir)
        out[to] = (joint(ft, to), out[ft][1])
    return out


def feet(p, recorded):
    """Where the recording has the ankles, and where it bends the knees to."""
    found = {}
    hips = REST["hips"] + V(p.get("hips", (0, 0, 0)))
    for side in S:
        th, sh, ft, to = (bone + "_" + side for bone in ("thigh", "shin", "foot", "toe"))
        hip = hips + recorded["hips"] @ (REST[th] - REST["hips"])
        knee = hip + recorded[th] @ (REST[sh] - REST[th])
        ankle = knee + recorded[sh] @ (REST[ft] - REST[sh])
        forward = recorded[th] @ V((0, -.05, 0))
        found[side] = (ankle, knee - (hip + ankle) / 2 + forward, {bone: recorded[bone] for bone in (th, sh, ft, to)})
    return found


def chain(out, bone, parent, head, direction):
    """Points a bone somewhere with as little twist as possible."""
    carried = out[parent][1] @ (TIP[bone] - REST[bone])
    out[bone] = (head, carried.rotation_difference(direction) @ out[parent][1])


# --- Building blocks ---

@functools.lru_cache(None)
def recording(name):
    return Recording(name, person_rest(), REST)


def during(name, t, start=0.0, end=None):
    """Part of a recording, in seconds."""
    r = recording(name)
    return r.at(lerp(start, r.seconds if end is None else end, t))


def looped(t, parts, blend=.4):
    """Recordings one after the other, and round again: (name, start, end) in seconds. Each flows
    into the next."""
    parts = [(recording(name), start, end or recording(name).seconds) for name, start, end in parts]
    now = t * sum(end - start for _r, start, end in parts)
    for i, (r, start, end) in enumerate(parts):
        if now <= end - start or i == len(parts) - 1:
            before, _start, last = parts[i - 1]
            return mix(before.at(last + now), r.at(start + now), smooth(now, 0, blend))
        now -= end - start


def moved(p, offset):
    p["hips"] = V(p["hips"]) + V(offset)
    return p


def breathe(t, amount=1.0):
    return amount * math.sin(TAU * t)


def lerp(a, b, t): return a + (b - a) * t
def smooth(t, a=0.0, b=1.0):
    t = min(max((t - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def stepping(p, t, amount=.35):
    """Lifts the feet a little, to turn on the spot."""
    step = during("m_walk_neutral", t % 1)["recorded"]
    legs = {bone: near(p["recorded"][bone], step[bone], amount) for bone in step if bone[:-2] in ("thigh", "shin", "foot", "toe")}
    p["recorded"] = p["recorded"] | legs
    return p


# Butt, muzzle and direction of the top, relative to the chest.
PORT_ARMS = ((-.26, -.17, .90), (.34, -.25, 1.50), (.3, -1, .3))
AT_SHOULDER = ((-.13, -.12, 1.47), (-.05, -1.2, 1.62), (0, 0, 1))
AT_HIP = ((-.17, .02, 1.12), (.06, -1.0, 1.24), (0, 0, 1))
ON_SHOULDER = ((-.225, .17, .76), (-.165, .19, 1.86), (-.3, 1, 0))


def with_rifle(p, hold=PORT_ARMS):
    p["weapon"] = hold
    p["arm_r"] = ("grip", .36, (-.6, .5, -1))
    p["arm_l"] = ("grip", .66, (.7, .1, -1))
    return p


def slung(p, hand=True):
    """The rifle hangs from the right shoulder, usually with a hand on its sling."""
    p["weapon"] = ON_SHOULDER
    if hand:
        p["arm_r"] = ("ik", (-.175, -.135, 1.27), (-.45, .5, -1), (.45, -.1, .9))
    return p


# --- Everyone ---

STANDING = [("m_idle_neutral_01", 0, 0), ("m_idle_look_around_01", 0, 0), ("m_idle_breathe_02", 0, 0)]


def idle(t): return looped(t, STANDING)
def turn(t): return stepping(during("m_idle_neutral_01", 0), t)
def walk(t): return during("m_walk_fast_02", t)
def run(t): return during("m_run_fast_01", t)
def talk(t): return looped(t, [("m_gestic_talk_neutral_01", 5.0, 14.6)])
def crouch_idle(t): return during("m_crouch_idle", t)


def crouch_walk(t):
    p = during("m_walk_neutral", t)
    p["shift"] = (0, .12, -.33)
    p["hips_rot"], p["spine"], p["chest"], p["level_head"] = rot(24), rot(14), rot(12), .8
    for side, s in S.items():
        p["arm_" + side] = ("fk", 52 + 14 * s * math.sin(TAU * t + .4), 12, 62)
    return p


def die(t):
    p = moved(during("death-d", t, .95), (0, .32 * smooth(t, .1, .5), .12 * smooth(t, .1, .45)))
    k = smooth(t, .05, .6)
    p["weapon"] = tuple(V(a).lerp(V(b), k) for a, b in zip(PORT_ARMS, ((-.62, .13, .75), (-.50, .13, 1.85), (1, .1, 0))))
    return p


def down(t): return die(1.0)


# Draped over the right shoulder of whoever carries: head behind, legs in front.
def carried(t):
    sway = 3 * breathe(t)
    return {"hips": (-.16, -.10, -.80), "hips_rot": rot(-72) @ rot(0, 180), "spine": rot(22), "chest": rot(26 + sway), "neck": rot(14), "head": rot(10),
            "arm_l": ("fk", 118 + sway, 12, 12), "arm_r": ("fk", 124 + sway, 10, 16), "leg_l": ("fk", 62 + sway, 3, 28, 40), "leg_r": ("fk", 56 - sway, 3, 36, 40)}


# --- Operatives ---

def throw(t): return during("grenade-throw", t, .55, 1.45)
def climb(t): return during("climb-ladder", t, 0, 1.21)
def kneel(t): return moved(looped(t, [("fixing-kneeling", 1.4, 4.4)]), (0, 0, .06))


# The surface of the water is 1.2 m above the feet of a standing swimmer.
def swim(t): return looped(t, [("swim-fwd", 0, 0)], .25)
def tread_water(t): return moved(during("swim-idle", t), (0, 0, -.35))


def punch(t):
    # Lands at the end, when the game deals the damage; the next one starts by pulling back.
    return during("punch-cross", t / .4, .30, 1.0) if t < .4 else during("punch-cross", (t - .4) / .6, 0, .30)


# From behind: one arm around the neck, the other over the mouth.
def takedown(t):
    grab, twist = smooth(t, 0, .22), smooth(t, .55, .72) * (1 - smooth(t, .80, 1))
    p = {"hips": (0, -.03 * grab, -.06 * grab), "hips_rot": rot(4 - 8 * grab), "chest": rot(6 - 8 * grab, 18 * twist), "head": rot(8, 10, 0),
         "leg_l": ("foot", (.05, -.13, 0), 0, 8), "leg_r": ("foot", (-.05, .20, .02), 14, 25)}
    p["arm_r"] = ("ik", tuple(V((-.25, -.15, 1.15)).lerp(V((.10 - .16 * twist, -.40, 1.47)), grab)), (-1, -.2, -.5))
    p["arm_l"] = ("ik", tuple(V((.25, -.15, 1.15)).lerp(V((-.03 + .16 * twist, -.44, 1.60)), grab)), (1, -.2, -.3))
    return p


def carrying(p):
    p["arm_r"] = ("ik", (-.17, -.26, 1.38), (-1, 0, -.7))
    p["chest"] = rot(6, 0, -3)
    p["neck"] = rot(-3, 0, 8)
    return p


def carry_idle(t): return carrying(during("m_idle_breathe_02", t))
def carry_walk(t): return carrying(during("m_walk_neutral", t))


# --- Guards ---

def guard_idle(t): return slung(idle(t))
def guard_walk(t): return slung(during("m_walk_neutral", t))
def guard_talk(t): return slung(talk(t))
def enjoy(t): return slung(looped(t, [("m_drink_drinking", 1.0, 13.0)]), hand=False)


def guard_run(t):
    # Between jogging and sprinting. One recording starts with the other foot.
    return with_rifle(mix(during("m_run_neutral", (t + .5) % 1), during("m_run_fast_01", t), .4))


# On a log half a metre behind the feet, with the rifle across the knees.
def sit(t):
    p = moved(during("m_sit_chair_idle_look_around", t), (0, .40, 0))
    p["shift"] = (0, 0, -.08)
    p["spine"] = rot(8)
    p["weapon"] = ((-.52, -.30, 1.02), (.55, -.36, 1.08), (0, 0, 1))
    p["arm_r"] = ("grip", .36, (-.7, .4, -.8))
    p["arm_l"] = ("grip", .74, (.7, .4, -.8))
    return p


def guard_turn(t): return slung(turn(t))
def look_around(t): return with_rifle(during("m_idle_breathe_01", t), AT_HIP)
def search(t): return with_rifle(turn(t), AT_HIP)


def aiming(kick):
    p = with_rifle({"hips": (0, .01 + .02 * kick, -.05), "hips_rot": rot(3 - 3 * kick, -28), "spine": rot(2, 4), "chest": rot(4 - 5 * kick, 24),
                    "neck": rot(8, 0, -8), "head": rot(4, 0, -10), "leg_l": ("foot", (.04, -.17, 0), 0, 0), "leg_r": ("foot", (-.07, .19, .01), 8, 45)},
                   tuple(V(v) + V((0, .05 * kick, .015 * kick * i)) for i, v in enumerate(AT_SHOULDER)))
    p["arm_r"] = ("grip", .34, (-1, .2, -.5))
    p["arm_l"] = ("grip", .68, (.35, .1, -1))
    return p


def aim(t): return aiming(.04 * breathe(t))
def shoot(t): return aiming(smooth(t, 0, .06) * (1 - smooth(t, .08, .55)))


# On the knees and then forward, away from whoever stands behind.
def collapse(t): return slung(moved(during("death-a", lerp(t, smooth(t), .3), 2.35), (0, 0, .03 * smooth(t, .5, .9))), hand=False)


def held(t):
    s = math.sin(TAU * t)
    p = {"hips": (.02 * s, .08, -.05), "hips_rot": rot(-9, 5 * s), "spine": rot(-6), "chest": rot(-7, 7 * s), "neck": rot(-10), "head": rot(-14, 10 * s),
         "arm_r": ("ik", (-.05, -.15, 1.50), (-1, -.3, -.6)), "arm_l": ("ik", (.07, -.17, 1.55), (1, -.3, -.6)),
         "leg_l": ("foot", (.05, -.12, .03 + .03 * s), -10, 10), "leg_r": ("foot", (-.05, -.02, .03 - .03 * s), -6, 12)}
    return slung(p, hand=False)


# name: (function, seconds, loops, keys). Steps last as long as their length (metres) divided by the
# speed (metres per second) for which the game plays them at normal speed.
EVERYONE = {"idle": (idle, 26.3, True, 200), "turn": (turn, .9, True, 24), "die": (die, 1.25, False, 38), "down": (down, .5, True, 1), "carried": (carried, 1.0, True, 6), "talk": (talk, 9.6, True, 130)}
OPERATIVE = EVERYONE | {
    "walk": (walk, 1.80 / 2.2, True, 24), "run": (run, 3.50 / 5.0, True, 21), "crouch_idle": (crouch_idle, 6.9, True, 40), "crouch_walk": (crouch_walk, 1.50 / 1.2, True, 30),
    "climb": (climb, .85, True, 24), "swim": (swim, 1.6, True, 30), "tread_water": (tread_water, 3.0, True, 40), "punch": (punch, .6, False, 18), "kneel": (kneel, 3.0, True, 40),
    "takedown": (takedown, 1.0, False, 14), "throw": (throw, .6, False, 18), "carry_idle": (carry_idle, 10.0, True, 60), "carry_walk": (carry_walk, 1.50 / 1.54, True, 30)}
GUARD = EVERYONE | {
    "idle": (guard_idle, 26.3, True, 200), "turn": (guard_turn, .9, True, 24), "walk": (guard_walk, 1.50 / 1.5, True, 30), "run": (guard_run, 2.81 / 4.0, True, 21), "talk": (guard_talk, 9.6, True, 130), "sit": (sit, 8.7, True, 70),
    "look_around": (look_around, 6.0, True, 50), "search": (search, 1.1, True, 24), "aim": (aim, 2.0, True, 6), "shoot": (shoot, .6, False, 14), "held": (held, .5, True, 8), "collapse": (collapse, 1.4, False, 42), "enjoy": (enjoy, 12.0, True, 150)}


def bake(armature, animations):
    import bpy
    bones = armature.data.bones
    rest = {b.name: b.matrix_local.copy() for b in bones}
    armature.animation_data_create()
    for name, (pose_at, seconds, loops, keys) in animations.items():
        action = bpy.data.actions.new(name + ("-loop" if loops else ""))
        action.use_fake_user = True
        armature.animation_data.action = action
        for k in range(keys + 1):
            t = k / keys
            pose = solve(pose_at(t))
            frame = t * seconds * FPS
            matrices = {b: Matrix.Translation(h) @ q.to_matrix().to_4x4() @ rest[b].to_3x3().to_4x4() for b, (h, q) in pose.items()}
            for bone in armature.pose.bones:
                parent = bone.parent
                if parent:
                    offset = rest[parent.name].inverted() @ rest[bone.name]
                    basis = offset.inverted() @ matrices[parent.name].inverted() @ matrices[bone.name]
                else:
                    basis = rest[bone.name].inverted() @ matrices[bone.name]
                location, rotation, _ = basis.decompose()
                previous = bone.rotation_quaternion.copy()
                if k and previous.dot(rotation) < 0:
                    rotation.negate()
                bone.rotation_quaternion = rotation
                bone.keyframe_insert("rotation_quaternion", frame=frame)
                if bone.name in ("hips", "weapon"):
                    bone.location = location
                    bone.keyframe_insert("location", frame=frame)
    armature.animation_data.action = None
