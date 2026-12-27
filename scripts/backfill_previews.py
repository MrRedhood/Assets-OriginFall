"""Recover a missing hero PNG from a master GLB in a local review folder."""
import os
import re
import sys
import bpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from generate import OUT
from quality import reset
from studio import studio, render

for path in sorted(OUT.glob('building_*.glb')):
    png = path.with_suffix('.png')
    if not re.fullmatch(r'building_\d+',path.stem) or png.exists():
        continue
    reset()
    bpy.ops.import_scene.gltf(filepath=str(path))
    objects = [o for o in bpy.context.scene.objects if o.type=='MESH']
    render(studio(objects),png,1024,samples=48)
    print('BACKFILLED',png.name)
