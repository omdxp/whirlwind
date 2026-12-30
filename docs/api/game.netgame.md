<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# game.netgame

Games played together over a network: an authoritative server owns the
physics, every player's body and every crate, and each player's client
sends what it wants to do and mirrors the world from the server's
snapshots. A client moves its own player at once by predicting where the
server will put it, and draws everyone else a little behind the newest
snapshot, blended between the two around that moment.

A world cut into regions is shared by several servers, each moving the
players and crates in its own region. One that crosses a line into
another region is handed to that region's server, and each server keeps
what its neighbours move near the line as moving stand-ins, so nothing
walks through anything across it. A client stays connected to every
region near its player, sending each its inputs and drawing what each
sends, so a handover changes only which server moves it.

## TICK_SECONDS

```fun
pub const f64 TICK_SECONDS     = 1.0 / 30.0;
```

Snapshots a second.

## STEP_SECONDS

```fun
pub const f64 STEP_SECONDS     = 1.0 / 60.0;
```

Simulation steps a second.

## PLAYER_ID

```fun
pub const num PLAYER_ID        = 100000;
```

Network ids: crates by their place in the level, players above these by
their player number, and the scene's cars above those by their place
in the scene.

## RIDE_ID

```fun
pub const num RIDE_ID          = 200000;
```

## BROKEN_ID

```fun
pub const num BROKEN_ID        = 290000;
```

The scene's breakables: whether each has broken, by its place among
them, and each piece of one that has, `PIECES_EACH` ids a breakable.

## PIECE_ID

```fun
pub const num PIECE_ID         = 300000;
```

## PIECES_EACH

```fun
pub const num PIECES_EACH      = 64;
```

## GROUND_RADIUS

```fun
pub const f32 GROUND_RADIUS    = 200;
```

On a scene's terrain: how far around each player the server keeps the
ground in its physics world, and how finely; a client keeps its own
player's the same way, so it predicts where the server will hold it.

## GROUND_QUADS

```fun
pub const num GROUND_QUADS     = 64;
```

## GROUND_AHEAD

```fun
pub const f32 GROUND_AHEAD     = 4;
```

How far ahead a player's ground must be loaded for it to walk on.

## PLAYER_SPAN

```fun
pub const num PLAYER_SPAN      = 4096;
```

Player numbers each region gives out: region `k` numbers its players
from `k * PLAYER_SPAN`.

## HANDOVER

```fun
pub const f32 HANDOVER         = 2;
```

How far past a region's line a player or crate goes before it's handed
over, so one walking along the line isn't handed back and forth.

## STAND_IN_REACH

```fun
pub const f32 STAND_IN_REACH   = 6;
```

How near a neighbour's region what a server moves must be for the
neighbour to keep it as a stand-in, and how long a stand-in lasts
without news of it.

## STAND_IN_LASTS

```fun
pub const f64 STAND_IN_LASTS   = 0.5;
```

## REGION_REACH

```fun
pub const f32 REGION_REACH     = 60;
```

How near a region a client's player must be for the client to connect
to it, and how far away before it lets go.

## Say

```fun
pub enum Say {
  // A client to a server, reliably: u32 player number (`NO_PLAYER` for a
  // new player) and u32 token.
  Hello,
  // A client to every server it's connected to: where its player is
  // (three f32), then its last few inputs.
  Input,
  // A server to a client, reliably: u32 player number, u32 token, u8
  // region and where it spawns (three f32); this server moves its new
  // player.
  Welcome,
  // A server to a client, reliably: this server moves its player now.
  Owned,
  // A server to a client, reliably: u8 regions, then for each u8 known,
  // u32 address, u16 port and its 32-byte identity.
  Regions,
  // A server to a neighbour, reliably, on connecting: u8 its region.
  Neighbour,
  // A server to a neighbour, reliably: a player handed over: u32 number,
  // u32 token, its feet and velocity (three f32 each), u32 last input
  // applied, then the inputs it hadn't applied yet.
  HandPlayer,
  // A server to a neighbour, reliably: a crate handed over: u32 its place
  // in the level, where it is, its turn, velocity and spin.
  HandCrate,
  // A server to a neighbour: what it moves near the neighbour's region:
  // u16 players, each u32 number and its feet; u16 crates, each u32
  // place, where it is and its turn.
  StandIns,
  // A server to a neighbour, reliably: a car of the city handed over, as
  // `CitySim.write_car` writes it.
  HandCar,
  // A server to a neighbour, reliably: a walker handed over, as
  // `CitySim.write_person` writes them.
  HandPerson,
  // A server to a neighbour: the cars and walkers it moves near the
  // neighbour's region: u16 cars, then u16 walkers, each as handed over.
  CityNear,
  // A server to a neighbour, reliably: one of the scene's cars handed
  // over: u16 its place in the scene, then its state and driver as
  // players are sent them.
  HandRide,
  // A server to a neighbour, reliably: u16 a breakable, by its place among
  // the scene's, broke here; this server moves its pieces.
  Broke
}
```

What a message on the game channel is, its first byte.

## PlayerInput

```fun
pub compound PlayerInput {
  num  seq;
  Vec3 wish;
  flag jump;
  f32  throttle;
  f32  steer;
  flag brake;
  flag get_in;
}
```

What a player asked to do for one step, numbered in the order asked:
walking, which way and whether to jump; driving, the accelerator and
the wheel, each from -1 to 1, and the hand brake; and whether to get
into the nearest car or out of the one driven.

## walking

```fun
pub fun walking(num seq, Vec3 wish, flag jump) PlayerInput
```

Walking `wish` and jumping when `jump`, numbered `seq`.

## PeerRole

```fun
pub enum PeerRole {
  Unknown,
  Player,
  Neighbour
}
```

What a connection to a server is: not yet known, a player's client, or
a neighbouring region's server.

## Player

```fun
pub compound Player {
  num              number;
  num              token;
  // Its client's connection here, -1 until it has one.
  num              peer;
  // When it came, so one whose client never connects here is let go.
  f64              since;
  // On terrain, a player arrives before its walker exists: it's placed at
  // `spawn` once the ground there is loaded.
  flag             placed;
  Vec3             spawn;
  Vec3             arrive_velocity;
  Walker           walker;
  // The scene car it drives, or -1 walking.
  num              riding;
  Vec<PlayerInput> queue;
  // The input it's moving by, and the newest one received.
  PlayerInput      current;
  num              newest;
}
```

A player this server moves, and the inputs waiting to move it.

## write_ride

```fun
pub fun write_ride(ByteWriter* w, VehicleState s, num driver)
```

A car's state and driver as players are sent them.

## read_ride

```fun
pub fun read_ride(Blob b, VehicleState* s, num* driver) flag
```

## GameServer

```fun
pub compound GameServer {
  NetServer            net;
  ReplicationServer    rep;
  Vec<Peer>            peers;
  Vec<Player>          players;
  num                  seats;
  Vec<NetEvent>        events;
  f64                  next_send;
  // The regions the world is cut into, and which of them this server
  // moves; a link to each other region's server, by region.
  RegionMap            regions;
  num                  region;
  Vec<RegionLink>      links;
  // The level's crates: whether this server moves each, by its place in
  // the level, and when a neighbour last said where one it moves is.
  Vec<flag>            moves_crate;
  Vec<f64>             crate_seen;
  Vec<StandIn>         stand_ins;
  // The scene's cars, by their place in the scene.
  Vec<Ride>            rides;
  num                  rides_handed;
  // The scene's breakables, and whether each one's breaking is told to
  // the neighbours yet, by their place among them.
  Breakables           breaks;
  Vec<flag>            told;
  // The city's cars and walkers this server moves, the traffic nearest
  // the players standing in its world, and the players they mind; nil when
  // the scene's city has none.
  CitySim*             city;
  TrafficStandIns      traffic;
  Vec<Vec3>            minding;
  Vec<Obstacle>        obstacles;
  // Players handed over and taken in, and crates, cars and walkers
  // handed over.
  num                  handed;
  num                  taken;
  num                  crates_handed;
  num                  cars_handed;
  num                  people_handed;
  num                  next_player;
  Rand                 rng;
  // On a scene's terrain, the ground streamed around every player, and
  // where they are for it; nil without terrain.
  Terrain*             terrain;
  JobSystem*           workers;
  GroundStreamer*      ground;
  Vec<CellViewer>      viewers;
  num                  most_cells;
  f32                  sank;
  // Every player's body and pace, from the scene.
  f32                  body_height;
  f32                  body_radius;
  f32                  walk_speed;
  f32                  jump_speed;
  f32                  grip;
  // When listed in a directory: where, under what name, and how; nil
  // when not. Regions find each other there.
  DirectoryMatchmaker* mm;
  ServerListing        listing;
  str                  name;
  f64                  next_look;
  flag                 table_changed;
}
```

### GameServer.listen

```fun
pub listen(PhysicsEngine* p, Scene* scene, Vec<Block>* level, ByteWriter* w)
```

Takes in what arrived: players joining and leaving, their inputs, and
what neighbouring regions say.

### GameServer.step

```fun
pub step(PhysicsEngine* p, f32 dt)
```

Moves every walker and the world one step.

### GameServer.migrate

```fun
pub migrate(PhysicsEngine* p, Vec<Block>* level, ByteWriter* w)
```

Hands over every player and crate gone far enough past this region's
lines to the region it's in, once that region's server is linked.

### GameServer.publish

```fun
pub publish(PhysicsEngine* p, Vec<Block>* level, ByteWriter* w, f32 interest)
```

Puts every player and crate this server moves in this tick's snapshot
and sends it. Each player is sent what's within `interest` meters of
it; 0 sends everything.

### GameServer.list

```fun
pub list(str directory, str name) str
```

Lists the game in the directory at `directory` ("host:port") under
`name`, kept up to date as players join and leave; a region lists
itself under its region's name, and finds the other regions there.
Why it couldn't, or "".

### GameServer.serve

```fun
pub serve(
  PhysicsEngine* p,
  Scene*         scene,
  Vec<Block>*    level,
  ByteWriter*    w,
  f32            interest,
  flag           frozen
)
```

One step of the game: takes in what arrived, moves the world on unless
`frozen` and hands over what crossed into another region, sends a
snapshot when one is due, each player sent what's within `interest`
meters of it (0 for everything), and keeps the directory's listing
and the links to other regions current.

### GameServer.joined

```fun
pub joined() num
```

Players this server moves now.

### GameServer.linked

```fun
pub linked() flag
```

Whether every other region's server is linked.

### GameServer.close

```fun
pub close(PhysicsEngine* p)
```

Closes the server, taking its players and stand-ins out of the world
`p`.

## write_player

```fun
pub fun write_player(ByteWriter* w, Vec3 at, Vec3 velocity, num applied, num riding)
```

A player as replicated: where its feet are, how it's moving, the last
of its inputs the server has moved it by, and the scene car it drives,
or -1.

## read_riding

```fun
pub fun read_riding(Blob b) num
```

The scene car a replicated player drives, or -1.

## read_applied

```fun
pub fun read_applied(Blob b) num
```

## read_position

```fun
pub fun read_position(Blob b) Vec3
```

## read_velocity

```fun
pub fun read_velocity(Blob b) Vec3
```

## held

```fun
pub fun held(GroundStreamer* ground, Vec3 at, Vec3 wish) Vec3
```

`wish`, or standing still when the ground a step ahead of `at` hasn't
loaded yet: the same rule on the server and in a client's prediction.

## region_name

```fun
pub fun region_name(str name, num k) str
```

The name region `k` of the game `name` is listed under.

## crates_agree

```fun
pub fun crates_agree(GameServer* server, GameClient* client, Vec<Block>* level, num* compared) flag
```

True when every crate `server` moves that `client` is sent agrees, byte
for byte, with the server's; how many it compared goes in `compared`.

## city_agrees

```fun
pub fun city_agrees(GameServer* server, GameClient* client, num* compared) flag
```

True when every car and walker of the city that `client` is sent by
`server` agrees, byte for byte, with the server's; how many it compared
goes in `compared`.

## pieces_agree

```fun
pub fun pieces_agree(GameServer* server, GameClient* client, num* compared) flag
```

True when every broken piece that `client` is sent by `server` agrees,
byte for byte, with the server's; how many it compared goes in
`compared`.

## find_listed

```fun
pub fun find_listed(str directory, str name, ServerListing* out) str
```

Finds the game named `name` (or any, for "") in the directory at
`directory`, waiting up to a few seconds; for a world shared by regions,
any of its regions. Why it couldn't, or "".

## parse_host_port

```fun
pub fun parse_host_port(str text, NetAddr* out) str
```

"host:port" as an address; why it isn't one, or "".

## blend_player

```fun
pub fun blend_player(ReplicationClient* view, Moment m, num id, Vec3* at, Vec3* velocity) flag
```

Object `id` drawn `m.t` of the way between its two snapshots: where it
was and its velocity, for a player.

## read_crate

```fun
pub fun read_crate(Blob b, Vec3* at, Quat* turn)
```

## blend_crate

```fun
pub fun blend_crate(ReplicationClient* view, Moment m, num id, Vec3* at, Quat* turn) flag
```

A crate drawn between its two snapshots, its turn blended the short way
round.

## Predictor

```fun
pub compound Predictor {
  PhysicsEngine*  world;
  // On a scene's terrain, the ground around your player; nil without.
  Terrain*        terrain;
  JobSystem*      workers;
  GroundStreamer* ground;
  Vec<CellViewer> viewers;
  Walker          walker;
  flag            ready;
  // The snapshot last caught up with, and the region whose it was.
  num             known;
  num             known_region;
  // Added to where it's drawn, shrinking to nothing.
  Vec3            offset;
  // How far off the last correction found it, and the worst, in meters.
  f32             last_error;
  f32             worst_error;
  // Snapshots caught up with.
  num             caught_up;
  // Whether the player drives a car, as the server last said; its walker
  // waits meanwhile, and the car is predicted instead: which of the
  // scene's it is, driven in this world as the server will drive it.
  flag            riding;
  flag            has_car;
  num             car_index;
  Vehicle         car;
  // The traffic nearest the car as the servers last had it, standing in
  // this world as boxes for the car to meet as the server's meets it.
  Vec<BodyId>     traffic;
  Vec<CityPose>   traffic_seen;
  // The still breakables standing in this world, by their place among the
  // scene's breakables; each taken out once a server says it broke.
  Vec<num>        breakables;
  Vec<BodyId>     breakable_bodies;
}
```

Your own player, moved by your inputs at once instead of a round trip
later. It walks a copy of the level's still boxes in a world of its own,
on terrain the ground streamed around it, and each time a snapshot
arrives it goes back to where the server had it, then replays the
inputs the server hadn't moved it by yet. Where the replay lands
differs from where it was drawn only when the prediction was wrong;
that difference is eased out over a few frames rather than jumped.

### Predictor.advance

```fun
pub advance(PlayerInput input, f32 dt)
```

Moves by `input`, the one just sent, streaming the ground around it.

### Predictor.car_drawn

```fun
pub car_drawn(VehicleState* out) flag
```

The car this player drives as it's drawn: where it's predicted, the
last correction easing out; false when it walks.

### Predictor.reconcile

```fun
pub reconcile(GameClient* me)
```

Catches up with a newly arrived snapshot of `me`.

### Predictor.drawn_at

```fun
pub drawn_at(f32 dt) Vec3
```

Where to draw it, easing the last correction out.

### Predictor.close

```fun
pub close()
```

## predictor_open

```fun
pub fun predictor_open(Predictor* pr, Scene* scene) str
```

## DRAW_BEHIND

```fun
pub const f64 DRAW_BEHIND = 0.1;
```

How far behind the newest snapshot the world is drawn, in seconds.

## game_server_open

```fun
pub fun game_server_open(
  GameServer*    server,
  PhysicsEngine* p,
  Scene*         scene,
  Vec<Block>*    level,
  num            region,
  num            port,
  num            seats,
  NetConditions  link,
  num            seed
) str
```

Opens a server for `scene` on `port` (0 picks a free one), seating
`seats` players at most, moving region `region` of the regions the
scene is cut into. Its world `p` already holds `level`, the scene built
in it; the crates of other regions it keeps as their stand-ins. Every
connection is simulated through `link` on top of the real network, its
randomness from `seed`. Why it couldn't, or "".

## SeenPlayer

```fun
pub compound SeenPlayer {
  num  number;
  Vec3 at;
  Vec3 velocity;
  num  riding;
}
```

Another player as a client draws it, and the scene car it drives, or
-1.

## GameClient

```fun
pub compound GameClient {
  Vec<RegionView*> views;
  // Which of `views` moves this client's player, -1 until welcomed.
  num              owner;
  num              number;
  num              token;
  RegionMap        regions;
  Vec<RegionPlace> places;
  // Where its player was last sent as being, kept while it's between
  // servers; false before it was ever sent.
  flag             located;
  Vec3             at;
  NetConditions    link;
  num              seed;
  ByteWriter       out;
  Vec<PlayerInput> sent;
  // The next input's number.
  num              next_seq;
}
```

A player's client: its connections to the regions near its player, the
world as each last sent it, and the inputs it has sent, newest last.

### GameClient.view_of

```fun
pub view_of(num k) ReplicationClient*
```

The view of region `k`'s server, or nil when not connected to it.

### GameClient.owner_view

```fun
pub owner_view() ReplicationClient*
```

The view of the server moving this client's player, or nil.

### GameClient.owner_region

```fun
pub owner_region() num
```

The region moving this client's player, or -1.

### GameClient.link

```fun
pub link() Link*
```

The link to the server moving this client's player, or to the first
one it joined before then.

### GameClient.traffic

```fun
pub traffic() NetTraffic
```

What every connection has carried.

### GameClient.update

```fun
pub update()
```

Takes in what each server said, and connects to regions near its
player and lets go of those far from it.

### GameClient.connected

```fun
pub connected() flag
```

Whether a server has taken this client's player in.

### GameClient.number_shown

```fun
pub number_shown() num
```

This client's player number, counting from 1, or 0 before it has one.

### GameClient.me

```fun
pub me() Option<Blob>
```

This client's own player as the server moving it last sent it, once
it has.

### GameClient.others

```fun
pub others(Vec<SeenPlayer>* out)
```

Every other player each server sent, drawn between its snapshots
around a moment `DRAW_BEHIND` in the past, each once.

### GameClient.riding

```fun
pub riding() num
```

The scene car this client's player drives, or -1.

### GameClient.broken

```fun
pub broken(num i) flag
```

Whether breakable `i`, by its place among the scene's, has broken, as
any server says.

### GameClient.piece

```fun
pub piece(num i, num k, Vec3* at, Quat* turn) flag
```

Piece `k` of breakable `i` drawn between its snapshots, from the
server moving it; false when none sends it.

### GameClient.ride_now

```fun
pub ride_now(num k, VehicleState* out) flag
```

Scene car `k` as the server moving this client's player sent it last;
false when it didn't.

### GameClient.ride

```fun
pub ride(num k, VehicleState* out, num* driver) flag
```

Scene car `k` drawn between its snapshots, from whichever server
moves it, and who drives it; false when none sends it.

### GameClient.city_poses_now

```fun
pub city_poses_now(num first, Vec<CityPose>* out)
```

Every car (`first` of `CAR_ID`) or walker (`PERSON_ID`) of the city
where each server last had it, each once.

### GameClient.city_poses

```fun
pub city_poses(num first, Vec<CityPose>* out)
```

Every car (`first` of `CAR_ID`) or walker (`PERSON_ID`) of the city
each server sent, drawn between its snapshots around a moment
`DRAW_BEHIND` in the past, each once.

### GameClient.crate

```fun
pub crate(num i, Vec3* at, Quat* turn) flag
```

Crate `i` drawn between its snapshots, from whichever server moves
it; false when none sends it.

### GameClient.send

```fun
pub send(Vec3 wish, flag jump)
```

Sends `wish` and `jump` as the next input, with the few before it, so
one lost costs nothing, to every server it's connected to: the one
moving its player moves it by them, and the rest keep them in case
it's handed to them.

### GameClient.send_input

```fun
pub send_input(PlayerInput input)
```

Sends `input` as the next input, its number given here, as `send`
sends one: for driving as well as walking.

### GameClient.close

```fun
pub close()
```

## game_client_open

```fun
pub fun game_client_open(GameClient* c, Scene* scene, NetAddr at, NetConditions link, num seed) str
```

Joins the server at `at` with a new player, in a world cut into
`scene`'s regions; the connection simulated through `link` on top of the
real network, its randomness from `seed`. Why it couldn't, or "".

## game_client_open_pinned

```fun
pub fun game_client_open_pinned(GameClient* c, Scene* scene, NetAddr at, u8* identity) str
```

Joins the server at `at` only if it proves it holds `identity`, the key
a directory listed it under. Why it couldn't, or "".

## RegionHost

```fun
pub compound RegionHost {
  PhysicsEngine* p;
  Vec<Block>     level;
  GameServer     server;
}
```

One region's server, in a physics world of its own holding the scene.

## WorldHost

```fun
pub compound WorldHost {
  Vec<RegionHost*> hosts;
  DirectoryServer* directory;
  ByteWriter       w;
}
```

The servers one program runs for a world played together: every
region's, or one region's when servers share the world between them,
and a directory of its own for its regions to find each other when it
runs several and was given none.

### WorldHost.close

```fun
pub close()
```

Closes every server and the directory.

### WorldHost.serve

```fun
pub serve(Scene* scene, f32 interest, flag frozen)
```

One step of every server, as `GameServer.serve` takes one.

### WorldHost.port

```fun
pub port() num
```

The port players join on: the first server's.

### WorldHost.joined

```fun
pub joined() num
```

Players moved by these servers now.

### WorldHost.handed

```fun
pub handed() num
```

Players handed from one region to another by these servers.

### WorldHost.city_handed

```fun
pub city_handed() num
```

Cars and walkers of the city handed from one region to another.

### WorldHost.crates_handed

```fun
pub crates_handed() num
```

Crates handed from one region to another by these servers.

### WorldHost.linked

```fun
pub linked() flag
```

Whether every server is linked to every other region's.

## world_host_open

```fun
pub fun world_host_open(
  WorldHost*    wh,
  Scene*        scene,
  num           region,
  num           port,
  num           seats,
  NetConditions link,
  num           seed,
  str           directory,
  str           name
) str
```

Opens the servers for `scene` in `wh`: region `region`'s, or every
region's for -1, the first on `port` (0 picks free ones) and the rest on
the ports after it, each seating `seats`. Each connection is simulated
through `link`, its randomness from `seed`. Listed in `directory`
("host:port") under `name` when it isn't "", or in a directory of its
own when it runs several regions. Why it couldn't, or "".

## PlayerSlots

```fun
pub compound PlayerSlots {
  // The player number in each slot, `NO_PLAYER` for none.
  Vec<num> numbers;
}
```

Gives each player a client sees a small slot of its own, for what the
client keeps per player, such as an animator and which way it faces.

### PlayerSlots.slot

```fun
pub slot(num number) num
```

The slot of player `number`, a free one if it had none, or -1 when
every slot is taken.

### PlayerSlots.keep

```fun
pub keep(Vec<SeenPlayer>* seen)
```

Frees the slots of players not in `seen`.

### PlayerSlots.free

```fun
pub free()
```

## player_slots

```fun
pub fun player_slots(num count) PlayerSlots
```

`count` slots, all free.
