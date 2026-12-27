"""Geometry checks and deterministic runtime simplification for Blender assets."""
import bpy, math, hashlib
from palette_atlas import atlas
def inspect(objects):
 count=0; digest=hashlib.sha256()
 for o in sorted(objects,key=lambda o:o.name):
  if o.type!='MESH':continue
  m=o.data;m.calc_loop_triangles()
  for v in m.vertices:
   p=o.matrix_world@v.co
   if not all(math.isfinite(x) for x in p):raise ValueError('Nonfinite geometry '+o.name)
   digest.update(str(tuple(round(x,5) for x in p)).encode())
  for t in m.loop_triangles:
   if t.area<1e-10:raise ValueError('Degenerate triangle '+o.name)
   count+=1
 if not count:raise ValueError('Empty mesh')
 return {'triangles':count,'geometry_hash':digest.hexdigest()}
def consolidate_materials(obj):
 # Merge identical constant-color materials without altering UVs or textures.
 slots=list(obj.data.materials)
 unique=[];keys={};mapping={}
 for i,m in enumerate(slots):
  key=('identity',m.name) if m else ('empty',)
  if m and not m.use_nodes:key=('constant',tuple(m.diffuse_color),m.roughness,m.metallic)
  if key not in keys:keys[key]=len(unique);unique.append(m)
  mapping[i]=keys[key]
 indices=[mapping.get(p.material_index,0) for p in obj.data.polygons]
 obj.data.materials.clear()
 for m in unique:obj.data.materials.append(m)
 for p,i in zip(obj.data.polygons,indices):p.material_index=i

def export_lods(objects,path):
 # Preserve master geometry; remove tiny decorative components in distant tiers.
 for tier,ratio in [('R0',.65),('R1',.30),('R2',.12)]:
  copies=[]
  try:
   bpy.ops.object.select_all(action='DESELECT')
   for o in objects:
    if o.type!='MESH':continue
    if tier!='R0' and max(o.dimensions)<(.15 if tier=='R1' else .35):continue
    n=o.copy();n.data=o.data.copy();bpy.context.collection.objects.link(n);copies.append(n)
    if len(n.data.polygons)>40:
     bpy.context.view_layer.objects.active=n
     mod=n.modifiers.new('LOD reduction','DECIMATE');mod.ratio=ratio
     bpy.ops.object.modifier_apply(modifier=mod.name)
    n.select_set(True)
   # Consolidate objects by material-compatible mesh primitives for runtime.
   bpy.ops.object.select_all(action='DESELECT')
   for n in copies:n.select_set(True)
   bpy.context.view_layer.objects.active=copies[0]
   bpy.ops.object.join()
   merged=bpy.context.object
   copies=[merged]
   if tier in ('R1','R2'):atlas(merged)
   consolidate_materials(merged)
   inspect(copies)
   bpy.ops.object.select_all(action='DESELECT')
   for n in copies:n.select_set(True)
   bpy.context.view_layer.objects.active=copies[0]
   result=bpy.ops.export_scene.gltf(filepath=path+'_'+tier+'.glb',export_format='GLB',use_selection=True)
   if 'FINISHED' not in result:raise RuntimeError('LOD export failed')
  finally:
   for n in copies:
    if n.name in bpy.data.objects:
     data=n.data
     bpy.data.objects.remove(n,do_unlink=True)
     if data.users==0:bpy.data.meshes.remove(data)
