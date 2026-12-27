import bpy, math, os, json, random
from mathutils import Vector
OUT=os.environ.get("ASSET_OUTPUT","generated")
START=int(os.environ.get("ASSET_START","0"))
COUNT=int(os.environ.get("ASSET_COUNT","5"))
random.seed(20261227)
os.makedirs(OUT,exist_ok=True)
def material(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
def cube(name,loc,scale,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.data.materials.append(mat);return o
def make(index):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 rng=random.Random(91000+index)
 walls=material('warm_stone',(0.56+rng.random()*.12,.46,.32))
 roof=material('terracotta',(0.32+rng.random()*.1,.15,.09))
 wood=material('wood',(0.23,.13,.075))
 glass=material('dark_window',(.09,.14,.15))
 w=rng.uniform(3,5);d=rng.uniform(3,5);h=rng.uniform(2.7,4)
 cube('walls',(0,0,h/2),(w,d,h),walls)
 cube('roof',(0,0,h+.32),(w+.6,d+.6,.64),roof)
 cube('door',(0,-d/2-.03,.85),(.85,.08,1.7),wood)
 for x in (-w*.29,w*.29):
  cube('window',(x,-d/2-.05,h*.65),(.65,.09,.7),glass)
 for x in (-w*.35,w*.35):
  cube('side_window',(x,d/2+.05,h*.65),(.65,.09,.7),glass)
 # export mesh only, with applied transforms and no camera/light
 bpy.ops.object.select_all(action='DESELECT')
 for o in bpy.context.scene.objects:
  if o.type=='MESH':o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in bpy.context.scene.objects if o.type=='MESH')
 asset=f'building_{index:05d}'
 path=os.path.join(OUT,asset+'.glb')
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_apply=True)
 tris=sum(len(p.vertices)-2 for o in bpy.context.selected_objects for p in o.data.polygons)
 with open(os.path.join(OUT,asset+'.json'),'w') as f:json.dump({'id':asset,'type':'building','triangles':tris,'format':'glb','status':'generated','style':'procedural prototype'},f,indent=2)
 print('GENERATED',asset,tris,os.path.getsize(path))
for i in range(START,START+COUNT):make(i)
