<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.car_look

A drivable car as it's drawn: a painted body four and a half metres
long with a cabin on top, and dark wheels where the car's state says
they hang, steered and rolled. The same for a car in this program's own
world and one a server moves.

## CarLook

```fun
pub compound CarLook {
  SceneRenderer* r;
  MeshId         body;
  MeshId         wheel;
}
```

### CarLook.draw

```fun
pub draw(VehicleDesc desc, VehicleState s, Vec3 paint)
```

Queues a car built as `desc`, as `s` has it, in `paint`.

### CarLook.free

```fun
pub free()
```

## car_look

```fun
pub fun car_look(SceneRenderer* r) Result<CarLook, str>
```

A car's look, uploaded through `r`.
