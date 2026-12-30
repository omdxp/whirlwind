<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.crowd

People walking a city's pavements: each round a block, a little in from
the kerb and clear of its trees, turning its corners or crossing the
street there once the signal lets walkers across that way. Near a
viewer they slow for whoever's ahead and step aside to pass, and stop
for obstacles; further out they step less often, so thousands cost
little.

## Pedestrian

```fun
pub compound Pedestrian {
  num  i;
  num  j;
  num  side;
  f32  along;
  num  way;
  f32  inset;
  flag crossing;
  f32  across;
  flag waiting;
  f32  pace;
  f32  speed;
  Vec3 shirt;
  f32  height;
  f32  owed;
  flag away;
  flag gone;
}
```

A walker: the block they're walking round (crossing `i`, `j` at its
low corner), the side of it they're on (0 along +x, 1 along +z, 2 along
-x, 3 along -z, round it anticlockwise from above), how far along that
side, and which way round (1 anticlockwise, -1 clockwise). `inset` is
how far in from the kerb they walk, as a share of the pavement;
crossing, `across` is how far over the street they are, and `waiting`
says they're at the kerb for the green. Their pace, the
colours they wear and how tall they are; and the steps they've missed
far from any viewer. Where servers share the city, a walker another
server moves is `away`, kept for those near to give way to, and `gone`
once nothing's said of them lately.

## Crowd

```fun
pub compound Crowd {
  Vec<Pedestrian> people;
  Rand            rng;
  num             steps;
}
```

### Crowd.pose

```fun
pub pose(RoadNet* net, Pedestrian* w, Vec3* at, Vec3* facing)
```

Where walker `w` is, standing on the pavement or the street, and the
way they face.

### Crowd.step

```fun
pub step(RoadNet* net, f32 dt, f32 seconds, Vec<Vec3>* viewers, Vec<Obstacle>* obstacles)
```

Moves the walkers on by `dt` seconds at `seconds` by the signals of
`net`, minding each other and `obstacles` near `viewers`.

### Crowd.free

```fun
pub free()
```

## crowd_new

```fun
pub fun crowd_new(RoadNet* net, num count, num seed) Crowd
```

`count` walkers round the blocks of `net`'s streets, the same ones for
the same `seed`.
