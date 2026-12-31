<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# life.walkers

People walking routes: each a skinned model following a line round,
never straying further from it than there's pavement, waiting at the
kerb where it crosses a road, turning as a person turns rather than on
the spot, its feet kept on the ground as it rises and falls, blending from
standing into walking as it gets going so its feet don't slide, and
its hair, where the model hangs it on chains, swung by springs as it
moves and as the wind blows.

## WalkerLook

```fun
pub compound WalkerLook {
  Model*          model;
  ModelId         id;
  f32             walk_speed;
  MotionDatabase* motion;
  Retarget*       retarget;
}
```

A model walkers are drawn as: its clips named "Walk" and "Idle", and
the speed its walk covers ground at, in metres a second. With `motion`
set it's moved by motion matching over that capture instead, its poses
carried onto the model by `retarget`, the clips only lending its hands.

## MAKEHUMAN_FROM_100STYLE

```fun
pub const str[44] MAKEHUMAN_FROM_100STYLE
```

The pairs of joints a 100STYLE capture moves on a MakeHuman body rigged
with MPFB's game-engine skeleton, body joint first; and the arm joints
whose rest is turned to lie as the capture's, held out straight; not
the collarbones, which slope as each body's own do, only moved by what
the performer's move.

## MAKEHUMAN_ARMS

```fun
pub const str[6] MAKEHUMAN_ARMS
```

## makehuman_retarget

```fun
pub fun makehuman_retarget(Capture* capture, Pose* stance, Model* model) Retarget
```

How `model`, a MakeHuman body, takes the poses of `capture`, a 100STYLE
one, calibrated against `stance`, the capture's performer standing.

## makehuman_retarget_from

```fun
pub fun makehuman_retarget_from(
  Capture*  capture,
  Pose*     stance,
  Model*    model,
  Vec<str>* pairs,
  str       hips,
  str       ankle
) Retarget
```

The same from a capture whose joints go by other names: `pairs` names
each of the body's joints and then the capture's, whose root is `hips`
and one of whose ankles is `ankle`.

## RouteWalker

```fun
pub compound RouteWalker {
  num            look;
  // How far it is from the camera, set by whoever draws it: far off, what
  // can't be seen from there (the head's turns, the feet's grounding, the
  // hair's swing) isn't worked out.
  f32            away;
  Animator       animator;
  // Moved by motion matching, when its look has a capture: the matcher,
  // its body's pose, and how fast it's moving over the ground.
  MotionMatcher* matched;
  Pose           body;
  Vec3           velocity;
  Springs        springs;
  Vec<Vec3>      route;
  // The point it's heading for, how far it's got toward it from the one
  // before, and seconds left standing where it is.
  num            next;
  f32            gone;
  f32            waiting;
  // How far to either side of its line it may stray, in metres.
  f32            strays;
  // Where it was when last looked at for getting anywhere, seconds since
  // then, and seconds left keeping to the middle of its line, dodging
  // nothing, after it didn't.
  Vec3           was;
  f32            since;
  f32            hugs;
  // The points a road is crossed from, by their place in the route.
  Vec<num>       crosses;
  Vec3           at;
  f32            facing;
  f32            speed;
  // The ground it walks, if there's a map of it, which nothing moves it
  // off: not others it makes way for, nor its own strides.
  Clearance*     ground;
  // What it's doing besides, if anything, and whether it does it sitting.
  Actor*         actor;
  flag           sits;
  // Whether it's holding something up over its head, an umbrella, in which
  // hand, how far it leans, and how far the arm has come up with it, 0 to
  // 1.
  flag           lifts;
  str            lifts_in;
  f32            leans;
  f32            lifted;
  // Whether there's something it's looking at, and where.
  flag           looking;
  Vec3           look_to;
  // Where its gaze has wandered, as a turn of the head off straight
  // ahead, where it's wandering to, and seconds until it looks elsewhere.
  f32            gaze;
  f32            gaze_to;
  f32            gaze_left;
  // How far the body is lowered or raised so its lower foot meets the
  // ground, eased from frame to frame.
  f32            sole;
  // How high over the ground each foot was last step, and where a foot
  // came down this step, if one did.
  f32[2]         feet;
  flag           stepped;
  Vec3           step_at;
  // Joint matrices drawn this frame, one a joint.
  Mat4*          joints;
  num            joint_count;
  Rand           rng;
}
```

### RouteWalker.begin

```fun
pub begin(f32 metres)
```

Sets it off `metres` along its route from its first point, facing on
along it.

### RouteWalker.step

```fun
pub step(WalkerLook* looks, f32 dt, closure(Vec3) flag busy, Vec3 wind, Vec<Vec3>* avoid)
```

Moves `dt` seconds on in a wind pushing `wind` metres a second
squared, keeping clear of `avoid`: each a spot to walk round, its
radius in y, people as well as things. It waits at a kerb while
`busy` says of where it would step off that a car's coming.

### RouteWalker.placed

```fun
pub placed() Mat4
```

Where the model stands and which way it faces: models face +z as
exported, turned about y to face along `facing`, its feet on the
ground.

### RouteWalker.held

```fun
pub held(Model* m, str side) Mat4
```

Where something held in the hand on `side`, "l" or "r", is in the
world: at the palm, its y running out past the thumb as a cup or a
handle gripped there stands, and its z straight off the palm.

### RouteWalker.overhead

```fun
pub overhead(Model* m) Mat4
```

Where what it holds overhead is in the world: its grip in the palm, its
y up the shaft.

### RouteWalker.grip

```fun
pub grip(Model* m, str side, f32 bend)
```

Closes the fingers of the hand on `side` round something, each of
their joints bent `bend` radians further. Once is enough: nothing
else moves them.

### RouteWalker.draw_worn

```fun
pub draw_worn(ModelId worn, SceneRenderer* r)
```

Queues `worn`, made on the same skeleton as it is, over it.

### RouteWalker.draw

```fun
pub draw(WalkerLook* looks, SceneRenderer* r)
```

Queues the walker through `r`.

### RouteWalker.free

```fun
pub free()
```

## route_walker_new

```fun
pub fun route_walker_new(WalkerLook* looks, num look, Vec<Vec3>* route, num seed) RouteWalker
```

A walker drawn as `looks[look]`, starting at its route's first point
heading for the second, its moves varied by `seed`. Its route is a
closed line, its last point leading back to its first, points a metre
or so apart; one of a single point stands there.
