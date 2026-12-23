<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.transport_udp

The `Transport` adapter over plain UDP: a non-blocking socket, so a
frame never waits on the network.

## UdpTransport

```fun
pub compound UdpTransport {
  UdpSocket socket;
}
```

### UdpTransport.send

```fun
pub send(NetAddr to, raw* data, num len) flag
```

### UdpTransport.receive

```fun
pub receive(raw* buf, num cap) Option<Datagram>
```

### UdpTransport.port

```fun
pub port() num
```

### UdpTransport.close

```fun
pub close()
```

## udp_transport_open

```fun
pub fun udp_transport_open(UdpTransport* out, num port) str
```

Opens a transport on `port` (0 picks a free one) in `out`. Why it
failed, or "".
