<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.city_scene

A scene's city drawn: its plan with the scene's edits made, a view
streaming its cells round a viewer, the workers building them, the
city's materials, and where it's lively, the cars and people the scene
asks for. Kept in step with the scene as it's edited or reloaded,
rebuilding only what an edit changed.

## CityScene

```fun
pub compound CityScene {
  SceneRenderer*  r;
  // The city drawn, as the scene had it when its view opened; nil plan
  // and view without one.
  SceneCity       drawn;
  CityPlan*       plan;
  CityView*       view;
  JobSystem*      workers;
  // The city's materials, uploaded once the first city opens.
  ModelId         looks;
  flag            has_looks;
  Vec<CellViewer> viewers;
  // Whether it has cars and people at all, and those it has; nil for
  // none.
  flag            lively;
  CityLife*       life;
  Vec<Vec3>       eyes;
  Vec<Obstacle>   obstacles;
}
```

### CityScene.on

```fun
pub on() flag
```

Whether a city is drawn.

### CityScene.sync

```fun
pub sync(Scene* s) str
```

Draws `s`'s city from now on: none when it has none, the cells its
edits changed built again, or a new view when its seed or size moved.
Why it couldn't, or "".

### CityScene.live

```fun
pub live(f32 dt, Vec3 at, f32 radius, PhysicsEngine* solid)
```

Moves the cars and people on by `dt` seconds round `at`, the player,
whom cars stop for and people step round, `radius` wide; the cars
nearest them stand in world `solid` as boxes when it isn't nil.

### CityScene.follow

```fun
pub follow(Vec3 at, flag wait)
```

Streams the cells round `at`, loading them in full before returning
when `wait` is set, as a still view wants.

### CityScene.draw

```fun
pub draw(Vec3 eye)
```

Queues the city to draw, and its cars and people near enough `eye`.

### CityScene.draw_shared

```fun
pub draw_shared(Vec3 eye, Vec<CityPose>* cars, Vec<CityPose>* people)
```

Queues the city to draw, with its cars and people where a server
sent them: `cars` and `people`.

### CityScene.free

```fun
pub free()
```

Frees everything, the materials included.

## city_scene

```fun
pub fun city_scene(SceneRenderer* r, flag lively) CityScene
```

Nothing drawn yet, through `r`; with the cars and people a scene asks
for when `lively` is set.
