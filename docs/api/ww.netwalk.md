<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# ww.netwalk

`ww netwalk`: players walking one level together over a bad network. An
authoritative server owns the physics: every player's walker and every
crate. Each player's client sends what it wants to do, and mirrors the
world from the server's snapshots. Here the players are bots touring the
level, all in one process, talking over a simulated connection with as
much latency and loss as asked for. Once they stop, the crates get two
seconds to settle; then the world stops and the network runs on for one
more, after which every client must agree with the server, byte for
byte, on where each crate ended up.

## NetWalkStats

```fun
pub compound NetWalkStats {
  num frames;
  num players;
  // Players the server let in.
  num joined;
  num crates;
  // Clients whose crates match the server's, byte for byte.
  num agreed;
  // Tour stops all the bots reached between them.
  num reached;
  // Crates still moving when the world stopped.
  num moving;
  // With a window: snapshots your predicted player caught up with, and
  // how far off the worst correction found it, in centimeters.
  num caught_up;
  num worst_cm;
  // On terrain: the most cells of ground the server had loaded at once,
  // of how many the world has, and the deepest any player sank into it,
  // in centimetres.
  num ground_cells;
  num world_cells;
  num sank_cm;
  // The regions the world is cut into, and how many times a player was
  // handed from one region's server to another's.
  num regions;
  num handed;
  num crates_handed;
  // The city's cars and walkers: how many the servers moved, handed from
  // one region to another, and the fewest any client was sent and agreed
  // with the servers on; and the clients that agreed on all they were sent.
  num city;
  num city_handed;
  num city_seen;
  num city_agreed;
  // How far the driving bot drove, in metres, and how many times its car
  // was handed from one region's server to another's.
  f32 drove;
  num rides_handed;
  // What in the scene breaks, what the servers broke, and the clients
  // that agreed on every piece they were sent.
  num breakables;
  num broken;
  num pieces_agreed;
  str error;
}
```

## MAX_PLAYERS

```fun
pub const num MAX_PLAYERS = 16;
```

The most players a run draws or seats.

## NetWalkSetup

```fun
pub compound NetWalkSetup {
  // Run the server here, on `port` (0 picks a free one), with `seats`
  // players at most. Otherwise join the one at `address` ("host:port").
  flag host;
  num port;
  num seats;
  str address;
  // Clients this process runs: the first is the one a window shows.
  num clients;
  // Simulated on every connection here, on top of the real network.
  f64 latency;
  f64 loss;
  str scene_path;
  // When hosting: meters around each player it's sent the world within;
  // 0 sends it everything.
  f32 interest;
  // A directory ("host:port") to list the game on when hosting, or to
  // find it through when joining; "" for none. `name` is the game's name
  // there: what a host lists, what a joiner looks for ("" takes the
  // first listed).
  str directory;
  str name;
  // The first bot drives the scene's first car rather than touring.
  flag drive;
}
```

How a run is set up: whether this process hosts the server, and how
many clients it runs.

## run_netwalk

```fun
pub fun run_netwalk(
  num players,
  num frames,
  f64 latency,
  f64 loss,
  str scene_path,
  flag drive
) NetWalkStats
```

Runs `players` bots for `frames` frames over a connection taking
`latency` seconds each way and losing `loss` of its packets, the first
driving the scene's first car when `drive`, then lets the world settle
and checks every client agrees with the server.

## run_netwalk_window

```fun
pub fun run_netwalk_window(
  NetWalkSetup setup,
  num frames,
  flag uncapped,
  str shot
) NetWalkStats
```

Runs `players` players in a window, the first steered with WASD (until
then it tours like the rest), drawn as its client sees the world.

## run_directory

```fun
pub fun run_directory(num port, f64 seconds) str
```

Runs a directory on `port` for `seconds` (0 for as long as it's left
running), printing each change in what's listed.
