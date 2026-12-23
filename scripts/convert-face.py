# Converts the face capture's FBX, with its 52 expression shapes and the
# performance animating them, to the GLB under assets/models/face. Run with
# Blender: blender -b --python scripts/convert-face.py -- IN.fbx OUT.glb
import sys

import bpy

source, target = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source)
bpy.ops.export_scene.gltf(
    filepath=target,
    export_format="GLB",
    export_morph=True,
    export_morph_normal=True,
    export_animations=True,
)
