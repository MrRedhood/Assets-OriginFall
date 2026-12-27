import bpy,glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from generate import preview,OUT
for path in sorted(glob.glob(os.path.join(OUT,'building_*.glb'))):
 name=os.path.splitext(os.path.basename(path))[0]
 png=os.path.join(OUT,name+'.png')
 if os.path.exists(png):continue
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
 preview(name)
 print('BACKFILLED',name)
