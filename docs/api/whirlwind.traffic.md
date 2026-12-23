<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.traffic

Traffic through a city's streets: a road network of crossings and the
lanes between them, a signal at every crossing letting one way through
and then the other, and cars that keep to the right-hand lane, follow
the car ahead by the Intelligent Driver Model (Treiber, Hennecke and
Helbing, 2000), stop at red lights and turn at crossings. Cars near a
viewer are stepped every step and watch the car ahead, the light and
whatever stands in their lane; further out they step less often, and far
out they only roll along, so thousands cost little. The same seed and
the same steps move them the same on every machine.

## RoadNet

```fun
pub compound RoadNet {
  Vec<f32> xs;
  Vec<f32> zs;
  // Half the width of each street's carriageway, and of its pavements.
  Vec<f32> x_half;
  Vec<f32> z_half;
  Vec<f32> x_pave;
  Vec<f32> z_pave;
  num nx;
  num nz;
  // Where each crossing's signal starts its cycle, in seconds.
  Vec<f32> offsets;
}
```

A road network: the crossings where a city's streets meet, the lanes
between them, and a signal at each. Crossing `i`, `j` stands where the
street across at `xs[i]` meets the street along at `zs[j]`; a lane
leaves it in direction 0 (+x), 1 (+z), 2 (-x) or 3 (-z), numbered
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

### RoadNet.next

```fun
pub next(num node, num d) num
```

The crossing next to `node` in direction `d`, or -1 at the city's
edge.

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

## road_net

```fun
pub fun road_net(CityPlan* plan, num seed) RoadNet
```

The road network of `plan`'s streets, its signals set apart by `seed`.

## heading

```fun
pub fun heading(num d) Vec3
```

Which way direction `d` heads, and its right hand.

## Car

```fun
pub compound Car {
  num lane;
  f32 s;
  f32 v;
  f32 v0;
  num next;
  flag turning;
  f32 ts;
  Vec3 color;
  f32 owed;
  flag away;
  flag gone;
}
```

A car: the lane it's on and how far along, how fast it goes and would
like to; the lane it takes at the next crossing, and while it turns
there, how far through the turn; its colour; and the steps it has
missed far from any viewer, and the time they held. Where servers share
the city, a car another server moves is `away`, kept for the cars
behind it to follow, and `gone` once nothing's said of it lately.

## CityPose

```fun
pub compound CityPose {
  num index;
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
  f32 radius;
}
```

Something cars stop for: where it stands and how wide it is.

## Traffic

```fun
pub compound Traffic {
  RoadNet net;
  Vec<Car> cars;
  Rand rng;
  f32 seconds;
  num steps;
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
