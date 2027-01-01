<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.traffic

Traffic through a city's streets: a road network of crossings and the
lanes between them, a signal at every crossing letting one way through
and then the other, and cars that keep to the right-hand lane, follow
the car ahead by the Intelligent Driver Model (Treiber, Hennecke and
Helbing, 2000), stop at red lights and turn at crossings. Cars near a
viewer are stepped every step and watch the car ahead, the light and
whatever stands in their lane; further out they step less often, so
thousands cost little. The same seed and the same steps move them the
same on every machine.

## RoadNet

```fun
pub compound RoadNet {
  Vec<f32>      xs;
  Vec<f32>      zs;
  // Half the width of each street's carriageway, and of its pavements.
  Vec<f32>      x_half;
  Vec<f32>      z_half;
  Vec<f32>      x_pave;
  Vec<f32>      z_pave;
  // How far each street runs: one across from z `x_from` to `x_to`, one
  // along from x `z_from` to `z_to`.
  Vec<f32>      x_from;
  Vec<f32>      x_to;
  Vec<f32>      z_from;
  Vec<f32>      z_to;
  num           nx;
  num           nz;
  // Whether crossings have signals; without, cars take turns through
  // each, one at a time, as at a stop.
  flag          lights;
  // Where each crossing's signal starts its cycle, in seconds.
  Vec<f32>      offsets;
  // A network that isn't a grid has its lanes laid out here instead, each
  // along a curve of its own, and nothing above; empty for a grid.
  Vec<RoadLane> laid;
}
```

A road network: the crossings where a city's streets meet, the lanes
between them, and a signal at each, or a stop where cars take turns
through. Crossing `i`, `j` stands where the street across at `xs[i]`
meets the street along at `zs[j]`, where both reach; a lane leaves it
in direction 0 (+x), 1 (+z), 2 (-x) or 3 (-z), numbered
`(i * nz + j) * 4 + direction`.

### RoadNet.node

```fun
pub node(num i, num j) num
```

Crossing `i`, `j` as one number, and where it stands.

### RoadNet.at

```fun
pub at(num node) Vec3
```

### RoadNet.crosses

```fun
pub crosses(num i, num j) flag
```

Whether streets `i` across and `j` along both reach where they'd
cross, so there's a crossing there.

### RoadNet.next

```fun
pub next(num node, num d) num
```

The crossing next to `node` in direction `d` along the street it
follows there, past any street that doesn't reach it; -1 where the
street ends first, or the city does.

### RoadNet.lanes

```fun
pub lanes() num
```

How many lanes there are numbers for, some of which a grid may lack.

### RoadNet.leaves

```fun
pub leaves(num lane) num
```

The crossing lane `lane` leaves, and the one it reaches.

### RoadNet.reaches

```fun
pub reaches(num lane) num
```

### RoadNet.lane_length

```fun
pub lane_length(num lane) f32
```

How long lane `lane` is.

### RoadNet.lane_at

```fun
pub lane_at(num lane, f32 s, Vec3* at, Vec3* facing)
```

The point `s` metres along lane `lane`, and the way it heads there.

### RoadNet.green

```fun
pub green(num lane, f32 seconds) num
```

How green the signal at the end of lane `lane` is at `seconds`, as
`light` has it.

### RoadNet.meeting

```fun
pub meeting(num node) flag
```

Whether traffic both along x and along z passes crossing `node`, so
the two have to take turns through it; for lanes laid along curves,
whether three or more come into it.

### RoadNet.has_lane

```fun
pub has_lane(num lane) flag
```

Whether lane `lane` exists: there's a crossing at its far end.

### RoadNet.lane_ends

```fun
pub lane_ends(num lane, Vec3* start, Vec3* end) f32
```

Where lane `lane` starts and ends, and its length.

### RoadNet.light

```fun
pub light(num node, flag along_x, f32 seconds) num
```

How green crossing `node`'s signal is for traffic along x (`along_x`)
or along z at `seconds`: 2 green, 1 amber, 0 red. Walkers crossing
with that traffic go on its green.

### RoadNet.free

```fun
pub free()
```

## RoadLane

```fun
pub compound RoadLane {
  num       from;
  num       to;
  Vec<Vec3> points;
  Vec<f32>  along;
  Vec<f32>  paces;
}
```

A lane laid along a curve: the crossings it runs from and to, numbered
as whoever laid it likes, its points in order, how far along each is, and
how fast its bends let a car go there.

### RoadLane.length

```fun
pub length() f32
```

### RoadLane.at

```fun
pub at(f32 s, Vec3* at, Vec3* facing)
```

The point `s` metres along, and the way the lane heads there.

### RoadLane.pace

```fun
pub pace(f32 s) f32
```

How fast a car can go `s` metres along, for the bends there.

### RoadLane.free

```fun
pub free()
```

## road_lane

```fun
pub fun road_lane(num from, num to, Vec<Vec3>* points) RoadLane
```

A lane from crossing `from` to crossing `to` through `points`, two or
more, which it copies.

## road_net_laid

```fun
pub fun road_net_laid(Vec<RoadLane> lanes) RoadNet
```

The road network of `lanes`, which it keeps: cars drive each to its end
and on along one that leaves the crossing there, taking turns through
those three or more ways meet at.

## RoadStreet

```fun
pub compound RoadStreet {
  f32 at;
  f32 half;
  f32 pavement;
  f32 from;
  f32 to;
}
```

A street of a road network: where its middle runs, half the width of
its carriageway, the width of the pavement each side, and how far it
runs, from `from` to `to` along its length; across the whole network
where those are equal.

## road_net

```fun
pub fun road_net(CityPlan* plan, num seed) RoadNet
```

The road network of `plan`'s streets, each running its whole width,
its signals set apart by `seed`.

## road_net_of

```fun
pub fun road_net_of(Vec<RoadStreet>* across, Vec<RoadStreet>* along, flag lights, num seed) RoadNet
```

The road network of streets `across` (along z, at x) and `along` (along
x, at z), with signals at its crossings set apart by `seed` when
`lights`, else stops.

## heading

```fun
pub fun heading(num d) Vec3
```

Which way direction `d` heads, and its right hand.

## Car

```fun
pub compound Car {
  num  lane;
  f32  s;
  f32  v;
  f32  v0;
  num  next;
  flag turning;
  f32  ts;
  Vec3 color;
  f32  owed;
  f32  waited;
  flag away;
  flag gone;
}
```

A car: the lane it's on and how far along, how fast it goes and would
like to; the lane it takes at the next crossing, and while it turns
there, how far through the turn; its colour; the steps it has missed far
from any viewer, and the time they held; and how long it has waited for
room past the crossing. Where servers share
the city, a car another server moves is `away`, kept for the cars
behind it to follow, and `gone` once nothing's said of it lately.

## CityPose

```fun
pub compound CityPose {
  num  index;
  Vec3 at;
  Vec3 facing;
  flag raised;
}
```

Where a car or walker another program moves is drawn: which one, where
it stands, which way it faces, and whether it's up on the pavement.

## Obstacle

```fun
pub compound Obstacle {
  Vec3 at;
  f32  radius;
}
```

Something cars stop for: where it stands and how wide it is.

## Traffic

```fun
pub compound Traffic {
  RoadNet  net;
  Vec<Car> cars;
  Rand     rng;
  f32      seconds;
  num      steps;
  // Cars in order of lane and distance along it, a turning car past its
  // lane's end; the first of each lane's run in it.
  Vec<num> order;
  Vec<num> first;
  // The cars turning now, for those merging into the same lane.
  Vec<num> turning;
}
```

The cars driving a road network, and the time they've driven.

### Traffic.pose

```fun
pub pose(Car* c, Vec3* at, Vec3* facing)
```

Where car `c` is and which way it faces.

### Traffic.step

```fun
pub step(f32 dt, Vec<Vec3>* viewers, Vec<Obstacle>* obstacles)
```

Moves the cars on by `dt` seconds, stopping for `obstacles`, a car's
care by how near it is to the nearest of `viewers`.

### Traffic.free

```fun
pub free()
```

## traffic_new

```fun
pub fun traffic_new(CityPlan* plan, num count, num seed) Traffic
```

`count` cars on `plan`'s streets, placed apart along its lanes, the
same ones for the same `seed`.

## traffic_of

```fun
pub fun traffic_of(RoadNet net, num count, num seed) Traffic
```

`count` cars on the roads of `net`, which they keep, placed apart along
its lanes, the same ones for the same `seed`.
