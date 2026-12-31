<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.passing

Driving round what's left standing along a road: lanes laid along curves
are bent out past parked cars, those coming the other way keeping in to
leave room, and back again after.

## PASS_LONG

```fun
pub const f32 PASS_LONG = 4.8;
```

How long and wide a car on the road may be, its mirrors in, and how far
it keeps from what it passes, in metres.

## PASS_WIDE

```fun
pub const f32 PASS_WIDE = 1.9;
```

## Kerbside

```fun
pub compound Kerbside {
  Vec3 at;
  Vec3 facing;
  f32  long_by;
  f32  wide;
}
```

Something standing by a road: its middle, the way it faces, and how long
and wide it is.

## pass_by

```fun
pub fun pass_by(Vec<RoadLane>* lanes, Vec<Kerbside>* standing)
```

Bends each of `lanes` round whatever in `standing` is in its way.

## room_between

```fun
pub fun room_between(Kerbside* a, Kerbside* b) f32
```

The room between two cars' outlines, seen from above, less than nothing
where they're in each other.
