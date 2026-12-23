# Physics

## Bodies

Rigid bodies are simulated through the `Physics` port, on Jolt Physics
(`physics_jolt`), picked at build time by `physics_host` as
`PhysicsEngine`. Units are metres, seconds and kilograms, with y up.

```fun
PhysicsEngine* p = malloc(sizeof(PhysicsEngine));
str failed = physics_open(p, 1024);
BodyDesc crate = body_desc(.Box(vec3(0.5, 0.5, 0.5)), vec3(0, 4, 0), .Dynamic);
BodyId id = p.add(crate);
p.step(1.0 / 60.0);
Vec3 at = p.position(id);
```

- A body's collider is a box, a sphere, a capsule, ground as a grid of
  heights, or the convex hull of a set of points. It's static, kinematic
  (moved only where it's put) or dynamic (moved by forces), with its
  friction, bounce and mass.
- `poses` reads every body's position and rotation in one call;
  `impulse`, `impulse_at`, `set_velocity` and `set_spin` push it;
  `move_kinematic` and `teleport` place it.
- `raycast` casts a ray against the world, and `hits` reports bodies that
  met faster than a metre a second since the last step, once each, with
  where, the way they met and how fast.

## Characters

A character is a capsule the engine walks rather than tumbles: it slides
along walls, climbs steps, keeps to the ground going down slopes and
shoves what it walks into. `character` builds a walker on it, with
gravity, jumping and easing up to speed, the same on any engine:

```fun
Walker w = walker_new(p, spawn);
w.step(p, wish, jump, dt);
```

The game runtime walks its player this way, as the scene's `[player]`
sizes and paces them.

## Cars

`vehicle` builds a car on the physics port: a body riding four raycast
wheels, springs and dampers holding it up, tyres that drive, brake and
grip within their load. `step(p, forward, right, hand_brake, dt)` drives
it. A scene's `[[car]]` parks one for the player; played together, cars
move on the servers and each driver's own is predicted on their machine.

## Destruction

A scene box with `breaks = N` is cut ahead of time into N convex pieces,
Voronoi cells of the box from points scattered by a seed, the same on
every machine (`fracture`). When something hits it faster than its
`strength`, in metres a second, it shatters: the box goes, and each piece
becomes a body of its own, its convex hull, flying off with the hit's
momentum and able to break what it hits in turn (`destruction`).

Debris costs only where someone is: pieces at rest far from every player
are removed, and past 512 pieces the oldest go. Played together, things
break on the servers and every player sees the same pieces.

## Determinism

Jolt is built deterministic with strict floating point
(`scripts/fetch-jolt.sh`), so a world steps the same on every machine;
the servers own the world anyway, and players' games predict and correct.
