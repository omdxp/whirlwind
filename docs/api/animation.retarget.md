<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# animation.retarget

Motion carried from one skeleton onto another of the same build, as a
motion capture's onto a rigged character: each paired joint turned in
the world as its partner turned from rest, so the target keeps its own
proportions and rest pose. Chains whose rests differ, arms held out in
one and hanging in the other, are first turned to lie as the source's
do, down each chain so every joint keeps the twist its parent was
given. The hips' place goes over scaled by how long the legs are.

## Retarget

```fun
pub compound Retarget {
  Skeleton* source;
  Skeleton* target;
  // For each target joint, its partner among the source's, or -1.
  Vec<num>  partner;
  // For each target joint, the turn that lays it as its partner lies at
  // rest, and its own turn in the world at rest; for each source joint,
  // its turn in the world at rest.
  Vec<Quat> align;
  Vec<Quat> target_rest;
  Vec<Quat> source_rest;
  // Target joints, parents before children.
  Vec<num>  order;
  num       source_hips;
  num       target_hips;
  // Target leg length over source leg length.
  f32       scale;
  // For each target joint pointed along its partner rather than turned as
  // it is, the target joint at the far end of its bone, and the source's,
  // or -1; and the bone's way in the world at rest.
  Vec<num>  point_to;
  Vec<num>  source_point_to;
  Vec<Vec3> rest_way;
  // Whether a target joint holds its rest turn from its parent, whatever
  // its partner does.
  Vec<flag> held;
  // For a pointed forearm, the hand and thumb whose turn about the
  // forearm is set so the thumb leads, or -1.
  Vec<num>  twist_hand;
  Vec<num>  twist_thumb;
}
```

### Retarget.point

```fun
pub point(Model* target, str joint, str end)
```

Points target joint `joint` along its partner's bone, the one toward
the partner of `end`, by the least swing from how it hangs off its
parent at rest: the joints down a limb then fall where the source's
do, keeping their own twist, which a turn copied whole across rests
that differ (arms held out against arms let down) gets wrong.

### Retarget.thumb_leads

```fun
pub thumb_leads(Model* target, str forearm, str hand, str thumb)
```

Turns pointed forearm `forearm` about itself so that its hand's thumb,
`thumb`, leads the way the body faces, as a relaxed arm hangs with the
palm toward the thigh, whatever way the rests' palms face.

### Retarget.hold

```fun
pub hold(Model* target, str joint)
```

Holds target joint `joint` at its rest turn from its parent: a hand
straight off its forearm, as a relaxed wrist is.

### Retarget.apply

```fun
pub apply(Pose* from, Pose* out)
```

Poses `out`, the target's, as `from`, the source's, stands: paired
joints turned to match, the rest left as `out` holds them.

### Retarget.calibrate

```fun
pub calibrate(Pose* stance, Model* target, str[2] hands, Vec3[2] palms, str neck, str head)
```

Corrects for a capture's own conventions from `stance`, its
performer standing: each joint named in `hands` is twisted about the
forearm until its palm, `palms` (one each, inward at rest, in the
target's frame), faces the hips; and `neck` and `head` are tipped
between them until the face looks level, the nod of each step kept.

### Retarget.free

```fun
pub free()
```

## turn_of

```fun
pub fun turn_of(Mat4 m) Quat
```

The rotation in matrix `m`, its scale taken out.

## retarget_new

```fun
pub fun retarget_new(
  Skeleton* source,
  Vec<str>* source_names,
  Model*    target,
  Vec<str>* pairs,
  Vec<str>* realign,
  str       hips,
  str       source_hips,
  str       foot,
  str       source_foot,
  Vec3      forward
) Retarget
```

Carries motion from `source`, its joints named `source_names`, onto the
skinned model `target`. `pairs` names joints two by two, target then
source; `realign` names the target joints whose rest is turned to lie
as their partners', parents first along each chain; `hips` and
`source_hips` the roots that move, `foot` and `source_foot` a foot
each, for the legs' lengths; and `forward` the way both face at rest,
which joints bent at rest, as elbows are, bend toward.
