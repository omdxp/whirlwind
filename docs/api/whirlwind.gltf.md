<!-- Written by `fun doc` from the source; edits here are overwritten. -->

# whirlwind.gltf

Loads glTF 2.0 into a `Model`: a `.gltf` with its buffers and images in
files next to it or inline as base64, or a binary `.glb`. Triangle
primitives come across with positions, normals (made from the triangles
when absent), and first texture coordinates; metallic-roughness
materials with their factors and their base color, metallic-roughness,
normal and emissive textures, KHR_materials_sheen as cloth, and
KHR_texture_transform baked into texture coordinates; images as their
encoded bytes; and the default scene's nodes, their transforms combined
down the hierarchy. Skins and animation are not read.

## gltf_load

```fun
pub fun gltf_load(str named) Result<Model, Error>
```

Loads the glTF or glb file at `path`. A kit of parts laid out side by side
keeps only the parts it names after a `#`, as `kit.gltf#seat,legs`.
