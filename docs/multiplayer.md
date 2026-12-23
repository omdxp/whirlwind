# Playing together

Any game is played together the same way it's played alone: the runtime
does the networking, and gameplay doesn't change. A server owns the
world: it steps the physics, moves every player from what their game
sends it, and sends each player snapshots of what's near them. Each
player's game moves its own player at once, predicting where the server
will put it and correcting when it hears back, and draws everyone and
everything else from the snapshots, smoothed between them.

## Hosting, joining and serving

In a game's directory:

| Command | What it does |
|---|---|
| `ww run -host` | Plays the game and hosts it for others, on port 4040. |
| `ww run -join HOST:PORT` | Joins a game hosted or served at that address. |
| `ww serve` | Runs the game's dedicated server: the same scene served with no window. |

`-port N` changes the port and `-seats N` how many players it takes (8),
for both a host and a server; past that, players are turned away.
`ww serve -seconds N` stops the server after N seconds.

A packaged game runs the same way: its game with `-host` or `-join`, and
its server program, `NAME_server`, with no window.

## Directories

```sh
ww directory
ww serve -directory HOST:4050 -name "hop on the hill"
ww run -directory HOST:4050 -name "hop on the hill"
```

`ww directory` lists hosted games, on port 4050 (`-port`). A host or
server given `-directory HOST:PORT` lists itself there under `-name`, and
a player given a directory and no address joins the game listed under
that name, or the first listed. The directory hands players the server's
identity with its address, and the player's game reaches only a server
holding it.

## What the connection does

- Connections are encrypted: a key agreed per connection with X25519 at
  the handshake, mixed with the server's lasting key so a player who knows
  it reaches only the real server, and AES-256-GCM on every packet after.
- Messages are sent unreliably or reliably, the reliable ones delivered
  once and in order however many packets are lost, up to 256 KB, sent in
  pieces.
- Snapshots carry only what changed since the snapshot the player last
  acknowledged, and only what's near them, nearest first, over several
  packets when they must.
- A slow or lossy link is sent fewer snapshots until it recovers.

Two modules are there for games that need them. `lagcomp` keeps where
everything was, so a server judges a shot where things stood when the
shooter saw them, rewinding no further than a set limit. `rollback` is for
small competitive games whose simulation the engine controls end to end:
every player's inputs run in lockstep, late ones guessed, and the game
replayed from the first wrong guess when the real ones arrive.

`ww netwalk` checks all of it: players walking a level together over a
simulated link with latency and loss, every client checked to agree with
the server.

## Regions

```toml
[regions]
x = [30.0]
z = [25.0]
```

A scene cut into regions is shared by a server for each, each in a
physics world of its own. A player, crate or car crossing a line is
handed to the next region's server, a car with its driver, and each
server keeps what's near its lines of its neighbours' as moving
stand-ins, so things push against each other across a line. A player's
game stays connected to the regions near it, so crossing costs a few
centimetres of correction.

A host serves every region itself. `ww serve -region N -directory
HOST:PORT` serves region N alone, finding the servers of the others in
the directory, so each can run on a machine of its own.

Played together, a city's traffic and people move on the servers, each in
its region's, so every player sees the same city, and it stops for all of
them. A scene's parked cars are the servers' too: any player gets in and
drives, predicted on their own machine. Things that break break on the
servers, and every player sees the same pieces.

## Bots

`ww host -bots N` fills seats with players that tour the level by
themselves, as `ww netwalk` does without `-window`.
