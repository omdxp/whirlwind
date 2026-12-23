# Worlds

## Streaming

`cells` cuts a world into square cells that load round any number of
viewers, nearest first, and are freed only once every viewer is past a
margin, so a cell at the edge doesn't load and free over and over. Cells
are built on worker threads and uploaded a few a frame, so loading never
holds up a frame. Played together, the server keeps the cells round every
player loaded, and each player's game streams its own.

## Ground

A scene's `[terrain]` is rolling ground from fractal noise, the same on
every machine, in tiles whose edges meet exactly in height and lighting
(`terrain`). Cells round the player load in full, with heightfield
colliders in the physics world; the rest stand in as coarse ground with
skirts hiding where fine and coarse meet, so the view reaches the world's
edge (`terrain_view`). `ww openworld` crosses 4 km of it.

## Cities

A scene's `[city]` grows a city from a seed (`citygen`):

- streets at varied spacings with avenues among them, kerbed pavements
  with lamp posts and trees;
- blocks cut into lots along their frontages, a building on each, taller
  toward the middle, of brick, plaster or concrete with glazed windows;
- about one block in eleven grown as a park.

Any cell of it is built on its own, so a city of any size streams round
the player (`city_view`), bare boxes standing in for what isn't loaded so
the skyline reaches the edge. Its ground, pavements, buildings and trees
stand in the physics world. Each `[[lot]]` in the scene edits a lot by
hand, and the editor edits lots by clicking them, rebuilding only the
cells they change. `ww city` stands in two kilometres of one.

## Traffic and crowds

- **Traffic** (`traffic`): cars keep to the right-hand lane of a road
  network the city's streets make, follow by the Intelligent Driver Model,
  stop at signals and turn at crossings, yielding as they merge.
- **Crowds** (`crowd`): people walk the pavements round blocks and cross on
  the green.
- **Level of detail**: near a viewer, cars and people mind each other and
  the player; further out, they step less often, so thousands cost
  little. `ww city` runs 5,000 cars and 10,000 people.

A scene's `[city]` sets `cars` and `people`. Played alone, they move on
the player's machine (`city_life`); played together, on the servers
(`city_sim`), each region's in its server, so every player sees the same
city, and the nearest traffic cars stand in the physics world as moving
bodies the player's car can hit.
