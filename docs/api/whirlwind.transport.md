<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.transport

What the network layer sends packets through, whatever carries them:
`UdpTransport` over plain UDP today, `SimTransport` adding latency,
jitter and loss on top of it for testing. Each adapter implements this
shape, so the compiler holds it to the contract; net_host picks one at
build time, and swapping it, Whirlwind's own included, is one line.

A packet arrives whole or not at all. Packets may be lost, repeated or
arrive out of order; reliability and ordering are built above this.

## Transport

```fun
pub shape Transport {
  // Sends the `len` bytes at `data` to `to` as one packet; false when this
  // side couldn't hand it to the network at all.
  send(NetAddr to, raw* data, num len) flag;
  // The next packet that has arrived, copied into the `cap` bytes at
  // `buf`, or none. Never waits.
  receive(raw* buf, num cap) Option<Datagram>;
  // The port packets arrive on.
  port() num;
  close();
}
```

## MAX_PACKET

```fun
pub const num MAX_PACKET = 1200;
```

The largest packet sent: under the smallest path MTU commonly seen, so
a packet is never split by the network on the way.
