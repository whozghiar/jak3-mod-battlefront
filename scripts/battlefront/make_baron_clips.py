#!/usr/bin/env python3
"""
The Baron's clips for the Battlefront mod (rounds 44 and 45): from his Jak Animation Studio creation
(Jak 2's baron-highres model with the Mixamo motions the studio put on it, apply_mocap at 30 keys a
second), keep the animations alone, renamed and in the game's order, in
custom_assets/jak3/models/bf-baron-clips.glb. The file holds the joints' names and their keys, no
mesh, skin, texture nor rest pose of the game: at install, mod_models.py puts the clips on the model
it rips from the player's Jak 2 disc ("clip_file" in custom_assets/jak3/models/models.jsonc). A
translation that never moves (a bone's length) is left out, as are scales of 1: mod_models gives the
joint its rest value.

    python scripts/battlefront/make_baron_clips.py <creation .glb>

Each clip is cut to the part the game plays (an attack from its wind-up to its follow-through), and
a looping clip (idle, run, walk) closed: none of the captures ends on its first pose (the run 34
degrees off at a thigh, two or three keys' worth), so the game's loop jumped there once a cycle (the
author's report, round 45). The gap between the pose a clip would reach one key after its last and
its first pose is spread over the clip, a share a key, and that first pose is added as its last key.

The capture's root goes on `main`: the studio puts the Mixamo hips' travel on the `hips` joint, whose
sibling under `main` is the upper body (`chest`): his legs went up and down under a still torso, and
in his death they folded up under a torso left standing (`move_root`).

His sword in his right hand, his scabbard at his left hip: the model's sword is sheathed (its hilt on
the `sword` joint, its scabbard on `swordA` and `swordB`), and no capture moves it. Each key of each
clip moves the hilt (and the blade mod_models makes on that joint) rigidly into his right fist: the
grip (the hilt's handles) at the middle of the fist, the blade out of the fist on the index finger's
side, the guard turned with the fingers. Only the `sword` joint is keyed: the scabbard keeps its rest
place on him. The studio leaves the fingers at rest: both hands' are closed (`FIST`), each joint
turned toward the palm in its parent's frame, the right one around the grip. His hands stay 0.75 m
apart at least in every capture (his shoulders are broader than the capture's): for the two-handed
slash (`TWO_HANDED`) his left arm reaches the grip below his right fist (`left_on_grip`, an
analytic two-joint arm, its bend kept), coming and going over 0.15 and 0.2 s. In his death the sword
leaves his hand as his arm flies up, spins high and comes down to stand planted in his chest once
he lies still (`DEATH_THROW`, the clip held at its last pose to the end).

Round 46: his run's stride is widened (`STRIDE`, `widen_stride`): each leg joint's turn away from
its mean pose over the cycle, times the factor (his thighs and knees; his ankles half as much), and
his body's bounce with them, so that the game plays the run slower for the same speed (it looked
sped up, the author's report). The ground a clip's feet cover a second at rate 1 is measured from
the planted foot (`ground_per_second`) and printed: the game's BF_BARON_RUN_GROUND. His spin in the
air takes his legs from his jump at its top (`LEGS_FROM`).

Round 63 (the author's wishes): his slash is a fencing thrust, his blade pointing ahead, and his hit
a recoil like Jak's (Jak's own hit-from-front, put on him by the studio, ended on his sword arm
raised overhead and no capture is either move): both are made here (`MADE`), from his idle's first
pose, which they start and end on. The thrust (`thrust_keys`): a wind-up, his sword arm drawn back
and his right shoulder turned back, then a lunge, his body forward and down, his right leg ahead,
his left behind, his left arm back for balance, his chest turned and leaning in, his wrist reaching
ahead (`arm_reach`, the analytic two-joint arm of `left_on_grip`), the blade turned to point ahead
(`AHEAD`) from the wind-up to the recovery (`sword_keys`); then back. The recoil (`recoil_keys`):
his chest and head thrown back, his body down, knees bent, arms flung out and back, then back to his
idle (the game knocks him back meanwhile).

Round 70 (the author's wishes): his plant drives the sword into the ground, blade down, and holds it
there a moment before he stands (`PLANT`, `plant_channels`: the capture swung the blade up past his
head); his coat's side tails no longer fly up in his jump (`COAT_FROM`).

Round 78 (the author's wish): his knockdown, on Mixamo's Falling Back Death and Getting Up, his sword
kept in his right fist. Thrown on his back (`baron-knocked`, cut at 1.7 s, before the capture lies
still as dead); on the ground (`baron-down`), the fall's last pose eased into the get-up's first over
`KNOCK`'s length (`bridge_channels`); back on his feet (`baron-get-up`), the capture put down on the
ground at its end (`stand_at_end`: its first pose lies 1.33 m too high) and eased into his idle's
first pose. His blade lies flat on the ground while he does (`LIE`).

The clips, in the order the game plays them (battlefront-baron.gc BF_BARON_CLIP_*), each from the
studio's animation of that name.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modding"))
from mod_models import Glb, Writer  # noqa: E402

FPS = 30
# game clip name, the studio animation (the Mixamo file at 30 keys a second), the seconds kept
# (start, end; None: to its end), and whether it loops
CLIPS = [
    ("baron-idle", "r45 idle", 0.0, None, True),
    ("baron-run", "r45 run a", 0.0, None, True),            # Run With Sword: the one run straight ahead
    ("baron-walk", "r45 walk a", 0.0, None, True),
    ("baron-jump-hop", "r45 jump a", 0.0, None, False),
    ("baron-sword-attack-4", None, 0.0, None, False),                # round 63: a fencing thrust made here (MADE), it strikes 0.2 s in
    ("baron-sword-attack-spin", "r45 spin", 0.0, 1.5, False),            # great sword high spin attack: a turn and a half, strikes 1.07 s in
    ("baron-block", "r45 block a", 0.0, None, False),
    ("baron-eco-ball-cast", "r45 slash 2", 0.1, 1.1, False),        # great sword slash (2): a diagonal cut, high on his right down to his left, 0.68 s in
    ("baron-hit", None, 0.0, None, False),                  # round 63: a recoil made here (MADE)
    ("baron-death", "r45 death", 0.0, None, False),
    ("baron-turn-180", "r45 turn180 a", 0.0, None, False),   # great sword 180 turn: a reversal, 175 degrees
    ("baron-sword-attack-plant", "r46 jump attack", 0.55, None, False),  # great sword jump attack: sword raised in the air, slammed down 0.65 s in
    ("baron-sword-attack-air-spin", "r45 spin", 0.0, 1.15, False),        # the spin's first full turn, his legs from his jump (LEGS_FROM)
    # round 68 (the author's wishes): Square again and again chains sword strokes, the first a cut
    # across (not a thrust): great sword slash (6) from its backswing to its follow-through, a cut
    # across at chest height from his right to his left; slash (3), a backhand rising from low left;
    # slash (1), a high diagonal down; the thrust (slash) ends the chain
    # (from 0.95 s, the top of its backswing: its shoulders turned 150 degrees away from 0.3 s on,
    # which from 0.7 s showed him facing the camera before the cut)
    ("baron-sword-attack-1", "r45 slash 6", 0.95, 1.75, False),    # strikes 1.2 s in: 0.25 s into the cut
    ("baron-sword-attack-2", "r45 slash 3", 0.5, 1.35, False),     # strikes 0.9 s in: 0.4 s into the cut
    ("baron-sword-attack-3", "r45 slash 1", 0.2, 1.05, False),     # strikes 0.6 s in: 0.4 s into the cut
    # round 68 (the author's wish: his jump stiff in the air, his limbs still): Jak's jump on him
    # (the studio's apply_mocap of the extraction's jakb-jump, jakb-jump-loop, jakb-jump-land): his
    # push off, his loop in the air, his landing
    ("baron-jump", "r68 jump", 0.0, None, False),
    ("baron-jump-air", "r68 jump-loop", 0.0, None, True),
    ("baron-jump-land", "r68 jump-land", 0.0, None, False),
    # round 78 (the author's wish: his knockdown on Mixamo's Falling Back Death and Getting Up): thrown
    # back to the ground, his legs up and down again (cut before the capture lies still, as dead); on
    # the ground, his pose eased into the get-up's first (DOWN); up from his back to his feet, then
    # back to his idle (GET_UP); his sword kept in his right fist throughout
    ("baron-knocked", "r78 fall back", 0.0, 1.7, False),
    ("baron-down", None, 0.0, None, False),
    ("baron-get-up", "r78 get up", 2.4, 5.8, False),
]
# great sword jump attack.fbx goes through Blender first (imported, exported again as it is): the
# studio's FBX loader refuses the Mixamo file ("Unknown property type").

OUT = Path(__file__).resolve().parents[2] / "custom_assets" / "jak3" / "models" / "bf-baron-clips.glb"

# the sheathed sword in the model's rest pose (its mesh, measured): the middle of the hilt's
# handles and the scabbard's tip, which the blade points to
GRIP_REST = np.array([0.79, 2.09, 0.62])
TIP_REST = np.array([0.47, 0.65, -1.36])
# the fists: each finger joint turned toward the palm by these degrees (A at the knuckle)
FINGERS = {"index": (70, 85, 55), "middle": (75, 85, 55), "ring": (75, 85, 55), "pinky": (80, 85, 55),
           "thumb": (20, 35, 30)}
FIST = {side + finger: angles for side in "RL" for finger, angles in FINGERS.items()}
# the clips his left hand grips the sword in too, and where along the grip from the right fist's
# place (GRIP_REST) toward the pommel, in meters
TWO_HANDED = {"baron-sword-attack-4", "baron-eco-ball-cast", "baron-sword-attack-plant"}
LEFT_GRIP = -0.24
# his death: the sword leaves his hand at RELEASE s, lands planted in his chest at LAND s, the clip
# held to END s; its fall's gravity (m/s2), its turns in the air, how deep it stands in him (the
# point of the blade, along it, that sits at his chest joint: the blade ends 2.62 m from the grip)
DEATH_THROW = {"release": 1.35, "land": 2.75, "end": 3.4, "gravity": 20.0, "turns": 2, "depth": 2.2}
# the clips whose stride is widened, and by how much (round 46)
STRIDE = {"baron-run": 1.6}
LEG_JOINTS = {"Lthigh": 1.0, "Lknee": 1.0, "Lankle": 0.5, "Rthigh": 1.0, "Rknee": 1.0, "Rankle": 0.5}
# the clips whose leg joints are held at another clip's pose: (that studio animation, its time)
LEGS_FROM = {"baron-sword-attack-air-spin": ("r45 jump a", 0.3)}
# round 70 (the author's report: his coat rose too much in his jump): the side tails of his coat
# turned up to 175 degrees in Jak's jump put on him (the studio's retarget keys them); in his jump
# clips they are held at his idle's first pose and hang from his hips
COAT_TAILS = {"lctailA", "r_ctailA"}
COAT_FROM = {name: ("r45 idle", 0.0) for name in ("baron-jump", "baron-jump-air", "baron-jump-land")}
# round 63: the clips made here from the idle's first pose (`made_channels`): their length in seconds
MADE = {"baron-sword-attack-4": 0.6, "baron-hit": 0.6}
# the thrust's blade, pointing ahead (the model faces +z), a little down
AHEAD = np.array([0.0, -0.08, 1.0]) / np.linalg.norm([0.0, -0.08, 1.0])
# round 70 (the author's wish: he plants his sword in the ground, and the blast comes as it meets it):
# the plant's capture (great sword jump attack, from 0.55 s) to its blow (`slam`: his fists at their
# lowest, ahead of him), its blade turned from `down_from` to `down_full` to point DOWN (the capture
# swung it up past his head), the pose held `stay` s with the blade in the ground, then back to his
# idle's first pose over `rise` s, the blade back in his fist's line (`plant_channels`)
PLANT = {"slam": 0.67, "down_from": 0.40, "down_full": 0.60, "stay": 0.45, "rise": 0.35}
DOWN = np.array([0.0, -1.0, 0.25]) / np.linalg.norm([0.0, -1.0, 0.25])
# round 78, his knockdown: the get-up's capture lies 1.33 m too high (the studio put its first pose,
# lying, at his standing hips' height), so its `main` is lowered until its last pose stands as his
# idle's first does (`stand_at_end`); his time on the ground eases the knocked clip's last pose into
# the get-up's first over `length` s (`bridge_channels`); the get-up's last pose eases into his idle's
# first over `to_idle` s (`ease_into`)
STAND_AT_END = {"baron-get-up"}
KNOCK = {"length": 1.0, "to_idle": 0.3}
# the sword on the ground while he lies (the get-up's capture holds his fist up, which pointed the blade
# at the sky): its blade turned flat, the way it points at the knocked clip's end laid on the ground,
# over his time on the ground (fully by its end) and the get-up's start (back in his fist's line from
# `lie_until` to `lie_end` s)
LIE = {"lie_until": 0.6, "lie_end": 1.2}


def quat_to_mat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat_to_quat(m):
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def axis_angle(axis, degrees):
    """The rotation matrix of DEGREES about unit AXIS."""
    a = np.radians(degrees)
    x, y, z = axis
    c, s, k = np.cos(a), np.sin(a), 1 - np.cos(a)
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s],
                     [y * x * k + z * s, c + y * y * k, y * z * k - x * s],
                     [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qpow(q, f):
    """Q raised to F: its angle times F about its axis."""
    q = q if q[3] >= 0 else -q
    angle = 2 * np.arccos(min(1.0, q[3]))
    if angle < 1e-6:
        return np.array([0.0, 0.0, 0.0, 1.0])
    axis = q[:3] / np.sin(angle / 2)
    h = angle * f / 2
    return np.concatenate([axis * np.sin(h), [np.cos(h)]])


def frame(direction, up):
    """A rotation whose x axis is DIRECTION and y axis UP made perpendicular to it."""
    x = direction / np.linalg.norm(direction)
    y = up - x * np.dot(up, x)
    y /= np.linalg.norm(y)
    return np.column_stack([x, y, np.cross(x, y)])


class Pose:
    """The creation's skeleton: rest matrices, parents, and world matrices from a clip's keys."""

    def __init__(self, src: Glb):
        self.nodes = src.json["nodes"]
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.index = {n.get("name"): i for i, n in enumerate(self.nodes)}

    def rest(self, i):
        n = self.nodes[i]
        if "matrix" in n:
            return np.array(n["matrix"], dtype=float).reshape(4, 4).T
        m = np.eye(4)
        m[:3, :3] = quat_to_mat(n.get("rotation", [0, 0, 0, 1]))
        m[:3, 3] = n.get("translation", [0, 0, 0])
        return m

    def world(self, keys):
        """KEYS: (node, path) -> value. A function from a node to its world matrix."""
        cache = {}

        def local(i):
            m = self.rest(i)
            if (i, "rotation") in keys:
                m[:3, :3] = quat_to_mat(keys[(i, "rotation")])
            if (i, "translation") in keys:
                m[:3, 3] = keys[(i, "translation")]
            return m

        def get(i):
            if i not in cache:
                cache[i] = get(self.parent[i]) @ local(i) if i in self.parent else local(i)
            return cache[i]
        return get


def cut(times, values, start, end):
    """The keys from START to END (seconds), their times from 0."""
    keep = (times >= start - 1e-4) & (times <= (end if end is not None else 1e9) + 1e-4)
    if keep.sum() < 2:
        keep[:2] = True
    return times[keep] - times[keep][0], values[keep]


def close_loop(times, values, rotation):
    """A loop's keys, closed: the gap between the pose one key after the last (the last step
    repeated) and the first spread over the keys, and the first pose added after the last."""
    if len(values) < 3:
        return times, values
    if rotation:
        values = np.array([v if np.dot(v, values[0]) >= 0 else -v for v in values])
        step = qmul(values[-1], qmul(qinv(values[-2]), values[-1]))
        gap = qmul(qinv(step), values[0])
        n = len(values)
        out = np.array([qmul(v, qpow(gap, k / n)) for k, v in enumerate(values)])
        out = np.vstack([out, values[0]])
    else:
        step = values[-1] + (values[-1] - values[-2])
        gap = values[0] - step
        n = len(values)
        out = np.vstack([values + gap * (np.arange(n)[:, None] / n), values[0]])
    return np.append(times, times[-1] + 1.0 / FPS), out


def fist_rotations(pose: Pose):
    """Each finger joint's local rotation closed into a fist, from the rest pose: about the axis across
    its bone and its palm's normal, expressed in its parent's frame."""
    w = pose.world({})
    palms = {}
    for side in "RL":
        p = {n: w(pose.index[side + n])[:3, 3] for n in ("hand", "indexA", "pinkyA", "middleA")}
        palm = np.cross(p["indexA"] - p["pinkyA"], p["middleA"] - p["hand"])
        palm /= np.linalg.norm(palm)
        # the palm's side: the one the rest pose's fingers already bend toward
        mid = [w(pose.index[f"{side}middle{c}"])[:3, 3] for c in "ABC"]
        bend = (mid[2] - mid[1]) - (mid[1] - mid[0])
        palms[side] = palm if np.dot(bend, palm) >= 0 else -palm
    out = {}
    for finger, angles in FIST.items():
        palm = palms[finger[0]]
        for k, c in enumerate("ABC"):
            name = f"{finger}{c}"
            i = pose.index[name]
            child = f"{finger}{'ABC'[k + 1]}" if k < 2 else None
            head = w(i)[:3, 3]
            tail = w(pose.index[child])[:3, 3] if child else head + (head - w(pose.index[f"{finger}{'ABC'[k - 1]}"])[:3, 3])
            bone = (tail - head) / np.linalg.norm(tail - head)
            axis = np.cross(bone, palm)
            axis /= np.linalg.norm(axis)
            parent_rot = w(pose.parent[i])[:3, :3]
            parent_rot = parent_rot / np.linalg.norm(parent_rot, axis=0)
            local_axis = parent_rot.T @ axis
            rest_local = pose.rest(i)[:3, :3]
            rest_local = rest_local / np.linalg.norm(rest_local, axis=0)
            out[name] = mat_to_quat(axis_angle(local_axis, angles[k]) @ rest_local)
    return out


GROUP_REST = frame(TIP_REST - GRIP_REST, np.array([0.0, 1.0, 0.0]))
BLADE_REST = (TIP_REST - GRIP_REST) / np.linalg.norm(TIP_REST - GRIP_REST)


def fist_center(pose: Pose, w, side):
    names = [f"{side}hand", f"{side}indexA", f"{side}middleA", f"{side}ringA", f"{side}pinkyA"]
    return np.mean([w(pose.index[n])[:3, 3] for n in names], axis=0)


def hand_move(pose: Pose, w):
    """The rigid move that puts the sheathed sword (rest) into the right fist of the world W."""
    pos = {n: w(pose.index[n])[:3, 3] for n in ("Rhand", "RindexA", "RmiddleA", "RpinkyA")}
    hand = frame(pos["RindexA"] - pos["RpinkyA"], pos["RmiddleA"] - pos["Rhand"])
    rot = hand @ GROUP_REST.T
    move = np.eye(4)
    move[:3, :3] = rot
    move[:3, 3] = fist_center(pose, w, "R") - rot @ GRIP_REST
    return move


def slerp(q0, q1, f):
    if np.dot(q0, q1) < 0:
        q1 = -q1
    return qmul(q0, qpow(qmul(qinv(q0), q1), f))


def death_move(pose: Pose, keys_at, t, end_t):
    """The sword's move at T of his death (`DEATH_THROW`): in his fist until the release, then
    thrown: a fall under the throw's gravity, turning, to stand planted, blade down, its point in his
    chest as he lies at END_T."""
    d = DEATH_THROW
    if t <= d["release"]:
        return hand_move(pose, pose.world(keys_at(t)))
    start = hand_move(pose, pose.world(keys_at(d["release"])))
    last = pose.world(keys_at(end_t))
    chest = last(pose.index["chest"])[:3, 3]
    down = np.array([0.0, -1.0, 0.0])
    r1 = frame(down, np.array([0.0, 0.0, 1.0])) @ GROUP_REST.T
    g1 = chest - d["depth"] * down
    g0 = start[:3, :3] @ GRIP_REST + start[:3, 3]
    span = d["land"] - d["release"]
    f = min(1.0, (t - d["release"]) / span)
    gravity = np.array([0.0, -d["gravity"], 0.0])
    v0 = (g1 - g0 - 0.5 * gravity * span * span) / span
    tt = f * span
    grip = g0 + v0 * tt + 0.5 * gravity * tt * tt
    across = np.array([v0[0], 0.0, v0[2]])
    axis = np.cross(across, np.array([0.0, 1.0, 0.0])) if np.linalg.norm(across) > 1e-3 else np.array([1.0, 0.0, 0.0])
    axis /= np.linalg.norm(axis)
    q = slerp(mat_to_quat(start[:3, :3]), mat_to_quat(r1), f)
    rot = axis_angle(axis, 360.0 * d["turns"] * f) @ quat_to_mat(q)
    move = np.eye(4)
    move[:3, :3] = rot
    move[:3, 3] = grip - rot @ GRIP_REST
    return move


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    """0 before A, 1 after B, eased between (seconds)."""
    return smooth((t - a) / (b - a)) if b > a else float(t >= b)


def thrust_weights(t):
    """The thrust at T (seconds): (wind-up, lunge, blade ahead), each 0 to 1."""
    wind = ramp(t, 0.0, 0.12) * (1.0 - ramp(t, 0.12, 0.2))
    lunge = ramp(t, 0.12, 0.22) * (1.0 - ramp(t, 0.32, 0.6))
    blade = ramp(t, 0.0, 0.12) * (1.0 - ramp(t, 0.4, 0.6))
    return wind, lunge, blade


def recoil_weight(t):
    """The recoil at T (seconds): fast out (0.08 s), held, back over 0.16 to 0.6 s."""
    return ramp(t, 0.0, 0.08) * (1.0 - ramp(t, 0.16, 0.6))


def world_turn(pose: Pose, keys, name, rot):
    """Joint NAME turned by ROT (a world rotation about its own place) in KEYS (its children with it)."""
    w = pose.world(keys)
    i = pose.index[name]
    parent = unit_rot(w(pose.parent[i]))
    keys[(i, "rotation")] = mat_to_quat(parent.T @ rot @ unit_rot(w(i)))


def arm_reach(pose: Pose, keys, side, target):
    """Side SIDE's arm (shoulder, elbow) turned in its bend's plane so its wrist reaches TARGET (world),
    as far as it reaches (`left_on_grip`'s two-joint arm)."""
    sh, el, wr = pose.index[side + "shoulder"], pose.index[side + "elbow"], pose.index[side + "hand"]
    w = pose.world(keys)
    s_pos, e_pos, w_pos = w(sh)[:3, 3], w(el)[:3, 3], w(wr)[:3, 3]
    a, b = np.linalg.norm(e_pos - s_pos), np.linalg.norm(w_pos - e_pos)
    reach = target - s_pos
    d = min(max(np.linalg.norm(reach), abs(a - b) + 1e-3), a + b - 1e-3)
    u = reach / np.linalg.norm(reach)
    pole = (e_pos - s_pos) - u * np.dot(e_pos - s_pos, u)
    pole = pole / np.linalg.norm(pole) if np.linalg.norm(pole) > 1e-6 else np.cross(u, [0.0, 1.0, 0.0])
    cos_a = (a * a + d * d - b * b) / (2 * a * d)
    new_e = s_pos + u * a * cos_a + pole * a * np.sqrt(max(0.0, 1 - cos_a * cos_a))
    r1 = turn_between(e_pos - s_pos, new_e - s_pos)
    w1 = s_pos + r1 @ (w_pos - s_pos)
    r2 = turn_between(w1 - new_e, s_pos + u * d - new_e)
    sh_w = r1 @ unit_rot(w(sh))
    el_w = r2 @ r1 @ unit_rot(w(el))
    keys[(sh, "rotation")] = mat_to_quat(unit_rot(w(pose.parent[sh])).T @ sh_w)
    keys[(el, "rotation")] = mat_to_quat(sh_w.T @ el_w)


def move_main(pose: Pose, keys, base, offset):
    """`main` moved by OFFSET (world) from its place BASE."""
    i = pose.index["main"]
    parent = unit_rot(pose.world(keys)(pose.parent[i]))
    keys[(i, "translation")] = base + parent.T @ offset


X = np.array([1.0, 0.0, 0.0])
Y = np.array([0.0, 1.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])


def thrust_keys(pose: Pose, base, t):
    """The thrust's keys at T (see the docstring at the top), from the idle's first pose BASE."""
    keys = dict(base)
    wind, lunge, _ = thrust_weights(t)
    main_base = base[(pose.index["main"], "translation")]
    w0 = pose.world(base)
    wrist0 = w0(pose.index["Rhand"])[:3, 3]
    move_main(pose, keys, main_base, np.array([0.0, -0.08 * wind - 0.22 * lunge, -0.1 * wind + 0.45 * lunge]))
    # his chest: the right shoulder back, then forward and leaning in
    world_turn(pose, keys, "chest", axis_angle(X, 10.0 * lunge) @ axis_angle(Y, -20.0 * wind + 25.0 * lunge))
    # his legs: the right ahead, knee bent over the foot; the left behind
    world_turn(pose, keys, "Rthigh", axis_angle(X, -35.0 * lunge))
    world_turn(pose, keys, "Rknee", axis_angle(X, 40.0 * lunge))
    world_turn(pose, keys, "Lthigh", axis_angle(X, 25.0 * lunge))
    world_turn(pose, keys, "Lknee", axis_angle(X, 10.0 * lunge))
    # his free arm back and up
    world_turn(pose, keys, "Lshoulder", axis_angle(X, 45.0 * lunge))
    # his sword arm: drawn back by his hip, then reaching ahead
    s_pos = pose.world(keys)(pose.index["Rshoulder"])[:3, 3]
    back = s_pos + np.array([0.15, -0.55, -0.35])
    ahead = s_pos + np.array([0.25, -0.15, 1.30])
    target = wrist0 + wind * (back - wrist0)
    target = target + lunge * (ahead - target)
    arm_reach(pose, keys, "R", target)
    return keys


def recoil_keys(pose: Pose, base, t):
    """The recoil's keys at T (see the docstring at the top), from the idle's first pose BASE."""
    keys = dict(base)
    h = recoil_weight(t)
    main_base = base[(pose.index["main"], "translation")]
    # his body down and a little back (the game knocks him back, battlefront-baron.gc BF_BARON_KNOCK)
    move_main(pose, keys, main_base, np.array([0.0, -0.18 * h, -0.15 * h]))
    world_turn(pose, keys, "chest", axis_angle(X, -35.0 * h))
    world_turn(pose, keys, "neck", axis_angle(X, -20.0 * h))
    world_turn(pose, keys, "Rshoulder", axis_angle(Z, -50.0 * h) @ axis_angle(X, -20.0 * h))
    world_turn(pose, keys, "Lshoulder", axis_angle(Z, 50.0 * h) @ axis_angle(X, -20.0 * h))
    for side in "RL":
        world_turn(pose, keys, side + "thigh", axis_angle(X, -18.0 * h))
        world_turn(pose, keys, side + "knee", axis_angle(X, 32.0 * h))
    return keys


def made_channels(pose: Pose, src: Glb, game: str):
    """The channels of a clip made here (`MADE`): from the idle's first key (its root on `main`,
    `move_root`), the thrust's or the recoil's keys at 30 a second, every joint they turn keyed."""
    idle = [a for a in src.json["animations"] if a.get("name") == "r45 idle"][0]
    first = {}
    for c in idle["channels"]:
        smp = idle["samplers"][c["sampler"]]
        first[(c["target"]["node"], c["target"]["path"])] = (np.array([0.0]), src.accessor(smp["output"]).astype(float)[:1])
    move_root(pose, first)
    base = {key: values[0] for key, (_, values) in first.items()}
    for name in ("main",):
        key = (pose.index[name], "translation")
        if key not in base:
            base[key] = pose.rest(pose.index[name])[:3, 3]
    times = np.arange(0.0, MADE[game] + 1e-6, 1.0 / FPS)
    make = thrust_keys if game == "baron-sword-attack-4" else recoil_keys
    frames = [make(pose, base, t) for t in times]
    channels = {}
    for key in set().union(*frames):
        values = np.array([f.get(key, base.get(key)) for f in frames], dtype=float)
        channels[key] = (times, values)
    return channels


def thrust_move(pose: Pose, w, f, toward=AHEAD):
    """The sword's move in the thrust: in his right fist (`hand_move`), its blade turned F of the way
    from where the fist points it to AHEAD (or TOWARD: the plant's DOWN)."""
    hand = hand_move(pose, w)
    rot = hand[:3, :3]
    blade = rot @ BLADE_REST
    want = blade + f * (toward - blade)
    want /= np.linalg.norm(want)
    up = rot @ GROUP_REST[:, 1]
    new = frame(want, up) @ GROUP_REST.T
    move = np.eye(4)
    move[:3, :3] = new
    move[:3, 3] = fist_center(pose, w, "R") - new @ GRIP_REST
    return move


def plant_weight(t):
    """How far the plant's blade is turned to DOWN at T (0 to 1, smoothed): from `down_from` to
    `down_full`, held through `stay`, back over `rise`."""
    slam, stay, rise = PLANT["slam"], PLANT["stay"], PLANT["rise"]
    if t < PLANT["down_from"]:
        f = 0.0
    elif t < PLANT["down_full"]:
        f = (t - PLANT["down_from"]) / (PLANT["down_full"] - PLANT["down_from"])
    elif t <= slam + stay:
        f = 1.0
    else:
        f = max(0.0, 1.0 - (t - slam - stay) / rise)
    return f * f * (3 - 2 * f)


def sample(times, values, t, rotation):
    """The value of a channel (TIMES, VALUES) at T: its keys interpolated (slerp for a ROTATION),
    held before the first and after the last."""
    if t <= times[0]:
        return values[0]
    if t >= times[-1]:
        return values[-1]
    k = int(np.searchsorted(times, t, side="right") - 1)
    f = (t - times[k]) / (times[k + 1] - times[k])
    if rotation:
        return slerp(values[k], values[k + 1], f)
    return values[k] + f * (values[k + 1] - values[k])


def idle_first(pose: Pose, src: Glb):
    """Every channel's value at the idle's first key, its root on `main` (`move_root`)."""
    idle = [a for a in src.json["animations"] if a.get("name") == "r45 idle"][0]
    first = {}
    for c in idle["channels"]:
        smp = idle["samplers"][c["sampler"]]
        first[(c["target"]["node"], c["target"]["path"])] = (np.array([0.0]), src.accessor(smp["output"]).astype(float)[:1])
    move_root(pose, first)
    return {key: values[0] for key, (_, values) in first.items()}


def studio_channels(pose: Pose, src: Glb, studio, start, end, loop=False):
    """The studio animation STUDIO's channels from START to END s (`cut`; closed if LOOP,
    `close_loop`), its root on `main` (`move_root`): (node, path) -> (times, values)."""
    anim = [a for a in src.json["animations"] if a.get("name") == studio][0]
    channels = {}
    for c in anim["channels"]:
        s = anim["samplers"][c["sampler"]]
        nd, path = c["target"]["node"], c["target"]["path"]
        times, values = cut(src.accessor(s["input"])[:, 0], src.accessor(s["output"]).astype(float), start, end)
        if loop:
            times, values = close_loop(times, values, path == "rotation")
        channels[(nd, path)] = (times, values)
    move_root(pose, channels)
    return channels


def main_up(pose: Pose):
    """The world's up in `main`'s parent frame."""
    return unit_rot(pose.world({})(pose.parent[pose.index["main"]])).T @ Y


def facing(pose: Pose, keys):
    """The way the body of pose KEYS faces, in degrees about the world's up (0: +z), from its thighs."""
    w = pose.world(keys)
    across = w(pose.index["Lthigh"])[:3, 3] - w(pose.index["Rthigh"])[:3, 3]
    ahead = np.cross(across, Y)
    return float(np.degrees(np.arctan2(ahead[0], ahead[2])))


def stand_at_end(pose: Pose, src: Glb, channels):
    """CHANNELS' `main` lowered over the whole clip by how much higher its last pose's hips are than
    the idle's first pose's, and the whole clip turned about the up axis until its last pose faces
    the way the idle's does (`STAND_AT_END`: the get-up's capture ends 85 degrees round). Returns the
    drop in meters and the turn in degrees."""
    def hips_y(keys):
        return pose.world(keys)(pose.index["hips"])[1, 3]
    idle = idle_first(pose, src)
    up = main_up(pose)
    last = {k: vs[-1] for k, (_, vs) in channels.items()}
    drop = hips_y(last) - hips_y(idle)
    turn = (facing(pose, idle) - facing(pose, last) + 180.0) % 360.0 - 180.0
    spin = axis_angle(up, turn)
    i = pose.index["main"]
    times, v = channels[(i, "translation")]
    channels[(i, "translation")] = (times, (spin @ (v - drop * up).T).T)
    rest_q = mat_to_quat(unit_rot(pose.rest(i)))
    times, q = channels.get((i, "rotation"), (times[[0, -1]], np.array([rest_q, rest_q])))
    turn_q = mat_to_quat(spin)
    channels[(i, "rotation")] = (times, np.array([qmul(turn_q, v) for v in q]))
    return drop, turn


def rest_value(pose: Pose, key):
    """Channel KEY's value in the rest pose (a joint's local rotation, translation or scale)."""
    i, path = key
    if path == "rotation":
        return mat_to_quat(unit_rot(pose.rest(i)))
    if path == "translation":
        return pose.rest(i)[:3, 3]
    return np.ones(3)


def bridge_channels(pose: Pose, a, b, length):
    """Channels easing from pose A to pose B ((node, path) -> value; a channel missing from one at its
    rest value) over LENGTH s, 30 keys a second (`KNOCK`: his time on the ground)."""
    times = np.arange(0.0, length + 1e-6, 1.0 / FPS)
    out = {}
    for key in set(a) | set(b):
        va = a[key] if key in a else rest_value(pose, key)
        vb = b[key] if key in b else rest_value(pose, key)
        fs = [smooth(t / length) for t in times]
        vals = [slerp(va, vb, f) if key[1] == "rotation" else va + f * (vb - va) for f in fs]
        out[key] = (times, np.array(vals, dtype=float))
    return out


def ease_into(pose: Pose, channels, target, length):
    """Keys added after CHANNELS' end easing every channel from its last value to TARGET's ((node,
    path) -> value, else its rest value) over LENGTH s, 30 keys a second (`KNOCK`: the get-up's end
    into his idle)."""
    end = max(ts[-1] for ts, _ in channels.values())
    steps = int(round(length * FPS))
    for key, (times, values) in list(channels.items()):
        last = values[-1]
        goal = target[key] if key in target else rest_value(pose, key)
        add_t = [end + k / FPS for k in range(1, steps + 1)]
        add_v = [slerp(last, goal, smooth(k / steps)) if key[1] == "rotation" else last + smooth(k / steps) * (goal - last)
                 for k in range(1, steps + 1)]
        channels[key] = (np.append(times, add_t), np.vstack([values, add_v]))


def plant_channels(pose: Pose, src: Glb, channels):
    """The plant's channels (`PLANT`): the capture to its blow, that pose held while the sword stands
    in the ground, then back to the idle's first pose, every channel at 30 keys a second."""
    slam, stay, rise = PLANT["slam"], PLANT["stay"], PLANT["rise"]
    base = idle_first(pose, src)
    times = np.arange(0.0, slam + stay + rise + 1e-6, 1.0 / FPS)
    out = {}
    for key, (ts, vs) in channels.items():
        rot = key[1] == "rotation"
        at_slam = sample(ts, vs, slam, rot)
        rest = base.get(key, at_slam)
        values = []
        for t in times:
            if t <= slam:
                values.append(sample(ts, vs, t, rot))
            elif t <= slam + stay:
                values.append(at_slam)
            else:
                f = min(1.0, (t - slam - stay) / rise)
                f = f * f * (3 - 2 * f)
                values.append(slerp(at_slam, rest, f) if rot else at_slam + f * (rest - at_slam))
        out[key] = (times, np.array(values, dtype=float))
    return out


def lie_weight(game, t, length):
    """How far the blade is laid flat (`LIE`) at T of clip GAME (LENGTH s long), 0 to 1, smoothed."""
    if game == "baron-down":
        return smooth(t / length)
    return 1.0 - ramp(t, LIE["lie_until"], LIE["lie_end"])


def sword_keys(pose: Pose, keys_at, times, death=False, thrust=False, plant=False, lie=None):
    """The `sword` joint's local translations and rotations at TIMES, the hilt moved into the right
    fist (see the docstring at the top), or with DEATH thrown and planted (`death_move`), or with
    THRUST its blade pointing ahead (`thrust_move`), or with PLANT pointing down into the ground
    (`plant_weight`), or with LIE (a clip name and the flat direction) laid on the ground
    (`lie_weight`). KEYS_AT: a time -> that time's keys."""
    rest_world = pose.world({})
    trans, rots = [], []
    i = pose.index["sword"]
    for t in times:
        w = pose.world(keys_at(t))
        if death:
            move = death_move(pose, keys_at, t, times[-1])
        elif thrust:
            move = thrust_move(pose, w, thrust_weights(t)[2])
        elif plant:
            move = thrust_move(pose, w, plant_weight(t), DOWN)
        elif lie:
            move = thrust_move(pose, w, lie_weight(lie[0], t, times[-1]), lie[1])
        else:
            move = hand_move(pose, w)
        local = np.linalg.inv(w(pose.parent[i])) @ (move @ rest_world(i))
        trans.append(local[:3, 3])
        rots.append(mat_to_quat(local[:3, :3]))
    return np.array(trans), np.array(rots)


def unit_rot(m):
    r = m[:3, :3]
    return r / np.linalg.norm(r, axis=0)


def turn_between(a, b):
    """The rotation matrix turning direction A onto direction B."""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    axis = np.cross(a, b)
    sin = np.linalg.norm(axis)
    if sin < 1e-8:
        return np.eye(3)
    return axis_angle(axis / sin, np.degrees(np.arctan2(sin, np.dot(a, b))))


def left_on_grip(pose: Pose, channels, keys_at, times):
    """The two-handed grip: his left wrist moved, at each of TIMES, so that his left fist sits on the
    sword's grip LEFT_GRIP m from his right fist toward the pommel, coming in over the first 0.15 s and
    letting go over the last 0.2 s; his upper arm and forearm turned in the plane of their bend (an
    analytic two-joint arm), his hand with his forearm. Writes the `Lshoulder` and `Lelbow` rotation
    channels."""
    sh, el, wr = pose.index["Lshoulder"], pose.index["Lelbow"], pose.index["Lhand"]
    end = times[-1]
    q_sh, q_el = [], []
    for t in times:
        w = pose.world(keys_at(t))
        move = hand_move(pose, w)
        on_grip = move[:3, :3] @ (GRIP_REST + LEFT_GRIP * BLADE_REST) + move[:3, 3]
        s_pos, e_pos, w_pos = w(sh)[:3, 3], w(el)[:3, 3], w(wr)[:3, 3]
        target = on_grip - (fist_center(pose, w, "L") - w_pos)
        weight = min(1.0, t / 0.15, max(0.0, (end - t) / 0.2))
        weight = weight * weight * (3 - 2 * weight)
        target = w_pos + weight * (target - w_pos)
        a, b = np.linalg.norm(e_pos - s_pos), np.linalg.norm(w_pos - e_pos)
        reach = target - s_pos
        d = min(max(np.linalg.norm(reach), abs(a - b) + 1e-3), a + b - 1e-3)
        u = reach / np.linalg.norm(reach)
        pole = (e_pos - s_pos) - u * np.dot(e_pos - s_pos, u)
        pole = pole / np.linalg.norm(pole) if np.linalg.norm(pole) > 1e-6 else np.cross(u, [0.0, 1.0, 0.0])
        cos_a = (a * a + d * d - b * b) / (2 * a * d)
        new_e = s_pos + u * a * cos_a + pole * a * np.sqrt(max(0.0, 1 - cos_a * cos_a))
        r1 = turn_between(e_pos - s_pos, new_e - s_pos)
        w1 = s_pos + r1 @ (w_pos - s_pos)
        r2 = turn_between(w1 - new_e, s_pos + u * d - new_e)
        sh_w = r1 @ unit_rot(w(sh))
        el_w = r2 @ r1 @ unit_rot(w(el))
        q_sh.append(mat_to_quat(unit_rot(w(pose.parent[sh])).T @ sh_w))
        q_el.append(mat_to_quat(sh_w.T @ el_w))
    channels[(sh, "rotation")] = (np.array(times), np.array(q_sh))
    channels[(el, "rotation")] = (np.array(times), np.array(q_el))


def move_root(pose: Pose, channels):
    """The capture's travel of the hips onto `main`, the hips at their rest place on it: the whole body
    follows (see the docstring at the top)."""
    hips, main = pose.index["hips"], pose.index["main"]
    if (hips, "translation") not in channels:
        return
    times, values = channels.pop((hips, "translation"))
    rest_h = pose.rest(hips)[:3, 3]
    rest_m = pose.rest(main)
    moved = rest_m[:3, 3] + (unit_rot(rest_m) @ (values - rest_h).T).T
    channels[(main, "translation")] = (times, moved)


def widen_stride(pose: Pose, channels, k):
    """The run's stride K times as wide: each joint of LEG_JOINTS turned away from its mean pose over
    the clip K times as far (an ankle 1 + (K - 1) / 2), and `main`'s height away from its mean as
    well (the body's bounce). A closed loop stays closed: its first and last keys move alike."""
    for name, share in LEG_JOINTS.items():
        key = (pose.index[name], "rotation")
        if key not in channels:
            continue
        times, q = channels[key]
        q = np.array([v if np.dot(v, q[0]) >= 0 else -v for v in q])
        mean = q.mean(0)
        mean /= np.linalg.norm(mean)
        f = 1.0 + (k - 1.0) * share
        channels[key] = (times, np.array([qmul(mean, qpow(qmul(qinv(mean), v), f)) for v in q]))
    key = (pose.index["main"], "translation")
    if key in channels:
        times, v = channels[key]
        # the world's up in main's parent frame
        up = unit_rot(pose.world({})(pose.parent[pose.index["main"]])).T @ np.array([0.0, 1.0, 0.0])
        h = v @ up
        channels[key] = (times, v + np.outer((h - h.mean()) * (k - 1.0), up))


def hold_legs(pose: Pose, channels, src: Glb, studio: str, at: float, joints=LEG_JOINTS):
    """The leg joints (LEG_JOINTS, or JOINTS) held, over the whole clip, at their pose AT s into the
    studio's animation STUDIO."""
    anim = [a for a in src.json["animations"] if a.get("name") == studio][0]
    for c in anim["channels"]:
        nd, path = c["target"]["node"], c["target"]["path"]
        if path != "rotation" or src.json["nodes"][nd].get("name") not in joints:
            continue
        s = anim["samplers"][c["sampler"]]
        times, values = src.accessor(s["input"])[:, 0], src.accessor(s["output"]).astype(float)
        k = max(0, min(int(np.searchsorted(times, at + 1e-6, side="right") - 1), len(values) - 1))
        span = max((ts for ts, _ in channels.values()), key=len)
        channels[(nd, path)] = (np.array([0.0, float(span[-1])]), np.array([values[k], values[k]]))


def ground_per_second(pose: Pose, keys_at, times):
    """The ground a looping clip's feet cover a second at rate 1: the speed at which the lower foot
    goes back under the body while it is down (its ankle within 5 cm of its lowest), the median of
    those frames."""
    speeds = []
    feet = [pose.index["Lankle"], pose.index["Rankle"]]
    pos = []
    for t in times:
        w = pose.world(keys_at(t))
        hips = w(pose.index["hips"])[:3, 3]
        pos.append([w(f)[:3, 3] - np.array([hips[0], 0.0, hips[2]]) for f in feet])
    pos = np.array(pos)
    for f in range(2):
        y = pos[:, f, 1]
        low = y.min() + 0.05
        for i in range(len(times) - 1):
            if y[i] < low and y[i + 1] < low:
                d = pos[i + 1, f] - pos[i, f]
                speeds.append(np.hypot(d[0], d[2]) / (times[i + 1] - times[i]))
    return float(np.median(speeds)) if speeds else 0.0


def main() -> int:
    src = Glb(Path(sys.argv[1]))
    pose = Pose(src)
    nodes = src.json["nodes"]
    by_name = {a.get("name"): a for a in src.json.get("animations", [])}
    missing = [studio for _, studio, *_ in CLIPS if studio is not None and studio not in by_name]
    if missing:
        sys.exit(f"{src.path}: no animation {missing}; it has {sorted(by_name)}")
    fist = fist_rotations(pose)
    out = Writer()
    node_ids: dict[str, int] = {}

    def node(name: str) -> int:
        if name not in node_ids:
            out.json["nodes"].append({"name": name})
            node_ids[name] = len(out.json["nodes"]) - 1
        return node_ids[name]

    spec = {game: (studio, start, end) for game, studio, start, end, _ in CLIPS}

    def knock_clip(game):
        """The knocked or get-up clip's channels (round 78), the get-up stood at its end."""
        channels = studio_channels(pose, src, *spec[game])
        if game in STAND_AT_END:
            drop, turn = stand_at_end(pose, src, channels)
            print(f"  {game}: lowered {drop:.2f} m, turned {turn:.0f} degrees")
        return channels

    # the blade laid flat on the ground (`LIE`): where it points at the knocked clip's end, made level
    knocked = knock_clip("baron-knocked")
    blade = hand_move(pose, pose.world({k: vs[-1] for k, (_, vs) in knocked.items()}))[:3, :3] @ BLADE_REST
    flat = np.array([blade[0], -0.05, blade[2]]) / np.linalg.norm([blade[0], -0.05, blade[2]])

    for game, studio, start, end, loop in CLIPS:
        channels = {}   # (node, path) -> (times, values), cut and closed
        if game == "baron-down":
            channels = bridge_channels(pose, {k: vs[-1] for k, (_, vs) in knock_clip("baron-knocked").items()},
                                       {k: vs[0] for k, (_, vs) in knock_clip("baron-get-up").items()}, KNOCK["length"])
        elif studio is None:
            channels = made_channels(pose, src, game)
        elif game in STAND_AT_END:
            channels = knock_clip(game)
            ease_into(pose, channels, idle_first(pose, src), KNOCK["to_idle"])
        else:
            channels = studio_channels(pose, src, studio, start, end, loop)
        if game in LEGS_FROM:
            hold_legs(pose, channels, src, *LEGS_FROM[game])
        if game in COAT_FROM:
            hold_legs(pose, channels, src, *COAT_FROM[game], joints=COAT_TAILS)
        if game == "baron-sword-attack-plant":
            channels = plant_channels(pose, src, channels)
        death = game == "baron-death"
        if death:
            # held at its last pose to the end of the sword's fall
            for key, (times, values) in list(channels.items()):
                channels[key] = (np.append(times, DEATH_THROW["end"]), np.vstack([values, values[-1]]))

        def keys_at(t, channels=channels):
            out_keys = {}
            for key, (times, values) in channels.items():
                k = max(0, min(int(np.searchsorted(times, t + 1e-6, side="right") - 1), len(values) - 1))
                out_keys[key] = values[k]
            return out_keys

        all_times = max((ts for ts, _ in channels.values()), key=len)
        if death:
            all_times = np.arange(0.0, DEATH_THROW["end"] + 1e-6, 1.0 / FPS)
        if game in TWO_HANDED:
            left_on_grip(pose, channels, keys_at, all_times)
        if loop:
            before = ground_per_second(pose, keys_at, all_times)
            if game in STRIDE:
                widen_stride(pose, channels, STRIDE[game])
            after = ground_per_second(pose, keys_at, all_times)
            print(f"  {game}: its feet cover {before:.2f} m a second at rate 1" +
                  (f", {after:.2f} widened x{STRIDE[game]}" if game in STRIDE else ""))
        samplers, chans = [], []

        def add(name, path, times, values, kind):
            t_acc = out.accessor(np.asarray(times, np.float32).reshape(-1, 1), "SCALAR", 5126, minmax=True)
            samplers.append({"input": t_acc, "output": out.accessor(np.asarray(values, np.float32), kind, 5126),
                             "interpolation": "LINEAR"})
            chans.append({"sampler": len(samplers) - 1, "target": {"node": node(name), "path": path}})

        for (nd, path), (times, values) in channels.items():
            name = nodes[nd]["name"]
            if name in ("sword", "swordA") or name in fist:
                continue
            if path == "translation" and name != "main" and float(np.abs(values - values[0]).max()) < 1e-4:
                continue
            if path == "scale" and float(np.abs(values - 1.0).max()) < 1e-4:
                continue
            kind = "VEC4" if path == "rotation" else "VEC3"
            add(name, path, times, values, kind)
        trans, rots = sword_keys(pose, keys_at, all_times, death, game == "baron-sword-attack-4",
                                 game == "baron-sword-attack-plant",
                                 (game, flat) if game in ("baron-down", "baron-get-up") else None)
        add("sword", "translation", all_times, trans, "VEC3")
        add("sword", "rotation", all_times, rots, "VEC4")
        span = [0.0, float(all_times[-1])]
        for name, q in fist.items():
            add(name, "rotation", span, [q, q], "VEC4")
        out.json["animations"].append({"name": game, "samplers": samplers, "channels": chans})
        print(f"  {game:10s} {studio or 'made here':24s} {all_times[-1]:.2f} s, {len(all_times)} keys{' (loop)' if loop else ''}")
    out.json["scenes"][0]["nodes"] = list(range(len(out.json["nodes"])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(out.save_bytes())
    print(f"{OUT}: {len(CLIPS)} clips, {len(out.json['nodes'])} joints, {OUT.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
