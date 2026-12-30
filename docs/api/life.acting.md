<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# life.acting

What people do when they aren't walking: takes of motion capture played
over how they stand, or whole when they sit. Each take is one thing
done, talking, listening, handing something over, and people in company
are given theirs by who has the floor: one talks while the others
listen and look at them, then another; at a stall the seller fetches
what's asked for and the buyer pays.

## Doing

```fun
pub enum Doing {
  Nothing,
  Talk,
  Listen,
  Laugh,
  Sell,
  Buy,
  Work,
  Wait,
  Phone,
  Drink,
  Sit,
  SitTalk,
}
```

## doing_of

```fun
pub fun doing_of(str name) Doing
```

What `name` names, as a take's list or a layout does.

## Takes

```fun
pub compound Takes {
  Vec<Take> all;
}
```

### Takes.pick

```fun
pub pick(Doing doing, num pick) num
```

Which take of `doing` the `pick`th is, counting round them, or -1 for
none.

### Takes.free

```fun
pub free()
```

## takes_load

```fun
pub fun takes_load(str dir, Model* body) Result<Takes, str>
```

The takes listed in `dir`/takes.toml, read from the captures beside it
and carried onto `body`, a MakeHuman body: any other takes them from
there, turned from its own rest.

## Actor

```fun
pub compound Actor {
  Takes*       takes;
  Doing        doing;
  num          take;
  f32          at;
  // How far what's played now has faded in over how the body was when it
  // started, and that.
  f32          faded;
  Quat[JOINTS] before;
  // How the body was as last posed, and whether it has been: until then
  // there's nothing to fade in from.
  Quat[JOINTS] now;
  flag         posed;
  // Where the hips last sat, once they have.
  flag         sat;
  Vec3         sat_at;
  Vec3         sat_from;
  // Where each joint is in the body's skeleton, and its rest.
  num[JOINTS]  joints;
  Quat[JOINTS] rests;
  // How much of it all shows: less than all over someone walking.
  f32          share;
  Rand         rng;
}
```

One person playing takes over their own body.

### Actor.play

```fun
pub play(Doing doing, flag anywhere)
```

Sets it doing `doing`, from the start of one of its takes, or from
anywhere in one when `anywhere`; how it stood when it stops finding
any is left as it was.

### Actor.left

```fun
pub left() f32
```

Seconds left of the take playing, at the pace it's played.

### Actor.seated

```fun
pub seated() flag
```

Whether it's playing something done sitting down.

### Actor.step

```fun
pub step(f32 dt, Pose* body)
```

Moves it `dt` seconds on and lays it over `body`, posed as it stands.

## actor_new

```fun
pub fun actor_new(Takes* takes, Model* body, num seed) Actor
```

## Company

```fun
pub compound Company {
  Vec<num> who;
  flag     trading;
  num      speaker;
  num      beat;
  f32      left;
  num      looks_at;
  f32      look_left;
  Rand     rng;
}
```

People who are together: the walkers they are, who has the floor and
for how long yet, and at a stall what's going on.

### Company.step

```fun
pub step(f32 dt, RouteWalker* walkers)
```

Moves it `dt` seconds on: gives whoever's turn it is something to do,
the rest something to do about it, and everyone someone to look at.

### Company.free

```fun
pub free()
```

## company_new

```fun
pub fun company_new(flag trading, num seed) Company
```
