import bpy, math, os, json, random
from mathutils import Vector
import sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from architecture import plan
from advanced_architecture import build
from quality import inspect, export_lods
from visual_quality import evaluate
from structural_quality import audit, intersection_candidates
OUT=os.environ.get("ASSET_OUTPUT","generated")
START=int(os.environ.get("ASSET_START","0"))
COUNT=int(os.environ.get("ASSET_COUNT","5"))
os.makedirs(OUT,exist_ok=True)

def material(name,color,emission=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
 m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF")
 if bs:
  bs.inputs["Base Color"].default_value=(*color,1)
  bs.inputs["Roughness"].default_value=.85
  if emission:
   bs.inputs["Emission Color"].default_value=(*color,1)
   bs.inputs["Emission Strength"].default_value=emission
 return m

def cube(name,loc,scale,mat,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.rotation_euler[1]=rot
 o.data.materials.append(mat)
 return o

def beam(name,a,b,width,mat):
 a,b=Vector(a),Vector(b);mid=(a+b)*.5
 o=cube(name,mid,(width,width,(b-a).length),mat)
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 return o

def icosphere(name,loc,radius,mat,sub=1):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=radius,location=loc)
 bpy.context.object.name=name;bpy.context.object.data.materials.append(mat)

def preview(asset):
 scene=bpy.context.scene
 scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
 scene.render.resolution_x=768;scene.render.resolution_y=768;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
 scene.render.image_settings.color_mode='RGBA'
 scene.view_settings.view_transform='AgX'
 scene.view_settings.look='None'
 scene.view_settings.exposure=0
 meshes=[o for o in scene.objects if o.type=='MESH']
 points=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
 center=sum(points,Vector())/len(points)
 extent=max((p-center).length for p in points)
 bpy.ops.object.camera_add(location=center+Vector((1,-1,0.82)).normalized()*extent*3.5)
 camera=bpy.context.object
 camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
 camera.data.type='ORTHO';camera.data.ortho_scale=extent*2.5
 scene.camera=camera
 bpy.ops.object.light_add(type='AREA',location=center+Vector((-3,-4,9)))
 light=bpy.context.object;light.data.energy=1300;light.data.shape='DISK';light.data.size=8
 light.rotation_euler=(center-light.location).to_track_quat('-Z','Y').to_euler()
 for offset,energy,size in [((5,-2,5),650,6),((0,6,7),850,5)]:
  bpy.ops.object.light_add(type='AREA',location=center+Vector(offset))
  fill=bpy.context.object;fill.data.energy=energy;fill.data.size=size
  fill.rotation_euler=(center-fill.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=os.path.abspath(os.path.join(OUT,asset+'.png'))
 bpy.ops.render.render(write_still=True)
 assert os.path.getsize(scene.render.filepath)>1000,'Missing PNG preview'

def make(index,attempt=0):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 rng=random.Random(91000+index+attempt*100003)
 design=plan(index,os.environ.get('BUILDING_TYPE'),os.environ.get('BUILDING_CLIMATE'),os.environ.get('BUILDING_FUNCTION'),os.environ.get('BUILDING_ERA'))
 archetype=design['archetype']
 if design['era'] in ('modern','future'):
  build(design,cube,material)
 else:
  palette={
   'timber_cottage':((.69,.62,.49),(.24,.43,.44)),
   'stone_farmhouse':((.54,.52,.45),(.38,.39,.43)),
   'merchant_house':((.76,.65,.48),(.55,.29,.21)),
   'alpine_chalet':((.62,.48,.33),(.31,.36,.40)),
   'rustic_workshop':((.57,.52,.42),(.46,.34,.25)),
   'village_inn':((.73,.60,.44),(.24,.43,.40)),
   'coastal_cottage':((.78,.76,.65),(.35,.53,.62)),
   'forest_lodge':((.48,.40,.31),(.28,.38,.30))}
  wall_color,roof_color=palette[archetype]
  plaster=material('facade '+archetype,wall_color)
  timber=material('dark exposed timber',(.24,.13,.09))
  timber_light=material('warm timber',(.48,.25,.14))
  stone=material('foundation stone',(.44,.43,.39))
  roof=[material('blue teal roof tile '+str(i),c) for i,c in enumerate(tuple(tuple(min(1,max(0,v+delta)) for v in roof_color) for delta in (-.07,0,.05,.11)))]
  brick=material('warm chimney brick',(.65,.32,.23))
  mortar=material('brick mortar',(.38,.25,.20))
  glass=material('warm illuminated glass',(.95,.68,.34),.35)
  leaf=[material('foliage '+str(i),c) for i,c in enumerate(((.24,.39,.17),(.34,.48,.20),(.46,.57,.25)))]
  flower=material('terracotta flowers',(.78,.36,.30))
  earth=material('grass platform',(.49,.60,.32))
  ground_edge=material('platform earth edge',(.32,.25,.19))
  w,d,h=design['width'],design['depth'],design['height']
  cube('earth platform',(0,0,-.32),(7.3,8.0,.32),ground_edge)
  cube('grassy platform',(0,0,-.13),(7.3,8.0,.12),earth)
  cube('stone foundation',(0,0,.26),(w+.16,d+.16,.55),stone)
  cube('plaster house',(0,0,(h+.55)/2),(w,d,h-.55),plaster)
  for x in (-w/2,w/2):
   for y in (-d/2,d/2):
    cube('corner timber',(x,y,(h+.55)/2),(.17,.19,h-.55),timber)
  for z in (.63,h-.12):
   cube('front horizontal timber',(0,-d/2-.10,z),(w+.2,.18,.17),timber)
   cube('rear horizontal timber',(0,d/2+.10,z),(w+.2,.18,.17),timber)
  for x in (-1.5,1.5):
   cube('front vertical timber',(x,-d/2-.11,1.83),(.13,.16,2.3),timber)
  for y in (-1.7,1.7):
   cube('side vertical timber',(w/2+.11,y,1.83),(.17,.14,2.3),timber)
  # pitched gable roof, ridge runs along Y
  rise=design['rise'];half=w/2+.55;angle=math.atan2(rise,half)
  slope=math.hypot(half,rise)
  # Close the triangular gable ends with a solid prism beneath the roof.
  edge=h+rise*(1-w/(2*half))
  verts=[(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,-d/2,edge),(0,-d/2,h+rise),(-w/2,-d/2,edge),(-w/2,d/2,h),(w/2,d/2,h),(w/2,d/2,edge),(0,d/2,h+rise),(-w/2,d/2,edge)]
  mesh=bpy.data.meshes.new('gable mesh');mesh.from_pydata(verts,[],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,i+5,(i+1)%5+5,(i+1)%5) for i in range(5)]);mesh.update()
  gable=bpy.data.objects.new('solid plaster gable',mesh);bpy.context.collection.objects.link(gable);mesh.materials.append(plaster)
  for sign in (-1,1):
   cube('roof structural slope',(sign*half/2,0,h+rise/2),(slope,d+.9,.16),timber,sign*angle)
   for row in range(12):
    yy=-(d+.7)/2+(row+.5)*(d+.7)/12
    for col in range(14):
     t=(col+.5)/14
     xx=sign*(half*(1-t))
     zz=h+rise*t+.14
     cube('individual roof tile',(xx,yy,zz),(slope/14-.012,(d+.7)/12-.012,.075),roof[rng.randrange(len(roof))],sign*angle)
  beam('roof ridge',(-.02,-d/2-.52,h+rise+.10),(-.02,d/2+.52,h+rise+.10),.17,timber_light)
  for sign in (-1,1):
   beam('gable fascia',(sign*half,-d/2-.47,h),(0,-d/2-.47,h+rise),.18,timber_light)
  # front timber door and plank detailing
  cube('wooden front door',(-.75,-d/2-.16,1.23),(1.05,.13,2.08),timber_light)
  for x in (-1.13,-.89,-.65,-.41):
   cube('door plank',(x,-d/2-.24,1.23),(.025,.025,1.96),timber)
  cube('door top lintel',(-.75,-d/2-.27,2.31),(1.22,.19,.16),timber)
  icosphere('door knob',(-.33,-d/2-.34,1.2),.075,brick)
  # windows on front and right-facing wall
  def window_front(x,z):
   y=-d/2-.15
   cube('glowing front window',(x,y,z),(1.04,.08,1.12),glass)
   for dx in (-.57,.57):cube('front window upright',(x+dx,y-.08,z),(.12,.13,1.38),timber)
   for dz in (-.65,.65):cube('front window rail',(x,y-.08,z+dz),(1.24,.14,.12),timber)
   cube('front window cross',(x,y-.09,z),(.10,.12,1.2),timber)
   cube('front window crossbar',(x,y-.10,z),(1.08,.12,.09),timber)
   cube('flower box',(x,y-.23,z-.77),(1.19,.31,.23),timber_light)
   for j in range(4):
    icosphere('flower foliage',(x-.4+j*.27,y-.26,z-.59),.14,leaf[j%3])
    icosphere('flowers',(x-.4+j*.27,y-.32,z-.48),.07,flower)
  def window_side(y,z):
   x=w/2+.16
   cube('glowing side window',(x,y,z),(.08,1.05,1.13),glass)
   for dy in (-.58,.58):cube('side window upright',(x+.08,y+dy,z),(.13,.12,1.36),timber)
   for dz in (-.64,.64):cube('side window rail',(x+.08,y,z+dz),(.14,1.26,.13),timber)
   cube('side cross',(x+.10,y,z),(.12,.1,1.17),timber)
   cube('side crossbar',(x+.10,y,z),(.12,1.08,.10),timber)
   cube('side flower box',(x+.26,y,z-.78),(.3,1.2,.22),timber_light)
   for j in range(4):
    icosphere('side flower foliage',(x+.30,y-.4+j*.27,z-.60),.13,leaf[j%3])
  window_front(1.0,1.95)
  if archetype in ('merchant_house','village_inn'):
   window_front(1.0,3.00)
  for y in (-1.35,1.25):window_side(y,1.96)
  # architectural ornaments and distinct functional details
  for x in (-w*.38,w*.38):
   beam('gable exposed braces',(x,-d/2-.20,h-.3),(0,-d/2-.20,h+rise-.35),.09,timber)
  for j in range(8):
   yy=-d/2+.3+j*(d-.6)/7
   cube('roof ridge crest',(0,yy,h+rise+.19),(.19,.24,.16),timber_light)
  if archetype in ('merchant_house','village_inn'):
   cube('hanging shop sign bracket',(-1.85,-d/2-.37,2.75),(.08,.62,.08),timber)
   cube('hanging shop sign',(-1.85,-d/2-.73,2.34),(.65,.12,.52),timber_light)
   for j in range(3):
    cube('decorative sign inset',(-2.04+j*.18,-d/2-.81,2.34),(.10,.035,.26),brick)
  if archetype in ('alpine_chalet','forest_lodge'):
   for j in range(6):
    cube('balcony railing',(w/2+.35,-1.5+j*.58,2.1),(.08,.07,.65),timber)
   cube('balcony deck',(w/2+.42,0,1.83),(.78,d-.6,.15),timber_light)
   cube('balcony handrail',(w/2+.72,0,2.45),(.10,d-.5,.10),timber)
  if archetype=='rustic_workshop':
   for j in range(4):
    cube('stacked workshop timber',(w/2+.65,1.0+j*.22,.3),(.65,.14,.13),timber_light)
   cube('workbench',(w/2+.72,-1.35,.85),(.7,1.0,.14),timber)
  if archetype=='stone_farmhouse':
   for j in range(18):
    xx=-w/2+.25+(j%6)*(w-.5)/6
    zz=.7+(j//6)*.8
    cube('stone masonry relief',(xx,-d/2-.16,zz),(.42,.07,.11),stone)
  if archetype=='coastal_cottage':
   for j in range(7):
    cube('painted facade siding',(0,-d/2-.14,.8+j*.35),(w-.3,.05,.045),timber_light)
  # brick chimney rising from roof, capped with stone
  cx,cy=.72,1.05
  cube('chimney shaft',(cx,cy,h+rise+.1),(.75,.76,2.0),brick)
  for z in (h+rise-.7,h+rise-.32,h+rise+.06,h+rise+.44,h+rise+.82):
   cube('chimney mortar band',(cx,cy,z),(.78,.79,.045),mortar)
  cube('chimney cap',(cx,cy,h+rise+1.2),(1.03,1.02,.22),brick)
  cube('chimney cap top',(cx,cy,h+rise+1.33),(.66,.66,.07),stone)
  # stepping stones, shrubs and rocks; all low-poly meshes
  for j in range(4):
   cube('stone steps',(-.75,-d/2-.6-j*.29,.03),(1.55-j*.12,.35,.10),stone)
  for j in range(27):
   x=rng.uniform(-3.25,3.25);y=rng.uniform(-3.65,3.65)
   if abs(x)<w/2+.4 and abs(y)<d/2+.4:continue
   icosphere('low poly shrub',(x,y,.11),rng.uniform(.19,.37),leaf[j%3])
  for j in range(18):
   x=rng.uniform(-3.3,3.3);y=rng.uniform(-3.7,3.7)
   if abs(x)<2.6 and abs(y)<3.05:continue
   icosphere('small garden rock',(x,y,.07),rng.uniform(.08,.17),stone)
  # handcrafted micro-detail: roof nails, lintels, path gravel and window accents
  for sign in (-1,1):
   for row in range(12):
    yy=-(d+.55)/2+(row+.5)*(d+.55)/12
    for col in range(0,14,2):
     t=(col+.5)/14
     icosphere('roof nail',(sign*(half*(1-t)),yy,h+rise*t+.19),.023,timber,1)
  for j in range(24):
   x=rng.uniform(-1.65,.25);y=-d/2-.65-rng.random()*.8
   icosphere('path pebble',(x,y,-.005),rng.uniform(.035,.09),stone,1)
 asset=f'building_{index:05d}'
 bpy.ops.object.select_all(action='DESELECT')
 for o in bpy.context.scene.objects:
  if o.type=='MESH':o.select_set(True)
 bpy.context.view_layer.objects.active=next(o for o in bpy.context.scene.objects if o.type=='MESH')
 qa=inspect(list(bpy.context.selected_objects))
 qa['structural']=audit(list(bpy.context.selected_objects))
 qa['intersections']=intersection_candidates(list(bpy.context.selected_objects))
 path=os.path.join(OUT,asset+'.glb')
 result=bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_apply=True,export_draco_mesh_compression_enable=False)
 assert 'FINISHED' in result and os.path.getsize(path)>1000,'GLB export failed'
 tris=sum(len(p.vertices)-2 for o in bpy.context.selected_objects for p in o.data.polygons)
 with open(os.path.join(OUT,asset+'.json'),'w') as f:
  json.dump({'id':asset,'type':'building','triangles':tris,'format':'glb','status':'generated','style':archetype,'quality_tier':'high_detail_mobile','variation_seed':91000+index+attempt*100003,'architecture_plan':design,'geometry_qa':qa,'reference':'user-provided cottage image','preview':asset+'.png'},f,indent=2)
 preview(asset)
 try:
  visual=evaluate(os.path.join(OUT,asset+'.png'))
 except ValueError:
  scene=bpy.context.scene
  scene.camera.data.ortho_scale*=1.15
  scene.view_settings.exposure+=.4
  bpy.ops.render.render(write_still=True)
  visual=evaluate(os.path.join(OUT,asset+'.png'))
 meta_path=os.path.join(OUT,asset+'.json')
 with open(meta_path) as f:meta=json.load(f)
 meta['visual_qa']=visual
 with open(meta_path,'w') as f:json.dump(meta,f,indent=2)
 export_lods([o for o in bpy.context.scene.objects if o.type=='MESH'],os.path.join(OUT,asset))
 print('GENERATED',asset,tris,os.path.getsize(path))

if __name__=='__main__':
 import traceback,tempfile,shutil
 destination=OUT
 failures=[]
 for i in range(START,START+COUNT):
  for attempt in range(3):
   try:
    with tempfile.TemporaryDirectory(prefix='asset-stage-') as stage:
     OUT=stage
     make(i,attempt)
     for name in os.listdir(stage):
      shutil.move(os.path.join(stage,name),os.path.join(destination,name))
    break
   except Exception:
    traceback.print_exc()
    if attempt==2:failures.append(i)
   finally:OUT=destination
 if failures:raise RuntimeError('Rejected assets: '+str(failures))
