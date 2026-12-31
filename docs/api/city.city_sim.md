<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.city_sim

A city's traffic and the people on its pavements, simulated by the
servers sharing a world rather than by each player. A server moves the
cars and walkers in its own region and hands on those crossing into
another's; those its neighbours move near its lines it keeps where the
neighbours say they are, for its own to follow and give way to. Players
are sent each car and walker as where it stands and which way it faces,
so everyone sees the same city.

## CAR_ID

```fun
pub const num CAR_ID        = 1000000;
```

Network ids: cars from `CAR_ID` by their place in the traffic, walkers
from `PERSON_ID` by theirs.

## PERSON_ID

```fun
pub const num PERSON_ID     = 2000000;
```

## CITY_SPAN

```fun
pub const num CITY_SPAN     = 1000000;
```

Ids each kind may take.

## CARS_SENT

```fun
pub const f32 CARS_SENT     = 150;
```

How far from a player cars and walkers are sent, in metres.

## PEOPLE_SENT

```fun
pub const f32 PEOPLE_SENT   = 70;
```

## TrafficStandIns

```fun
pub compound TrafficStandIns {
  Vec<BodyId> boxes;
  Vec<num>    standing_for;
}
```

The traffic cars nearest a few places, standing in a physics world as
boxes moving with them, so what moves there bumps into them: the
player's car in a game played alone, every player's on a server. Each
box keeps the car it stands for while that car stays wanted.

### TrafficStandIns.update

```fun
pub update(PhysicsEngine* p, Traffic* t, Vec<Vec3>* near, f32 dt)
```

Stands the cars of `t` nearest any of `near`, within reach, in world
`p`, moving with them over the `dt` seconds just stepped; a box is put
straight where its car is when it takes one.

### TrafficStandIns.free

```fun
pub free(PhysicsEngine* p)
```

Takes the boxes out of `p`'s world.

## traffic_stand_ins

```fun
pub fun traffic_stand_ins(PhysicsEngine* p, num count) TrafficStandIns
```

`count` boxes in `p`'s world, waiting below it.

## TRAFFIC_HALF

```fun
pub const Vec3 TRAFFIC_HALF = vec3(2.2, 0.75, 0.88);
```

Half the size of the box a traffic car stands in as.

## traffic_box

```fun
pub fun traffic_box(Vec3 at, Vec3 facing, Vec3* middle, Quat* turn)
```

The middle and turn of the box for a traffic car standing at `at`
facing `facing`.

## CitySim

```fun
pub compound CitySim {
  CityPlan plan;
  Traffic  traffic;
  Crowd    crowd;
  // When a neighbour last said where each car and walker it moves is.
  Vec<f64> car_heard;
  Vec<f64> person_heard;
}
```

### CitySim.car_at

```fun
pub car_at(num i) Vec3
```

Where car `i` is.

### CitySim.person_at

```fun
pub person_at(num i) Vec3
```

Where walker `i` is.

### CitySim.step

```fun
pub step(f32 dt, Vec<Vec3>* viewers, Vec<Obstacle>* obstacles)
```

Moves this server's cars and walkers on by `dt` seconds, minding
`viewers` and stopping for `obstacles`, and lets go of its
neighbours' it has heard nothing of lately.

### CitySim.write_car

```fun
pub write_car(ByteWriter* w, num i)
```

Car `i` as it's handed over or told of: everything that moves it.

### CitySim.read_car

```fun
pub read_car(ByteReader* r, flag take) num
```

Reads a car `write_car` wrote: taken over when `take`, else news of a
car a neighbour moves. Its place in the traffic, or -1 when the bytes
don't make one.

### CitySim.write_person

```fun
pub write_person(ByteWriter* w, num i)
```

Walker `i` as they're handed over or told of.

### CitySim.read_person

```fun
pub read_person(ByteReader* r, flag take) num
```

Reads a walker `write_person` wrote, as `read_car` reads a car.

### CitySim.car_pose

```fun
pub car_pose(ByteWriter* w, num i)
```

Car `i` as a player is sent it.

### CitySim.person_pose

```fun
pub person_pose(ByteWriter* w, num i)
```

Walker `i` as a player is sent them.

### CitySim.free

```fun
pub free()
```

## city_sim

```fun
pub fun city_sim(Scene* scene, RegionMap* map, num region) CitySim*
```

The cars and walkers of `scene`'s city, as the server of region `region`
of `map` keeps them: the same ones every server and player starts with,
those in other regions away. Nil when the city has neither.

## write_city_pose

```fun
pub fun write_city_pose(ByteWriter* w, Vec3 at, Vec3 facing, flag raised)
```

A car or walker as a player is sent it: where it stands, which way it
faces, and whether it's up on the pavement.

## read_city_pose

```fun
pub fun read_city_pose(u8* data, num len, num index) CityPose
```

The pose of car or walker `index` from the bytes `write_city_pose` wrote.
