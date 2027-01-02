<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.connection

Connections over a `Transport`: a server accepting up to a fixed number
of clients, and a client joining one. Each side learns which of its
packets arrived from the acknowledgements riding on every packet the
other sends, and measures the round trip from them. A peer heard from
for none of `NET_TIMEOUT` seconds is gone.

Every packet starts with a header:

u32 protocol   which game and version this is, so strangers are ignored
u8  kind       connect, accept, deny, data, keepalive, disconnect or
reliable
u16 sequence   this packet's number
u16 ack        the newest packet number heard from the other side
u32 ack_bits   which of the 32 before `ack` were heard too

Encryption: the client's connect request carries an X25519 public key,
and the server's accept carries its own, made for that connection. Each
side derives a key per direction from the secret they then share, and
every packet after that, but for the handshake's own, is sealed with
AES-256-GCM: its payload encrypted, its header authenticated, under a
nonce made from a counter that never repeats. A packet that fails the
check, or comes unsealed on a sealed link, is dropped.

The server also holds a lasting identity key, and both sides mix a
second agreement into the keys: the client's one-time key with the
server's identity. A client that knows that identity ahead (pinned,
from a matchmaking service or an earlier visit) uses it rather than
what the server says, so only the real server can make keys that
match. A client counts as connected only once the server's first
sealed packet opens, so an impostor never gets that far.

Both sides call `update` once a frame: it reads what arrived, reports
it as events, resends what wasn't acknowledged, keeps quiet connections
alive and drops dead ones.

Messages go two ways. `send` puts one in a packet of its own, which may
be lost: right for state sent again every frame anyway. `send_reliable`
queues it until a packet carrying it is acknowledged, resending it a
little after each round trip, and the other side receives reliable
messages exactly once and in the order they were sent. A reliable
message too big for one packet, up to `MAX_RELIABLE` bytes, goes in
pieces, each sent reliably and joined back on arrival.

Unreliable messages travel on a channel, a number from 0 to 255 the
event carries, so the engine's own traffic (replication, on
`CHANNEL_REPLICATION`) and the game's (channel 0 by default) don't mix.

## NET_PROTOCOL

```fun
pub const num NET_PROTOCOL    = 0x57574E31;
```

"WWN1": Whirlwind networking, first version.

## NET_TIMEOUT

```fun
pub const f64 NET_TIMEOUT     = 5;
```

Seconds without a packet before a peer counts as gone.

## CHANNEL_GAME

```fun
pub const num CHANNEL_GAME    = 0;
```

The channel `send` uses.

## CHANNEL_REPLICATION

```fun
pub const num CHANNEL_REPLICATION = 255;
```

The channel replication snapshots and their acknowledgements use.

## MAX_RELIABLE

```fun
pub const num MAX_RELIABLE    = 262144;
```

The biggest reliable message, sent in pieces of `PIECE` bytes.

## NetEventKind

```fun
pub enum NetEventKind {
  // A client joined (on the server), or this client got in.
  Connected,
  // A peer left, timed out, or (on a client) the server was full or
  // never answered.
  Disconnected,
  // A message arrived; its bytes are in `data`.
  Message
}
```

## NetEvent

```fun
pub compound NetEvent {
  NetEventKind kind;
  // Which client, on the server; always 0 on a client.
  num          peer;
  // A message's bytes, owned by the event.
  u8*          data;
  num          len;
  // Sent with `send_reliable`.
  flag         reliable;
  // The channel an unreliable message came on; `CHANNEL_GAME` for
  // reliable ones.
  num          channel;
}
```

## net_events_clear

```fun
pub fun net_events_clear(Vec<NetEvent>* events)
```

Frees the messages `events` hold and empties it for the next frame.

## NetTraffic

```fun
pub compound NetTraffic {
  num packets_out;
  num packets_in;
  num bytes_out;
  num bytes_in;
}
```

What the network has carried so far, in packets and bytes each way.

### NetTraffic.plus

```fun
pub plus(NetTraffic other) NetTraffic
```

`self` and `other` together.

## net_traffic_none

```fun
pub fun net_traffic_none() NetTraffic
```

Nothing carried yet.

## Link

```fun
pub compound Link {
  NetAddr           addr;
  flag              up;
  f64               last_heard;
  f64               last_sent;
  num               next_seq;
  // The newest sequence heard from the peer, and which of the 32 before
  // it were heard too.
  num               remote_seq;
  num               remote_bits;
  flag              heard_any;
  // When each recent packet was sent, by sequence modulo the window, and
  // whether the peer has acknowledged it.
  f64[SENT_WINDOW]  sent_at;
  num[SENT_WINDOW]  sent_seq;
  flag[SENT_WINDOW] acked;
  // Round trip, smoothed, in seconds.
  f64               rtt;
  // Packets the peer acknowledged, of those sent.
  num               delivered;
  num               sent;
  // Everything sent and heard so far, in packets and bytes, as the
  // network carried them.
  num               packets_out;
  num               packets_in;
  num               bytes_out;
  num               bytes_in;
  // Reliable messages, once the link is up; nil before.
  Reliable*         rel;
  // Keys, once the handshake has given them; nil before.
  Secure*           sec;
  // Flow control: whether the link is congested, since when conditions
  // were last bad or it last changed, and how long good conditions must
  // last before it eases off again.
  flag              congested;
  f64               flow_since;
  f64               recover_after;
}
```

One side of a link to a peer.

### Link.traffic

```fun
pub traffic() NetTraffic
```

What this link has carried.

### Link.round_trip

```fun
pub round_trip() f64
```

Seconds a packet takes there and back, smoothed.

### Link.recent_loss

```fun
pub recent_loss(f64 now) f64
```

The share of recent packets that never arrived: those sent between a
quarter second and a second and a quarter ago, old enough that an
acknowledgement would be in by now.

### Link.is_congested

```fun
pub is_congested() flag
```

True while the link is congested: send less down it.

## NetServer

```fun
pub compound NetServer {
  NetTransport   transport;
  // One per slot; a slot whose link isn't up is free.
  Vec<Link>      clients;
  num            max_clients;
  ByteWriter     out;
  u8[MAX_PACKET] buf;
  // A received packet's payload, opened.
  u8[MAX_PACKET] plain;
  // Its lasting identity, which clients may know ahead.
  X25519Key      identity;
}
```

A server: listens on a port and keeps a link to each client.

### NetServer.port

```fun
pub port() num
```

### NetServer.set_identity

```fun
pub set_identity(X25519Key identity)
```

Takes `identity` as this server's lasting identity in place of the
one it made, so clients that pinned it before recognise it again.
Set it before any client connects.

### NetServer.identity_public

```fun
pub identity_public() u8*
```

The identity's public value, 32 bytes, for clients to pin.

### NetServer.traffic

```fun
pub traffic() NetTraffic
```

What the links to every client, connected now or not yet replaced,
have carried.

### NetServer.connected

```fun
pub connected() num
```

How many clients are connected.

### NetServer.link

```fun
pub link(num peer) Link*
```

The link to client `peer`, for its round trip and delivery counts.

### NetServer.update

```fun
pub update(Vec<NetEvent>* events)
```

Reads what arrived and reports it in `events`, keeps quiet links alive
and drops dead ones. Call once a frame.

### NetServer.send

```fun
pub send(num peer, raw* data, num len) flag
```

Sends the `len` bytes at `data` to client `peer` as one message. It
may be lost; false when it's too big for a packet or `peer` isn't
connected.

### NetServer.send_on

```fun
pub send_on(num peer, num channel, raw* data, num len) flag
```

`send` on `channel`.

### NetServer.send_reliable

```fun
pub send_reliable(num peer, raw* data, num len) flag
```

Queues the `len` bytes at `data` for client `peer`, to arrive once
and in order however many packets are lost; false when `peer` isn't
connected, too many are waiting, or it's too big for a packet.

### NetServer.let_go

```fun
pub let_go(num peer)
```

Tells client `peer` goodbye and lets go of it. It may connect again.

### NetServer.close

```fun
pub close()
```

Tells every client goodbye and closes the port.

## net_server_open

```fun
pub fun net_server_open(NetServer* out, num port, num max_clients) str
```

Opens a server for up to `max_clients` on `port` (0 picks a free one)
in `out`. Why it failed, or "".

## net_server_open_with

```fun
pub fun net_server_open_with(
  NetServer*    out,
  num           port,
  num           max_clients,
  NetConditions conditions,
  num           seed
) str
```

`net_server_open` over a network as bad as `conditions`, for tests.

## NetClient

```fun
pub compound NetClient {
  NetTransport   transport;
  Link           server;
  // Asked to connect and not yet answered.
  flag           joining;
  f64            joining_since;
  // The slot the server gave this client.
  num            slot;
  ByteWriter     out;
  u8[MAX_PACKET] buf;
  // A received packet's payload, opened.
  u8[MAX_PACKET] plain;
  // The server's identity: pinned ahead when `pinned`, otherwise as the
  // server gave it.
  u8[32]         server_identity;
  flag           pinned;
  // Keys made from the server's accept, awaiting its first sealed packet.
  flag           accepted;
}
```

A client: joins one server.

### NetClient.traffic

```fun
pub traffic() NetTraffic
```

What the link to the server has carried.

### NetClient.connected

```fun
pub connected() flag
```

True once the server has let this client in, until it leaves.

### NetClient.lost

```fun
pub lost() flag
```

True once the server has gone, or never let this client in.

### NetClient.server_identity

```fun
pub server_identity() u8*
```

The server's identity's public value, 32 bytes: the one pinned, or
once connected the one the server gave, to pin for next time.

### NetClient.link

```fun
pub link() Link*
```

### NetClient.update

```fun
pub update(Vec<NetEvent>* events)
```

Reads what arrived and reports it in `events`, keeps asking to join
until answered, and keeps the link alive. Call once a frame.

### NetClient.send

```fun
pub send(raw* data, num len) flag
```

Sends the `len` bytes at `data` to the server as one message. It may
be lost; false when it's too big for a packet or this client isn't
connected.

### NetClient.send_on

```fun
pub send_on(num channel, raw* data, num len) flag
```

`send` on `channel`.

### NetClient.send_reliable

```fun
pub send_reliable(raw* data, num len) flag
```

Queues the `len` bytes at `data` for the server, to arrive once and
in order however many packets are lost; false when not connected, too
many are waiting, or it's too big for a packet.

### NetClient.close

```fun
pub close()
```

Tells the server goodbye and closes the port.

## net_client_open

```fun
pub fun net_client_open(NetClient* out, NetAddr server) str
```

Opens a client in `out` and starts joining the server at `server`. Why
it couldn't, or "".

## net_client_open_pinned

```fun
pub fun net_client_open_pinned(NetClient* out, NetAddr server, u8* identity) str
```

`net_client_open`, joining only the server whose identity's public
value is the 32 bytes at `identity`: anyone else at that address never
gets the client connected.

## net_client_open_pinned_with

```fun
pub fun net_client_open_pinned_with(
  NetClient*    out,
  NetAddr       server,
  u8*           identity,
  NetConditions conditions,
  num           seed
) str
```

`net_client_open_pinned` over a network as bad as `conditions`, for
tests.

## net_client_open_with

```fun
pub fun net_client_open_with(
  NetClient*    out,
  NetAddr       server,
  NetConditions conditions,
  num           seed
) str
```

`net_client_open` over a network as bad as `conditions`, for tests.
