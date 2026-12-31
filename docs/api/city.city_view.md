<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.city_view

Drawing a city grown from a plan: every cell's buildings as bare boxes,
built once, and the cells round viewers in full, built on worker
threads and uploaded a few a frame, so nothing stops for loading. Every
cell's meshes share one model's materials, uploaded once.

## CityView

```fun
pub compound CityView {
  SceneRenderer* r;
  CityPlan*      plan;
  JobSystem*     workers;
  ModelId        materials;
  CellStreamer   streamer;
  // Each cell's buildings as boxes, when it has any.
  MeshId*        coarse;
  flag*          has_coarse;
  ViewCell*      cells;
  CellsDone*     arrived;
  num            loads;
  num            unloads;
}
```

### CityView.refresh

```fun
pub refresh(CityPlan* fresh)
```

Draws `fresh` from now on, a plan of the same size as the one before:
the cells whose lots changed are built again, their boxes at once and,
where loaded, in full on the workers; every cell when the streets
moved. The plan before may be freed once this returns.

### CityView.update

```fun
pub update(Vec<CellViewer>* viewers)
```

Streams the cells round `viewers`: frees those far from all of them,
starts building those near, and uploads a few that are built.

### CityView.preload

```fun
pub preload(Vec<CellViewer>* viewers)
```

Loads every cell round `viewers` in full before returning, as a still
view wants from its first frame.

### CityView.draw

```fun
pub draw()
```

Queues every cell: in full where loaded, its boxes elsewhere.

### CityView.loaded

```fun
pub loaded() num
```

Cells drawn in full now.

### CityView.free

```fun
pub free()
```

Waits for cells still building, then frees everything, the view too.

## city_view

```fun
pub fun city_view(
  SceneRenderer* r,
  CityPlan*      plan,
  ModelId        materials,
  f32            cell_size,
  f32            radius,
  JobSystem*     workers
) Result<CityView*, str>
```

A view of `plan` cut into cells of `cell_size`, drawn through `r` with
the materials of model `materials` (`city_materials`' own), cells built
in full within `radius` metres of viewers on `workers`. The coarse boxes
are built and uploaded before it returns. `r`, `plan` and `workers`
must outlive it.
