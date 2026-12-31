<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# audio.singers

Birds singing from where they perch: each takes a perch, sings its few
phrases with a rest after each, and falls silent or moves on, another
striking up somewhere else. No call is heard again until many others
have been, however few recordings there are to draw on, and none is
quite the pitch it was, so nothing about them sounds like a loop.

## Singers

```fun
pub compound Singers {
  Vec<Sound>   calls;
  Vec<Species> species;
  Vec<Vec3>    perches;
  Vec<Singer>  singing;
  num[6]       lately;
  num          next;
  Rand         rng;
}
```

### Singers.add

```fun
pub add(Vec<Sound>* calls, f32 volume, f32 rests, num phrases)
```

Adds a kind of bird: its recordings, and how it sings.

### Singers.step

```fun
pub step(Audio* au, f32 dt, Vec3 ear, f32 quiet)
```

Moves them `dt` seconds on as heard at `ear`, singing through `au`;
`quiet` is how much keeps them silent, rain or dark, 1 for wholly.

### Singers.free

```fun
pub free()
```

## singers_new

```fun
pub fun singers_new(Vec<Vec3>* perches, num many, num seed) Singers
```

`many` birds at a time singing from `perches`, once they've species.
