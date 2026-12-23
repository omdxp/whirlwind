<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.net_host

The transport this build sends packets through. The network layer holds
a `NetTransport*` and calls it directly: the adapter is chosen here, at
build time, so the many small sends and receives of a frame pay no
dispatch through the `Transport` shape. Each adapter still implements
that shape, so the compiler checks it keeps the contract, and switching
to the simulator, or another transport, is changing this alias.

## NetTransport

```fun
pub als NetTransport = SimTransport;
```

## net_open

```fun
pub fun net_open(NetTransport* out, num port) str
```

Opens the transport on `port` (0 picks a free one) as good as the link
underneath. Why it failed, or "".

## net_open_with

```fun
pub fun net_open_with(NetTransport* out, num port, NetConditions conditions, num seed) str
```

Opens it on `port` as bad as `conditions`, `seed` choosing which packets
suffer. Why it failed, or "".

## net_wait

```fun
pub fun net_wait(NetTransport* t, raw* buf, num cap, f64 seconds) Option<Datagram>
```

Waits up to `seconds` for a packet on `t`, for tests and tools; a game
loop calls `receive` once a frame instead.
