"""Animations for the shared skeleton. Each is a function from time (0 to 1) to a pose, so feet
never slide: they stand still relative to the ground at the speed noted with each cycle."""
import math
from mathutils import Euler, Matrix, Quaternion, Vector as V
from human import ANKLE, BONES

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
    """Turns a pose description into {bone: (head position, rotation from rest)}."""
    out = {}
    q = p.get("hips_rot", rot())
    pos = REST["hips"] + V(p.get("hips", (0, 0, 0)))
    out["hips"] = (pos, q)
    joint = lambda parent, bone: out[parent][0] + out[parent][1] @ (REST[bone] - REST[parent])
    for bone, parent in (("spine", "hips"), ("chest", "spine"), ("neck", "chest"), ("head", "neck")):
        head = joint(parent, bone)
        q = out[parent][1] @ p.get(bone, rot())
        if bone == "head" and p.get("level_head"):
            q = q.slerp(rot(*p.get("look", (0, 0, 0))), p["level_head"])
        out[bone] = (head, q)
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

    for side, s in S.items():
        ua, fa, hd = "upper_arm_" + side, "forearm_" + side, "hand_" + side
        th, sh, ft = "thigh_" + side, "shin_" + side, "foot_" + side
        arm = p.get("arm_" + side, ("fk", 5, 10, 15))
        shoulder = joint("chest", ua)
        if arm[0] == "fk":       # swing forward, spread, bend of the elbow, optional turn inwards
            swing, spread, bend = (math.radians(v) for v in arm[1:4])
            turn = math.radians(arm[4]) if len(arm) > 4 else 0
            frame = chest_q @ Quaternion((0, 1, 0), -spread * s) @ Quaternion((1, 0, 0), -swing)
            frame_2 = frame @ Quaternion((0, 0, 1), -turn * s) @ Quaternion((1, 0, 0), -bend)
            elbow = shoulder + frame @ V((0, 0, -LEN[ua]))
            wrist = elbow + frame_2 @ V((0, 0, -LEN[fa]))
            hand_dir = frame_2 @ V((0, 0, -1))
        else:                    # ("ik", point in chest space) or ("grip", distance along the rifle)
            target = grip(arm[1], .02) if arm[0] == "grip" else in_chest(arm[1])
            pole = chest_q @ V(arm[2] if len(arm) > 2 else (.5 * s, .3, -1))
            back = (target - shoulder).normalized() * .07
            elbow, wrist = two_bones(shoulder, target - back, LEN[ua], LEN[fa], pole)
            hand_dir = target - wrist
        chain(out, ua, "chest", shoulder, elbow - shoulder)
        chain(out, fa, ua, elbow, wrist - elbow)
        chain(out, hd, fa, wrist, hand_dir)

        hip = joint("hips", th)
        hips_q = out["hips"][1]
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
            foot_dir = V((0, 0, 1)).rotation_difference(V((0, 0, 1))) @ (yaw @ Quaternion((1, 0, 0), math.radians(leg[2])) @ (TIP[ft] - REST[ft]))
        chain(out, th, "hips", hip, knee - hip)
        chain(out, sh, th, knee, ankle - knee)
        chain(out, ft, sh, ankle, foot_dir)
    return out


def chain(out, bone, parent, head, direction):
    """Points a bone somewhere with as little twist as possible."""
    carried = out[parent][1] @ (TIP[bone] - REST[bone])
    out[bone] = (head, carried.rotation_difference(direction) @ out[parent][1])


# --- Building blocks ---

def step(phase, stance, length, lift):
    """Ankle offset and foot pitch during a cycle: on the ground while phase < stance."""
    phase %= 1.0
    if phase < stance:
        t = phase / stance
        roll = -14 * max(0, 1 - t * 5) + 34 * max(0, (t - .72) / .28) ** 1.5
        return (0, -length / 2 + length * t, .055 * max(0, (t - .72) / .28) ** 1.5), roll
    t = (phase - stance) / (1 - stance)
    ease = t * t * (3 - 2 * t)
    return (0, length / 2 - length * ease, .055 * (1 - t) + lift * math.sin(math.pi * t)), 34 * (1 - t) ** 2 - 14 * t * t


def cycle(t, speed, seconds, stance, lift, drop, lean, bounce, arm_swing, elbow, twist=6, spread=8, width=0.0):
    length = speed * seconds * stance
    p = {}
    for side, s in S.items():
        (dx, dy, dz), pitch = step(t + (0 if side == "l" else .5), stance, length, lift)
        p["leg_" + side] = ("foot", (dx + width * s, dy, dz), pitch, 5)
        swing = math.cos(TAU * t) * arm_swing * -s
        p["arm_" + side] = ("fk", swing + lean * .4, spread, elbow + swing * .35)
    p["hips"] = (.014 * math.sin(TAU * t), 0, -drop + bounce * math.cos(2 * TAU * t + math.pi))
    p["hips_rot"] = rot(lean * .5, -twist * math.cos(TAU * t))
    p["spine"] = rot(lean * .25, twist * .6 * math.cos(TAU * t))
    p["chest"] = rot(lean * .25, twist * .9 * math.cos(TAU * t))
    p["level_head"] = .85
    return p


def breathe(t, amount=1.0):
    return amount * math.sin(TAU * t)


def lerp(a, b, t): return a + (b - a) * t
def smooth(t, a=0.0, b=1.0):
    t = min(max((t - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


PORT_ARMS = ((-.26, -.17, .90), (.34, -.25, 1.50), (.3, -1, .3))
AT_SHOULDER = ((-.13, -.12, 1.47), (-.05, -1.2, 1.62), (0, 0, 1))
AT_HIP = ((-.17, .02, 1.12), (.06, -1.0, 1.24), (0, 0, 1))


def with_rifle(p, hold=PORT_ARMS):
    p["weapon"] = hold
    p["arm_r"] = ("grip", .36, (-.6, .5, -1))
    p["arm_l"] = ("grip", .66, (.7, .1, -1))
    return p


# --- Everyone ---

def idle(t):
    return {"hips": (.01 * breathe(t), 0, -.012 + .003 * breathe(t)), "hips_rot": rot(0, 0, .6 * breathe(t)),
            "chest": rot(-1 + 1.2 * breathe(t)), "head": rot(1, 4 * math.sin(TAU * t), 0),
            "leg_l": ("foot", (.045, -.02, 0), 0, 14), "leg_r": ("foot", (-.045, .03, 0), 0, 14),
            "arm_l": ("fk", 3 + breathe(t), 11, 16), "arm_r": ("fk", 5 + breathe(t), 11, 18)}


def walk(t): return cycle(t, 2.2, .92, .60, .075, .045, 4, .014, 24, 20)
def run(t): return cycle(t, 5.0, .64, .36, .24, .085, 14, .030, 42, 80, 9, 12)


def crouch_pose(p):
    p["hips"] = (p["hips"][0], .10, p["hips"][2])
    p["hips_rot"] = rot(24) @ p.get("hips_rot", rot())
    p["spine"] = rot(14)
    p["chest"] = rot(12)
    p["level_head"] = .9
    return p


def crouch_idle(t):
    return crouch_pose({"hips": (0, 0, -.40 + .004 * breathe(t)), "leg_l": ("foot", (.05, -.20, 0), 0, 10), "leg_r": ("foot", (-.05, .20, .06), 32, 12),
                        "arm_l": ("fk", 45, 8, 60), "arm_r": ("fk", 30, 10, 70)})


def crouch_walk(t):
    p = cycle(t, 1.2, .95, .60, .07, .37, 0, .008, 14, 60, 5, 10, .03)
    p["arm_l"] = ("fk", p["arm_l"][1] + 35, 8, 62)
    p["arm_r"] = ("fk", p["arm_r"][1] + 30, 10, 65)
    return crouch_pose(p)


def die(t):
    fall = smooth(t, .1, .75) ** 1.4
    knees = smooth(t, 0, .35) * (1 - smooth(t, .35, .8))
    settle = math.sin(min(max((t - .72) / .28, 0), 1) * math.pi) * .02
    p = {"hips": (.02 * fall, lerp(0, .82, fall) + .05 * knees, lerp(-.01, -.835, fall) - .16 * knees + settle),
         "hips_rot": rot(-88 * fall + 6 * knees), "spine": rot(-3 * fall), "chest": rot(14 * knees - 2 * fall),
         "neck": rot(16 * knees - 6 * fall), "head": rot(0, 24 * fall),
         "arm_l": ("fk", lerp(15, -6, fall) + 50 * knees, lerp(12, 62, fall), lerp(20, 8, fall) + 40 * knees),
         "arm_r": ("fk", lerp(15, -6, fall) + 40 * knees, lerp(12, 38, fall), lerp(20, 12, fall) + 40 * knees),
         "leg_l": ("fk", lerp(4, 14, fall) + 38 * knees, lerp(2, 12, fall), lerp(8, 30, fall) + 62 * knees, 30 * fall),
         "leg_r": ("fk", lerp(4, 1, fall) + 34 * knees, lerp(2, 9, fall), lerp(8, 3, fall) + 60 * knees, 34 * fall)}
    k = smooth(t, .05, .6)
    p["weapon"] = tuple(V(a).lerp(V(b), k) for a, b in zip(PORT_ARMS, ((-.62, .13, .75), (-.50, .13, 1.85), (1, .1, 0))))
    return p


def down(t): return die(1.0)


# Draped over the right shoulder of whoever carries: head behind, legs in front.
def carried(t):
    sway = 3 * breathe(t)
    return {"hips": (-.16, -.10, -.80), "hips_rot": rot(-72) @ rot(0, 180), "spine": rot(22), "chest": rot(26 + sway), "neck": rot(14), "head": rot(10),
            "arm_l": ("fk", 118 + sway, 12, 12), "arm_r": ("fk", 124 + sway, 10, 16), "leg_l": ("fk", 62 + sway, 3, 28, 40), "leg_r": ("fk", 56 - sway, 3, 36, 40)}


def talk(t):
    wave = math.sin(TAU * t)
    p = idle(t)
    p["arm_r"] = ("fk", 34 + 8 * wave, 12, 78 + 14 * math.sin(2 * TAU * t), 25)
    p["arm_l"] = ("fk", 16 + 5 * math.sin(TAU * t + 1), 13, 40)
    p["head"] = rot(3 * math.sin(2 * TAU * t), 5 * wave, 3 * wave)
    return p


# --- Operatives ---

def throw(t):
    back, out = smooth(t, 0, .35), smooth(t, .38, .62)
    p = idle(0)
    p["hips_rot"] = rot(-6 * back + 16 * out, -18 * back + 40 * out)
    p["chest"] = rot(-8 * back + 18 * out, -14 * back + 30 * out)
    p["leg_l"] = ("foot", (.05, -.22 * back, 0), 0, 8)
    p["arm_r"] = ("fk", -50 * back + 190 * out - 60 * smooth(t, .6, 1), 14, 18 + 74 * back - 80 * out)
    p["arm_l"] = ("fk", 40 * back - 34 * out, 18, 24)
    return p


def climb(t):
    p = {"hips": (.02 * math.sin(TAU * t), .10, .02), "hips_rot": rot(8), "chest": rot(-2), "neck": rot(-14), "head": rot(-12)}
    for side, s in S.items():
        reach = math.cos(TAU * t) * s
        p["arm_" + side] = ("ik", (.17 * s, -.33, 1.60 + .20 * reach), (1 * s, .4, -.6))
        p["leg_" + side] = ("foot", (.03 * s, -.17, .19 - .17 * reach), 8, 18)
    return p


# The surface of the water is 1.2 m above the feet of a standing swimmer.
def swim(t):
    pull = .5 - .5 * math.cos(TAU * t)
    p = {"hips": (0, .10, .11 + .02 * math.sin(TAU * t)), "hips_rot": rot(76), "spine": rot(-6), "chest": rot(-10), "neck": rot(-26), "head": rot(-30)}
    for side, s in S.items():
        p["arm_" + side] = ("fk", lerp(168, 80, pull), lerp(6, 58, pull), lerp(8, 60, pull))
        kick = max(0, math.sin(TAU * t - .6))
        p["leg_" + side] = ("fk", 34 * kick, 4 + 20 * kick, 8 + 78 * kick, 45)
    return p


def tread_water(t):
    p = {"hips": (0, .04, -.32 + .02 * breathe(t)), "hips_rot": rot(12), "neck": rot(-8)}
    for side, s in S.items():
        p["arm_" + side] = ("fk", 52 + 12 * math.sin(TAU * t), 48 + 14 * s * math.cos(TAU * t), 42)
        p["leg_" + side] = ("fk", 24 + 18 * math.sin(TAU * t + s), 8, 40, 40)
    return p


def fight_stance(p, turn=0.0):
    p.update({"hips": (0, 0, -.07), "hips_rot": rot(6, 22 + turn * .4), "leg_l": ("foot", (.05, -.18, 0), 0, 0), "leg_r": ("foot", (-.05, .20, .02), 14, 40)})
    p["level_head"] = .9
    return p


def punch(t):
    # Lands at the end, when the game deals the damage; the next one starts by pulling back.
    jab = smooth(t, .68, .95) + 1 - smooth(t, 0, .35)
    p = fight_stance({"chest": rot(8 + 6 * jab, -8 + 44 * jab)}, 34 * jab)
    p["arm_r"] = ("ik", tuple(V((-.13, -.24, 1.40)).lerp(V((.02, -.60, 1.48)), jab)), (-1, .2, -.8))
    p["arm_l"] = ("ik", (.12, -.30, 1.44), (1, .2, -1))
    return p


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
    p["chest"] = p.get("chest", rot()) @ rot(6, 0, -3)
    p["neck"] = rot(-3, 0, 8)
    return p


def carry_idle(t): return carrying(idle(t))
def carry_walk(t): return carrying(cycle(t, 1.54, .95, .62, .06, .065, 8, .012, 14, 24))


# --- Guards ---

def guard_idle(t): return with_rifle(idle(t))
def guard_walk(t): return with_rifle(cycle(t, 1.5, 1.0, .62, .065, .035, 2, .011, 10, 20, 4))
def guard_run(t): return with_rifle(cycle(t, 4.0, .68, .38, .20, .075, 12, .026, 20, 60, 6))


# On a log half a metre behind the feet, with the rifle across the knees.
def sit(t):
    p = {"hips": (0, .40, -.45), "hips_rot": rot(4 + .6 * breathe(t)), "spine": rot(12), "chest": rot(10 + breathe(t)), "head": rot(-4 + 3 * math.sin(TAU * t), 14 * math.sin(TAU * t + .6)),
         "leg_l": ("foot", (.07, -.14, 0), 0, 14), "leg_r": ("foot", (-.05, .02, 0), 4, 16)}
    p["weapon"] = ((-.52, -.30, 1.02), (.55, -.36, 1.08), (0, 0, 1))
    p["arm_r"] = ("grip", .36, (-.7, .4, -.8))
    p["arm_l"] = ("grip", .74, (.7, .4, -.8))
    return p


def guard_talk(t):
    p = with_rifle(idle(t))
    p["head"] = rot(4 * math.sin(2 * TAU * t), 4 * math.sin(TAU * t), 4 * math.sin(TAU * t + 1))
    return p


# With the rifle on the back and one hand going to the mouth.
def enjoy(t):
    up = smooth(t, .12, .28) * (1 - smooth(t, .52, .68))
    p = idle(t)
    p["arm_r"] = ("ik", V((-.26, -.20, 1.10)).lerp(V((-.03, -.19, 1.55)), up), (-1, .1, -.8))
    p["head"] = rot(3 - 9 * up, 5 * math.sin(TAU * t))
    p["weapon"] = ((-.30, .16, .62), (-.22, .20, 1.72), (-1, 0, 0))
    return p


def look_around(t):
    p = with_rifle(idle(t), AT_HIP)
    p["hips"] = (0, 0, -.05)
    p["chest"] = rot(5, 12 * math.sin(TAU * t))
    p["head"] = rot(4, 26 * math.sin(TAU * t))
    return p


def aiming(kick):
    p = with_rifle({"hips": (0, .01 + .02 * kick, -.05), "hips_rot": rot(3 - 3 * kick, -28), "spine": rot(2, 4), "chest": rot(4 - 5 * kick, 24),
                    "neck": rot(8, 0, -8), "head": rot(4, 0, -10), "leg_l": ("foot", (.04, -.17, 0), 0, 0), "leg_r": ("foot", (-.07, .19, .01), 8, 45)},
                   tuple(V(v) + V((0, .05 * kick, .015 * kick * i)) for i, v in enumerate(AT_SHOULDER)))
    p["arm_r"] = ("grip", .34, (-1, .2, -.5))
    p["arm_l"] = ("grip", .68, (.35, .1, -1))
    return p


def aim(t): return aiming(.04 * breathe(t))
def shoot(t): return aiming(smooth(t, 0, .06) * (1 - smooth(t, .08, .55)))


def held(t):
    s = math.sin(TAU * t)
    p = {"hips": (.02 * s, .08, -.05), "hips_rot": rot(-9, 5 * s), "spine": rot(-6), "chest": rot(-7, 7 * s), "neck": rot(-10), "head": rot(-14, 10 * s),
         "arm_r": ("ik", (-.05, -.15, 1.50), (-1, -.3, -.6)), "arm_l": ("ik", (.07, -.17, 1.55), (1, -.3, -.6)),
         "leg_l": ("foot", (.05, -.12, .03 + .03 * s), -10, 10), "leg_r": ("foot", (-.05, -.02, .03 - .03 * s), -6, 12)}
    p["weapon"] = ((-.30, .16, .62), (-.22, .20, 1.72), (-1, 0, 0))
    return p


# name: (function, seconds, loops, keys)
EVERYONE = {"idle": (idle, 3.6, True, 8), "die": (die, .9, False, 14), "down": (down, .5, True, 1), "carried": (carried, 1.0, True, 6), "talk": (talk, 2.6, True, 14)}
OPERATIVE = EVERYONE | {
    "walk": (walk, .92, True, 16), "run": (run, .64, True, 16), "crouch_idle": (crouch_idle, 3.0, True, 6), "crouch_walk": (crouch_walk, .95, True, 16),
    "climb": (climb, 1.0, True, 10), "swim": (swim, 1.5, True, 14), "tread_water": (tread_water, 1.8, True, 12), "punch": (punch, .6, False, 14),
    "takedown": (takedown, 1.0, False, 14), "throw": (throw, .6, False, 14), "carry_idle": (carry_idle, 3.0, True, 6), "carry_walk": (carry_walk, .95, True, 16)}
GUARD = EVERYONE | {
    "idle": (guard_idle, 3.6, True, 8), "walk": (guard_walk, 1.0, True, 16), "run": (guard_run, .68, True, 16), "talk": (guard_talk, 2.6, True, 12), "sit": (sit, 4.4, True, 10),
    "look_around": (look_around, 3.0, True, 10), "aim": (aim, 2.0, True, 6), "shoot": (shoot, .6, False, 14), "held": (held, .5, True, 8), "enjoy": (enjoy, 3.2, True, 16)}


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
