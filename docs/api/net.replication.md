<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.replication

Replication: the server's view of the shared world, mirrored on every
client. Game code gives each replicated object a network id and, each
network tick, its state as bytes (written with `std.bytes`); the client
reads the same bytes back. What the bytes mean stays with the game.

The server sends each client a snapshot every tick, but only what
changed since the last snapshot that client acknowledged, plus what was
removed. The client rebuilds the whole state from that snapshot and the
one it was measured against, keeps the last few, and acknowledges each.
A lost snapshot costs nothing but freshness: the next one is measured
against a snapshot the client is known to have.

A snapshot is sent in as many parts as it takes, up to `MAX_PARTS`
packets, each a message on `CHANNEL_REPLICATION`:

u32 tick       this snapshot's number
u32 baseline   the snapshot it's measured against, or NO_BASELINE
u8 part        which part this is, from 0
u8 parts       how many parts the snapshot has
u16 removed    then that many u32 ids
u16 changed    then that many: u32 id, u16 length, that many bytes

The client takes a snapshot in once every part has arrived, and the
acknowledgement back is just the u32 tick. What doesn't fit waits for
the next snapshot, the objects nearest the client going first.

Interest: an object given a place with `place` reaches a client only
while it's within that client's radius of its focus (`focus`), or the
object's own reach when it has one; out of it, the object is removed on
that client, and comes back when it's near again. It must come a little
closer to appear than it went to vanish, so one hovering at the edge
doesn't flicker. Objects without a place reach every client, as does
everything else for a client without a focus.

## MAX_PARTS

```fun
pub const num MAX_PARTS     = 8;
```

The most packets one snapshot is sent in.

## Blob

```fun
pub compound Blob {
  num id;
  u8* data;
  num len;
}
```

One replicated object's state: its network id and bytes.

## ReplicationServer

```fun
pub compound ReplicationServer {
  num             tick;
  Snapshot        current;
  Vec<PeerView>   peers;
  // Placed objects, by id.
  Vec<Placed>     places;
  // A snapshot's parts as they're written.
  Vec<ByteWriter> outs;
  // The size of the last snapshot sent to each client, for tests and tools.
  Vec<num>        last_size;
}
```

### ReplicationServer.place

```fun
pub place(num id, Vec3 at)
```

Gives object `id` a place, so only clients near it are sent it.

### ReplicationServer.place_within

```fun
pub place_within(num id, Vec3 at, f32 reach)
```

Gives object `id` a place and a reach of its own: it's sent to
clients whose focus is within `reach` of it, whatever their radius.

### ReplicationServer.focus

```fun
pub focus(num peer, Vec3 at, f32 radius)
```

Sends client `peer` only placed objects within `radius` of `at`; a
radius of 0 sends it everything.

### ReplicationServer.mute

```fun
pub mute(num peer, flag muted)
```

Sends client `peer` nothing while `muted`, as for a connection that
isn't a player's; a client joining or leaving starts unmuted.

### ReplicationServer.set

```fun
pub set(num id, raw* data, num len)
```

Sets object `id`'s state to the `len` bytes at `data`.

### ReplicationServer.get

```fun
pub get(num id) Option<Blob>
```

Object `id`'s current state, or none.

### ReplicationServer.remove

```fun
pub remove(num id)
```

Takes object `id` out of the world.

### ReplicationServer.absorb

```fun
pub absorb(Vec<NetEvent>* events)
```

Takes acknowledgements out of `events`, and starts a joining or
leaving client's view over. Call after `server.update`.

### ReplicationServer.last_sent_bytes

```fun
pub last_sent_bytes() num
```

The size of the snapshots last sent, added up over every client, in
bytes.

### ReplicationServer.objects

```fun
pub objects() num
```

How many objects the world being replicated holds.

### ReplicationServer.send

```fun
pub send(NetServer* server)
```

Sends this tick's snapshot to every connected client, every third one
to a client whose link is congested, and moves on to the next tick.
Call at the network rate.

### ReplicationServer.free

```fun
pub free()
```

## replication_server

```fun
pub fun replication_server(num max_clients) ReplicationServer
```

Replication for a server of up to `max_clients`.

## Moment

```fun
pub compound Moment {
  num older;
  num newer;
  f32 t;
}
```

Where between two snapshots to draw: `t` of the way from `older` to
`newer`. Both are -1 before any snapshot arrived; `newer` is `older`
when there's nothing later yet.

## ReplicationClient

```fun
pub compound ReplicationClient {
  History    got;
  // The parts of the snapshot arriving now, by part, and its tick, or -1.
  num        gathering;
  Vec<Blob>  parts;
  // The newest snapshot rebuilt, or -1 before any.
  num        latest;
  // When the newest arrived, by the monotonic clock, and its size as sent.
  f64        latest_at;
  num        last_bytes;
  ByteWriter out;
}
```

### ReplicationClient.absorb

```fun
pub absorb(NetClient* client, Vec<NetEvent>* events)
```

Takes snapshots out of `events`, rebuilds each and acknowledges it.
Call after `client.update`.

### ReplicationClient.objects

```fun
pub objects() num
```

How many objects the newest snapshot holds, 0 before any.

### ReplicationClient.moment

```fun
pub moment(f64 tick_seconds, f64 behind) Moment
```

Which snapshots to draw from `behind` seconds in the past, when the
server sends one every `tick_seconds`. Drawing a little behind the
newest, between two snapshots, keeps motion smooth while snapshots
arrive unevenly and some never do; 0.1 seconds suits most links.

### ReplicationClient.get_at

```fun
pub get_at(num tick, num id) Option<Blob>
```

Object `id`'s state in the snapshot of `tick`, or none when it wasn't
there or the snapshot is gone.

### ReplicationClient.tick

```fun
pub tick() num
```

The newest snapshot's tick, or -1 before any arrived.

### ReplicationClient.count

```fun
pub count() num
```

How many objects the newest snapshot holds.

### ReplicationClient.at

```fun
pub at(num i) Blob
```

The `i`th object of the newest snapshot, in id order.

### ReplicationClient.get

```fun
pub get(num id) Option<Blob>
```

Object `id`'s state in the newest snapshot, or none.

### ReplicationClient.free

```fun
pub free()
```

## replication_client

```fun
pub fun replication_client() ReplicationClient
```
