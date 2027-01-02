<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# geometry.virtual_pages

A virtual mesh as it's streamed: every cluster's bounds, errors and
pages, small enough to keep loaded, and each page's triangles apart,
loaded only when wanted. Each page holds its own vertices, numbered
from 0 within it, then its clusters' corners counting into them, so a
page can go anywhere in memory on its own.

Clusters are kept in order of their parents' errors, least first: a
copy seen from far enough that parents up to some error are fine
enough draws none of those, and they all come first.

Saved to a `.wwv` file, a cooked virtual mesh: "WWV5" and how long the
header is, then the header (the clusters and the page table), then the
pages one after another. Opened, only the header is read; each page is
read from the file when it's wanted.

## PageInfo

```fun
pub compound PageInfo {
  num      corner_count;
  num      vertex_count;
  Vec<num> parents;
  num      offset;
}
```

One page: how many corners and vertices it has, the pages that must
be loaded before it, and where its data starts.

### PageInfo.bytes

```fun
pub bytes() num
```

Bytes of its data: its clusters' corner words (see `page_corner`), then
its vertices.

## page_corner

```fun
pub fun page_corner(u32* corners, num start, num vertex_count, num k) num
```

The page's number of the vertex at corner `k` of the cluster whose words
start at `start` among a page's corner words, `vertex_count` of them its
own vertices as the page numbers them, then a word a triangle holding
three numbers into those, a byte each.

## VirtualPages

```fun
pub compound VirtualPages {
  // Every cluster, with `page` and `child_page` set; and where each
  // one's corners start in its page.
  Vec<Cluster>  clusters;
  Vec<num>      page_corners;
  Vec<PageInfo> pages;
  num           levels;
  // A sphere holding all of it.
  Vec3          center;
  f32           radius;
  // Every page's data, each at its offset: here, or in `file` from
  // `data_start` on when opened from one, and where it starts in the file
  // at `path`.
  Vec<u8>       data;
  SharedFile*   file;
  num           data_start;
  str           path;
  num           offset;
}
```

### VirtualPages.page_count

```fun
pub page_count() num
```

### VirtualPages.root_page

```fun
pub root_page() num
```

The coarsest page, always loaded.

### VirtualPages.read_page

```fun
pub read_page(num page, Vec<u8>* out) flag
```

Page `page`'s data, its corners then its vertices, into `out`: from
memory, or read from the file it was opened from.

### VirtualPages.at_most

```fun
pub at_most(num most, MeshData* out) flag
```

The mesh in at most about `most` triangles, into `out`: the finest
whole surface whose clusters' errors are all within one size, or the
coarsest there is when even that's more. False when a page can't be
read.

### VirtualPages.full_detail

```fun
pub full_detail(MeshData* out) flag
```

The mesh at full detail, its clusters of level 0, into `out`: each
page holding any read once, all its vertices added, then those
clusters' triangles over them. Every triangle of the mesh the pages
were cut from, with the same corners. False when a page can't be read.

### VirtualPages.copy

```fun
pub copy() Result<VirtualPages, Error>
```

A copy of its own, its pages held as these are, or read from the
same file.

### VirtualPages.free

```fun
pub free()
```

## virtual_pages

```fun
pub fun virtual_pages(VirtualMesh* vm, MeshData* m) VirtualPages
```

Cuts `vm`, built from `m`, into pages.

## virtual_pages_write

```fun
pub fun virtual_pages_write(VirtualPages* pages, ByteWriter* w) flag
```

Writes `pages` to `w` as a cooked virtual mesh, its pages read from
the file it was opened from when they aren't held; false when one
couldn't be read.

## virtual_pages_save

```fun
pub fun virtual_pages_save(VirtualPages* pages, str path) Result<flag, Error>
```

Saves `pages` to `path` as a cooked virtual mesh.

## virtual_pages_open

```fun
pub fun virtual_pages_open(str path) Result<VirtualPages, Error>
```

Opens the cooked virtual mesh at `path`: its header read now, its
pages read from the file as they're wanted, the file shared with
whatever else is read from it until `free`.

## virtual_pages_open_at

```fun
pub fun virtual_pages_open_at(str path, num offset) Result<VirtualPages, Error>
```

Opens the cooked virtual mesh starting `offset` bytes into the file at
`path`, as a cooked model holds its virtual parts, as
`virtual_pages_open` does.
