<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# city.citygen

A city grown from a seed: streets crossing at varied spacings, wide
avenues among them, the blocks between cut into lots along their
frontages, and a building on each lot, taller toward the middle, in
brick, plaster or concrete with glazed windows and shopfronts, over
asphalt and kerbed pavements with lamp posts and trees. Some blocks are
parks, grass under trees. The same seed grows the same city on every
machine, and hand edits change what a lot holds. Any square cell of it
is built on its own, as meshes in world space, one a material, so a
city of any size streams in a cell at a time; a coarse cell holds each
building as a bare box, for the skyline beyond what's loaded.

## CityMaterial

```fun
pub enum CityMaterial {
  Asphalt,
  Paving,
  Bricks,
  Plaster,
  Concrete,
  Glass,
  Grass,
  Bark,
  Leaves,
}
```

What each of a cell's meshes is made of, in `city_materials`' order: a
cell's meshes and the model's materials are both indexed by it.

## CITY_MATERIALS

```fun
pub const num CITY_MATERIALS = 9;
```

How many materials a city has, and so meshes a cell.

## LotUse

```fun
pub enum LotUse {
  Building,
  Park,
  Empty,
}
```

What a lot holds: a building, a park of grass and trees, or nothing but
paving.

## Street

```fun
pub compound Street {
  f32 at;
  f32 half;
  f32 pavement;
}
```

One street of the plan: where its middle runs, half the width of its
carriageway, and the width of the pavement each side.

## Lot

```fun
pub compound Lot {
  f32          x0;
  f32          z0;
  f32          x1;
  f32          z1;
  LotUse       holds;
  num          storeys;
  CityMaterial wall;
  num          facing;
}
```

A lot and its building: the ground it stands on, what it holds, how
many storeys its building rises, what its walls are (bricks, plaster or
concrete), and which way its front faces: 0
toward -z, 1 toward +x, 2 toward +z, 3 toward -x.

## LotEdit

```fun
pub compound LotEdit {
  f32          x;
  f32          z;
  LotUse       holds;
  num          storeys;
  CityMaterial wall;
}
```

A hand edit to a city: the lot holding `x`, `z` holds `holds` and, built
on, rises `storeys` with walls `wall`, as a `Lot` has them.

## CityBox

```fun
pub compound CityBox {
  Vec3 lo;
  Vec3 hi;
}
```

A still box of the city, for physics: from corner `lo` to corner `hi`.

## CityPlan

```fun
pub compound CityPlan {
  u32         seed;
  f32         half_size;
  Vec<Street> across;
  Vec<Street> along;
  Vec<Lot>    lots;
}
```

A city's plan: its streets running along z (at x positions) and along x
(at z positions), the blocks between them, and every lot.

### CityPlan.free

```fun
pub free()
```

### CityPlan.street_across

```fun
pub street_across(f32 x) Street
```

The street running along z nearest `x`, or the first.

### CityPlan.street_along

```fun
pub street_along(f32 z) Street
```

The street running along x nearest `z`, or the first.

### CityPlan.lot_at

```fun
pub lot_at(f32 x, f32 z) num
```

The lot holding `x`, `z`, or -1 for none.

### CityPlan.apply

```fun
pub apply(Vec<LotEdit>* edits)
```

Makes each of `edits` to the lot it names; one naming no lot changes
nothing.

### CityPlan.boxes

```fun
pub boxes(Vec<CityBox>* out)
```

The city's still boxes, for physics, into `out`: the ground under it,
a block's kerbed pavement each, each building, and each tree's trunk.

### CityPlan.trees

```fun
pub trees(f32 x0, f32 z0, f32 x1, f32 z1, Vec<Tree>* out)
```

The trees standing in the cell from `x0`, `z0` to `x1`, `z1`, into
`out`: along every block's pavements, and scattered over parks whose
middles lie in it.

## city_plan

```fun
pub fun city_plan(u32 seed, f32 half_size) CityPlan
```

The plan `seed` grows, `half_size` metres each way from its middle.

## Tree

```fun
pub compound Tree {
  f32 x;
  f32 z;
  f32 height;
  f32 crown;
  f32 trunk;
}
```

A tree: where it stands, how tall it grows, how wide its crown spreads,
and half its trunk's width, in metres.

## CityCell

```fun
pub compound CityCell {
  Vec<MeshData> meshes;
}
```

A cell of the city built: its meshes, one a material in
`city_materials`' order, in world space.

### CityCell.free

```fun
pub free()
```

## city_cell

```fun
pub fun city_cell(CityPlan* p, f32 x0, f32 z0, f32 x1, f32 z1) CityCell
```

Cell `x0`, `z0` to `x1`, `z1` of plan `p` built: its streets, pavements
and lamps cut to it, and every building whose lot's middle lies in it.

## city_coarse_cell

```fun
pub fun city_coarse_cell(CityPlan* p, f32 x0, f32 z0, f32 x1, f32 z1) MeshData
```

The buildings whose lots' middles lie in cell `x0`, `z0` to `x1`, `z1`
as bare boxes, for drawing the cell from afar.

## scene_city_plan

```fun
pub fun scene_city_plan(Scene* s) CityPlan
```

The plan of scene `s`'s city with its lots' hand edits made; `s` must
have a city.

## lot_holds_name

```fun
pub fun lot_holds_name(LotUse holds) str
```

What a lot holds and what its walls are, as a scene names them.

## lot_wall_name

```fun
pub fun lot_wall_name(CityMaterial wall) str
```

## city_materials

```fun
pub fun city_materials(closure(str) str find) Result<Model, str>
```

A model holding the city's materials and no meshes: asphalt, paving,
brick, plaster and concrete, their textures found by `find` under
`assets/textures`, then glass, grass, bark and leaves. Cells are drawn
with them.
