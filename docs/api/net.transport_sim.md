<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.transport_sim

The `Transport` adapter that makes a good network bad on purpose: each
packet sent waits `latency` seconds, give or take `jitter`, before it
goes, and `loss` of them never go at all. Late packets overtake each
other as jitter says, the way they do across the internet. Every scene
that plays over the network is tested through it, so it holds up away
from a fast local link.

## NetConditions

```fun
pub compound NetConditions {
  // Seconds each packet takes to go.
  f64 latency;
  // Seconds either side of `latency` a packet may take instead.
  f64 jitter;
  // The share of packets lost, from 0 to 1.
  f64 loss;
}
```

How bad the network is.

## net_perfect

```fun
pub fun net_perfect() NetConditions
```

A network as good as the link underneath.

## SimTransport

```fun
pub compound SimTransport {
  UdpTransport  link;
  NetConditions conditions;
  Rand          rng;
  Vec<Delayed>  waiting;
}
```

### SimTransport.send

```fun
pub send(NetAddr to, raw* data, num len) flag
```

### SimTransport.receive

```fun
pub receive(raw* buf, num cap) Option<Datagram>
```

### SimTransport.port

```fun
pub port() num
```

### SimTransport.close

```fun
pub close()
```

## sim_transport_open

```fun
pub fun sim_transport_open(
  SimTransport* out,
  num           port,
  NetConditions conditions,
  num           seed
) str
```

Opens a simulated transport on `port` (0 picks a free one) in `out`,
with `seed` deciding which packets are lost and how late each is. Why
it failed, or "".
