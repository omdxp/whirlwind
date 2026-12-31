# Retargets 100STYLE motion capture onto an MPFB game-engine rig: a looping
# in-place walk and an idle, baked as actions and pushed to NLA tracks.
import bpy, math
from mathutils import Matrix, Vector, Quaternion

MAP = {
    "pelvis": "Hips",
    "spine_01": "Chest",
    "spine_02": "Chest2",
    "spine_03": "Chest4",
    "neck_01": "Neck",
    "head": "Head",
    "clavicle_l": "LeftCollar",
    "upperarm_l": "LeftShoulder",
    "lowerarm_l": "LeftElbow",
    "hand_l": "LeftWrist",
    "clavicle_r": "RightCollar",
    "upperarm_r": "RightShoulder",
    "lowerarm_r": "RightElbow",
    "hand_r": "RightWrist",
    "thigh_l": "LeftHip",
    "calf_l": "LeftKnee",
    "foot_l": "LeftAnkle",
    "ball_l": "LeftToe",
    "thigh_r": "RightHip",
    "calf_r": "RightKnee",
    "foot_r": "RightAnkle",
    "ball_r": "RightToe",
}

SIGNATURE = ["LeftHip", "LeftKnee", "LeftAnkle", "RightHip", "RightKnee", "RightAnkle",
             "LeftShoulder", "RightShoulder", "LeftElbow", "RightElbow", "Chest"]


def import_bvh(path):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_anim.bvh(filepath=path, global_scale=0.01, frame_start=1, use_fps_scale=False,
                            rotate_mode="NATIVE", update_scene_fps=False, update_scene_duration=False)
    src = bpy.context.selected_objects[0]
    act = src.animation_data.action
    first, last = [int(v) for v in act.frame_range]
    return src, first, last


def sample(src, frames):
    """World matrices of every source bone at each frame."""
    scene = bpy.context.scene
    out = []
    for f in frames:
        scene.frame_set(f)
        out.append({pb.name: src.matrix_world @ pb.matrix for pb in src.pose.bones})
    return out


def local_quats(src, frames):
    scene = bpy.context.scene
    out = []
    for f in frames:
        scene.frame_set(f)
        out.append({n: src.pose.bones[n].matrix_basis.to_quaternion() for n in SIGNATURE})
    return out


def pose_distance(a, b):
    d = 0.0
    for n in SIGNATURE:
        d += 1.0 - abs(a[n].dot(b[n]))
    return d


def find_walk_cycle(src, first, last):
    """A stretch of steady straight walking, and within it a cycle whose
    last pose matches its first."""
    scene = bpy.context.scene
    hips = []
    for f in range(first, last + 1):
        scene.frame_set(f)
        hips.append((src.matrix_world @ src.pose.bones["Hips"].head).copy())
    best = None
    window = 150
    step = 10
    for a in range(0, len(hips) - window, step):
        v0 = (hips[a + 40] - hips[a]).to_2d()
        v1 = (hips[a + window] - hips[a + window - 40]).to_2d()
        if v0.length < 0.2 or v1.length < 0.2:
            continue
        turn = abs(v0.angle_signed(v1))
        speed = (hips[a + window] - hips[a]).to_2d().length / (window / 60.0)
        score = turn + 0.3 * abs(speed - 1.35)
        if best is None or score < best[0]:
            best = (score, a)
    a0 = first + best[1]
    sig = local_quats(src, range(a0, a0 + 140))
    cand = None
    for start in range(0, 20):
        for length in range(55, 90):
            d = pose_distance(sig[start], sig[start + length])
            if cand is None or d < cand[0]:
                cand = (d, a0 + start, length)
    print("WALK cycle", cand)
    return cand[1], cand[2]


def find_idle(src, first, last, seconds=4.0):
    n = int(seconds * 60)
    sig = local_quats(src, range(first, min(last, first + 900)))
    best = None
    for start in range(0, len(sig) - n - 30, 5):
        for length in range(n - 30, n + 30, 2):
            if start + length >= len(sig):
                break
            d = pose_distance(sig[start], sig[start + length])
            if best is None or d < best[0]:
                best = (d, first + start, length)
    print("IDLE cycle", best)
    return best[1], best[2]


def yaw_matrix(angle):
    return Matrix.Rotation(angle, 4, "Z")


def bake(src, tgt, start, length, name, in_place, stride=2, pace=1.0, level_gaze=True):
    scene = bpy.context.scene
    frames = list(range(start, start + length + 1))
    world = sample(src, frames)
    # Which way the source travels, or faces for an idle, turned to -Y.
    h0 = world[0]["Hips"].to_translation()
    h1 = world[-1]["Hips"].to_translation()
    travel = (h1 - h0).to_2d()
    if travel.length < 0.3:
        fwd = world[0]["Hips"].to_3x3() @ Vector((0, -1, 0))
        travel = fwd.to_2d()
    angle = Vector((0, -1)).angle_signed(travel.normalized())
    turn = yaw_matrix(angle)

    sb = src.data.bones
    tb = tgt.data.bones
    src_rest = {b.name: (src.matrix_world @ b.matrix_local) for b in sb}
    tgt_rest = {b.name: (tgt.matrix_world @ b.matrix_local) for b in tb}
    # Both skeletons stand upright at rest, so the spine, head and legs
    # keep the target's own rest; only the arms, held out straight in the
    # capture's rest and hanging in the target's, are turned to match it,
    # down each arm so a bone keeps the twist its parent was given.
    align = {t: Matrix.Identity(3) for t in MAP}
    for side in ("l", "r"):
        above = Matrix.Identity(3)
        for t in ("clavicle_" + side, "upperarm_" + side, "lowerarm_" + side, "hand_" + side):
            dt = above @ tgt_rest[t].to_3x3() @ Vector((0, 1, 0))
            ds = src_rest[MAP[t]].to_3x3() @ Vector((0, 1, 0))
            align[t] = dt.rotation_difference(ds).to_matrix() @ above
            above = align[t]

    src_hip_h = sum(w["Hips"].to_translation().z for w in world) / len(world)
    tgt_hip_h = tgt_rest["pelvis"].to_translation().z
    k = tgt_hip_h / src_hip_h * 1.0

    tw_inv = tgt.matrix_world.inverted()
    order = []
    def visit(b):
        order.append(b)
        for c in b.children:
            visit(c)
    for b in tb:
        if b.parent is None:
            visit(b)

    n = len(frames) - 1
    baked = []
    for i, w in enumerate(world):
        if i % stride and i != n:
            continue
        pose = {}
        basis = {}
        for b in order:
            rest = b.matrix_local
            if b.parent is not None:
                chain = pose[b.parent.name] @ b.parent.matrix_local.inverted() @ rest
            else:
                chain = rest.copy()
            if b.name in MAP:
                s = MAP[b.name]
                ws = turn @ w[s]
                rs = ws.to_3x3().normalized()
                rs0 = src_rest[s].to_3x3().normalized()
                rt0 = tgt_rest[b.name].to_3x3().normalized()
                rt = rs @ rs0.inverted() @ align[b.name] @ rt0
                d = (tw_inv.to_3x3() @ rt).to_4x4()
                if b.name == "pelvis":
                    p = ws.to_translation() - turn @ h0
                    if in_place:
                        p = p - (turn @ (h1 - h0)) * (i / n)
                    p = Vector((p.x * k, p.y * k, w[s].to_translation().z * k))
                    d.translation = tw_inv @ p
                else:
                    d.translation = chain.translation
                local = chain.inverted() @ d
                if b.name != "pelvis":
                    local.translation = Vector()
                basis[b.name] = local
                pose[b.name] = chain @ local
            else:
                basis[b.name] = Matrix.Identity(4)
                pose[b.name] = chain
        baked.append((i, basis))

    # Spread the seam's difference over the cycle so it loops.
    last = baked[-1][1]
    firstb = baked[0][1]
    for idx, (i, basis) in enumerate(baked):
        t = i / n
        for bn in MAP:
            q = basis[bn].to_quaternion()
            delta = firstb[bn].to_quaternion() @ last[bn].to_quaternion().inverted()
            fix = Quaternion().slerp(delta, t)
            loc = basis[bn].translation.copy()
            if bn == "pelvis":
                loc = loc.lerp(loc + (firstb[bn].translation - last[bn].translation), t)
            m = (fix @ q).to_matrix().to_4x4()
            m.translation = loc
            basis[bn] = m

    # The capture's performer carries their head low; the average tilt of
    # the neck and head over the cycle comes off, the nod of each step
    # staying.
    if level_gaze:
        for bn in ("neck_01", "head"):
            tilt = sum((basis[bn].to_quaternion().to_euler("XYZ").x for _, basis in baked)) / len(baked)
            fix = Quaternion(Vector((1, 0, 0)), -tilt * 0.85)
            for _, basis in baked:
                loc = basis[bn].translation.copy()
                m = (fix @ basis[bn].to_quaternion()).to_matrix().to_4x4()
                m.translation = loc
                basis[bn] = m

    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    if tgt.animation_data is None:
        tgt.animation_data_create()
    tgt.animation_data.action = action
    for pb in tgt.pose.bones:
        pb.rotation_mode = "QUATERNION"
    fps = 60.0
    for i, basis in baked:
        f = 1 + i * (scene.render.fps / fps) / pace
        for bn, m in basis.items():
            if bn not in MAP:
                continue
            pb = tgt.pose.bones[bn]
            loc, rot, _ = m.decompose()
            pb.rotation_quaternion = rot
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if bn == "pelvis":
                pb.location = loc
                pb.keyframe_insert("location", frame=f)
    relax_hands(tgt, baked[0][0], baked[-1][0], scene.render.fps / fps / pace)
    tgt.animation_data.action = None
    track = tgt.animation_data.nla_tracks.new()
    track.name = name
    strip = track.strips.new(name, int(1), action)
    speed = (turn @ (h1 - h0)).length * k / (n / 60.0) * pace
    print("BAKED", name, len(baked), "keys, speed", round(speed, 3), "m/s, scale", round(k, 3))
    return speed


# How far each finger joint curls, in degrees, from the first knuckle out,
# and the thumb's; a hand at rest is loosely closed, not splayed flat.
CURL = (14.0, 22.0, 18.0)
THUMB = (8.0, 12.0, 10.0)


def relax_hands(tgt, first, last, frame_scale):
    """Keys every finger loosely curled at the action's first and last
    frame, the capture having no fingers of its own."""
    for side in ("l", "r"):
        for finger in ("index", "middle", "ring", "pinky", "thumb"):
            angles = THUMB if finger == "thumb" else CURL
            spread = {"index": 3.0, "middle": 0.0, "ring": -3.0, "pinky": -6.0, "thumb": 0.0}[finger]
            for k, deg in enumerate(angles):
                name = "%s_%02d_%s" % (finger, k + 1, side)
                pb = tgt.pose.bones.get(name)
                if pb is None:
                    continue
                pb.rotation_mode = "QUATERNION"
                q = Quaternion(Vector((1, 0, 0)), math.radians(deg))
                if k == 0:
                    q = Quaternion(Vector((0, 0, 1)), math.radians(spread * (1 if side == "l" else -1))) @ q
                pb.rotation_quaternion = q
                for f in (first, last):
                    pb.keyframe_insert("rotation_quaternion", frame=1 + f * frame_scale)


def retarget(tgt, walk_bvh, idle_bvh):
    bpy.context.scene.render.fps = 30
    src, first, last = import_bvh(walk_bvh)
    start, length = find_walk_cycle(src, first, last)
    # The neutral walk is a slow stroll; a quarter faster, it steps as
    # briskly as people walking somewhere do.
    speed = bake(src, tgt, start, length, "Walk", True, pace=1.25)
    bpy.data.objects.remove(src)
    src, first, last = import_bvh(idle_bvh)
    start, length = find_idle(src, first, last)
    bake(src, tgt, start, length, "Idle", True)
    bpy.data.objects.remove(src)
    for pb in tgt.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    return speed
