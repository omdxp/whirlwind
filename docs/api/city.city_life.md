<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.city_life

A city's traffic and the people on its pavements, stepped together and
drawn: cars as a painted body, a cabin and dark wheels, people as a
body in the colour they wear under a head. Only those near enough to
see are drawn. The cars nearest a player stand in its physics world as
moving boxes, so a car the player drives bumps into them.

## CityLife

```fun
pub compound CityLife {
  SceneRenderer*  r;
  Traffic         traffic;
  Crowd           crowd;
  MeshId          body;
  MeshId          wheels;
  MeshId          person;
  MeshId          head;
  Vec<Obstacle>   obstacles;
  // The world the nearest cars stand in, nil until they do, and the boxes
  // they stand in as round where.
  PhysicsEngine*  world;
  TrafficStandIns standing;
  Vec<Vec3>       near;
}
```

### CityLife.step

```fun
pub step(f32 dt, Vec<Vec3>* viewers, Vec<Obstacle>* obstacles)
```

Moves everyone on by `dt` seconds, minding `viewers` and stopping for
and stepping round `obstacles`.

### CityLife.stand_in

```fun
pub stand_in(PhysicsEngine* p, Vec3 near, f32 dt)
```

Stands the cars nearest `near` in world `p` as boxes moving with them
over the `dt` seconds just stepped, so what drives there bumps into
them.

### CityLife.draw

```fun
pub draw(Vec3 eye)
```

Queues the cars and people near enough `eye` to see.

### CityLife.draw_shared

```fun
pub draw_shared(Vec3 eye, Vec<CityPose>* cars, Vec<CityPose>* people)
```

Queues the cars and people where a server sent them, `cars` and
`people`, rather than where these would have moved them.

### CityLife.free

```fun
pub free()
```

## city_life

```fun
pub fun city_life(SceneRenderer* r, CityPlan* plan, num cars, num people, num seed) Result<CityLife, str>
```

`cars` cars and `people` people in `plan`'s city, drawn through `r`,
the same ones for the same `seed`.
