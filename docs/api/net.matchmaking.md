<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# net.matchmaking

Finding a game to join: servers advertise themselves, players list them
and join one. `Matchmaker` is the port; `DirectoryMatchmaker` is the
adapter for Whirlwind's own directory service (`DirectoryServer`, run
by `ww directory`), and a game can put any other matchmaking service
behind the same shape.

A listing carries the server's identity, so a player joining through
the list pins it (`net_client_open_pinned`): an impostor at the listed
address can't take the game over.

The directory speaks over an ordinary encrypted connection. A server
sends its listing about once a second and is dropped a few seconds
after it stops; a player asks for the list and gets it back whole. The
address a listing gives is the one the directory sees the server at,
with the game's own port.

## ServerListing

```fun
pub compound ServerListing {
  str     name;
  NetAddr addr;
  num     players;
  num     seats;
  u8[32]  identity;
}
```

## Matchmaker

```fun
pub shape Matchmaker {
  // Lists `me` for players to find, and keeps the listing fresh while
  // called once a frame. Players' address for it comes from the service.
  advertise(ServerListing* me);
  // Asks for the servers listed now; they arrive in `listings` soon after.
  refresh();
  // The servers listed at the last answer.
  listings() Vec<ServerListing>*;
  // Does the matchmaker's own work: call once a frame.
  update();
  close();
}
```

## DirectoryServer

```fun
pub compound DirectoryServer {
  NetServer     net;
  Vec<Held>     held;
  Vec<NetEvent> events;
  ByteWriter    out;
}
```

### DirectoryServer.port

```fun
pub port() num
```

### DirectoryServer.listed

```fun
pub listed() num
```

How many servers are listed now.

### DirectoryServer.update

```fun
pub update()
```

Takes in listings and requests, answers them, and drops servers gone
quiet. Call once a frame.

### DirectoryServer.close

```fun
pub close()
```

## directory_open

```fun
pub fun directory_open(DirectoryServer* out, num port, num seats) str
```

A directory on `port` (0 picks a free one) for up to `seats` servers
and players at once. Why it couldn't start, or "".

## DirectoryMatchmaker

```fun
pub compound DirectoryMatchmaker {
  NetClient          net;
  Vec<ServerListing> found;
  Vec<NetEvent>      events;
  ByteWriter         out;
  f64                last_advertised;
  // A list asked for before the connection was up, to ask once it is.
  flag               want_list;
}
```

### DirectoryMatchmaker.advertise

```fun
pub advertise(ServerListing* me)
```

### DirectoryMatchmaker.refresh

```fun
pub refresh()
```

### DirectoryMatchmaker.listings

```fun
pub listings() Vec<ServerListing>*
```

### DirectoryMatchmaker.forget

```fun
pub forget()
```

Forgets what was found, so what's found next is what's listed now.

### DirectoryMatchmaker.update

```fun
pub update()
```

### DirectoryMatchmaker.close

```fun
pub close()
```

## directory_matchmaker

```fun
pub fun directory_matchmaker(DirectoryMatchmaker* out, NetAddr directory) str
```

A matchmaker using the directory at `directory`. Why it couldn't start,
or "".
