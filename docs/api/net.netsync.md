<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.netsync

Replicating ECS components: a game marks which component types the
network carries, and the server's world is mirrored into each client's.

A component type goes over the network by implementing `NetComponent`
(how it writes itself as bytes and reads itself back) and being
registered on both sides with the same small `kind` number:

compound Health { num hp; }
impl Health as NetComponent {
pub net_write(ByteWriter* w) { w.put_u16(self.hp); }
pub net_read(ByteReader* r) { self.hp = r.get_u16(); }
}
sync.add(net_component(&healths, 1));

Each tick the server's `publish` packs every live entity that has any
of those components into one replicated object, and drops entities
that are gone; the client's `apply` spawns, updates and despawns local
entities to match, its own entity for each of the server's.

## NetComponent

```fun
pub shape NetComponent {
  // Writes this component's state.
  net_write(ByteWriter* w);
  // Reads the state `net_write` wrote, over whatever this one held.
  net_read(ByteReader* r);
}
```

## ComponentSync

```fun
pub compound ComponentSync {
  num                  kind;
  // Writes entity `e`'s component; false when it has none.
  closure(Entity, ByteWriter*) flag write;
  // Reads a component for `e` from the reader, adding or replacing it.
  closure(Entity, ByteReader*) void read;
  // Takes `e`'s component away, when it has one.
  closure(Entity) void remove;
}
```

One component type the network carries, its store reached through
closures so types of every kind sit in one list.

## net_component

```fun
pub fun net_component<T: NetComponent>(Store<T>* store, num kind) ComponentSync
```

Carries the components in `store` as `kind`, a number from 0 to 255
both sides agree on.

## NetSyncServer

```fun
pub compound NetSyncServer {
  Vec<ComponentSync>          kinds;
  // Ids published last tick, sorted, to tell which are gone.
  Vec<num>                    sent;
  ByteWriter                  blob;
  ByteWriter                  part;
  // Where an entity is, for interest management; none places nothing.
  closure(Entity, Vec3*) flag place;
  flag                        has_place;
}
```

### NetSyncServer.add

```fun
pub add(ComponentSync c)
```

Carries component type `c`.

### NetSyncServer.placed_by

```fun
pub placed_by(closure(Entity, Vec3*) flag place)
```

Places each entity where `place` says, so clients are sent only those
near them; an entity `place` returns false for reaches everyone.

### NetSyncServer.publish

```fun
pub publish(World* world, ReplicationServer* rep)
```

Puts every live entity carrying a tracked component into `rep`, and
takes those gone out. Call each tick before `rep.send`.

### NetSyncServer.free

```fun
pub free()
```

## net_sync_server

```fun
pub fun net_sync_server() NetSyncServer
```

## NetSyncClient

```fun
pub compound NetSyncClient {
  Vec<ComponentSync> kinds;
  // By server id, sorted.
  Vec<Mirror>        mirrors;
  num                applied;
}
```

### NetSyncClient.add

```fun
pub add(ComponentSync c)
```

Carries component type `c`, under the same kind as the server's.

### NetSyncClient.local_of

```fun
pub local_of(num id) Option<Entity>
```

The local entity standing in for server entity `id`, or none.

### NetSyncClient.apply

```fun
pub apply(World* world, ReplicationClient* view)
```

Makes `world` match the newest snapshot in `view`: new server
entities spawn here, changed components update, components and
entities gone go. Call after `view.absorb`.

### NetSyncClient.free

```fun
pub free()
```

## net_sync_client

```fun
pub fun net_sync_client() NetSyncClient
```
