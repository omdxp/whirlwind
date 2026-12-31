<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# animation.motion

Motion matching: a character moved by motion capture chosen a few times
a second from all the capture there is, rather than by clips blended in
a state machine. Every frame of the captures is described by features
in the character's own frame: where its feet are and how they move, how
its hips move, and where it will be and which way it will face a third,
two thirds and a whole second on. A search finds the frame whose
features best match the pose playing now and the path the player asks
for; when that's somewhere else in the captures, playback jumps there,
and the difference between the pose it left and the pose it landed on
fades out over a moment, so nothing pops.

## FEATURES

```fun
pub const num FEATURES     = 27;
```

Features a frame is described by: each foot's position and velocity,
the hips' velocity, and the path ahead, three points and three facings
on the ground.

## MotionDatabase

```fun
pub compound MotionDatabase {
  Vec<Capture>  captures;
  // For each row of features: its capture and its frame there, whether a
  // search may land on it, and its features, `FEATURES` floats a row,
  // scaled so each group counts as much as its weight.
  Vec<num>      capture_of;
  Vec<num>      frame_of;
  Vec<flag>     landable;
  Vec<f32>      features;
  // What each feature had taken from it and was divided by.
  f32[FEATURES] mean;
  f32[FEATURES] spread;
  // The joints the features read, the same in every capture.
  num           hips;
  num           left_foot;
  num           right_foot;
}
```

Every capture, and every frame of them described by its features.

### MotionDatabase.rows

```fun
pub rows() num
```

How many frames of capture there are.

### MotionDatabase.nearest

```fun
pub nearest(f32* query) num
```

The row whose features lie nearest `query`, scaled as rows are; -1
when none may be landed on.

### MotionDatabase.feature

```fun
pub feature(num r, num k) f32
```

Feature `k` of row `r` in its own units, unscaled.

### MotionDatabase.free

```fun
pub free()
```

## arms_out

```fun
pub fun arms_out(Capture* c, Vec<Mat4>* places) flag
```

Whether both of capture `c`'s arms, shoulder to wrist, are held out from
the body in a frame whose joints are placed at `places`: level, as a
performer stands to be measured, or on the way up to that or down.

## stooped

```fun
pub fun stooped(Capture* c, Vec<Mat4>* places) flag
```

Whether capture `c`'s performer stoops in a frame whose joints are
placed at `places`: the head leaning well off upright over the hips, as
in bending to look at something, which a walker must never land on.

## most_at_rest

```fun
pub fun most_at_rest(Capture* c, num within) num
```

The frame of capture `c` whose arms hang lowest, the performer most at
rest, among its first `within` frames.

## motion_database

```fun
pub fun motion_database(Vec<Capture> captures) Result<MotionDatabase, str>
```

Builds the features of every frame of `captures`, which it takes, their
joints named as 100STYLE names them; why it couldn't, as an error.

## Steering

```fun
pub compound Steering {
  Vec3 velocity;
  Vec3 wanted;
  f32  facing;
  f32  wanted_facing;
}
```

How the character moves now and how it's asked to, in the world: its
velocity and the velocity wanted, and the way it faces and the way
wanted, angles round y from +z.

## MotionMatcher

```fun
pub compound MotionMatcher {
  MotionDatabase* db;
  num             row;
  f32             between;
  f32             since_search;
  Pose            pose;
  Pose            sampled;
  Vec<Quat>       turn_left;
  Vec3            hips_left;
  // Searches made, and jumps taken.
  num             searches;
  num             jumps;
}
```

A character moved by motion matching: the frame of capture playing and
how far between it and the next, the pose drawn, in the character's own
frame on the ground, and what's left of the last jump's difference.

### MotionMatcher.stand_from

```fun
pub stand_from(f32 pick)
```

Starts it standing at another moment, `pick` (0 to 1) of the way
through all those the captures stand still in, so people standing
together don't move as one.

### MotionMatcher.step

```fun
pub step(f32 dt, Steering s)
```

Plays `dt` seconds on as `s` steers, searching when it's time and
jumping when somewhere else matches better.

### MotionMatcher.playing_velocity

```fun
pub playing_velocity() Vec3
```

How fast the frame playing moves the character, in its own frame:
its hips' velocity on the ground.

### MotionMatcher.skin

```fun
pub skin(Skeleton* s, Mat4* out)
```

The skinning matrices for the pose drawn, as the skeleton binds them.

### MotionMatcher.free

```fun
pub free()
```

## motion_matcher

```fun
pub fun motion_matcher(MotionDatabase* db) MotionMatcher
```

## load_captures

```fun
pub fun load_captures(str dir) Result<Vec<Capture>, str>
```

The captures under `dir` this engine matches from: 100STYLE's neutral
style, read in metres.

## load_captures_of

```fun
pub fun load_captures_of(str dir, Vec<str>* styles) Result<Vec<Capture>, str>
```

The Neutral captures of `styles` (FW walking forward, ID standing, TR1
turning and starting, and so on) from `dir`, in that order: fewer than
all, for one who should never be seen to walk backwards or sidestep.
