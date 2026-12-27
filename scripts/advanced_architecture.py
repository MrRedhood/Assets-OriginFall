"""Independent modern/future exterior geometry. Experimental, not canonical assets."""
import bpy,math
def build(d,cube,material):
 w,l,h=d['width'],d['depth'],d['height'];kind=d['archetype']
 shell=material('structural shell',(.58,.62,.65))
 glass=material('blue glazing',(.13,.32,.43))
 metal=material('metal trim',(.23,.27,.31))
 accent=material('accent',(.12,.55,.65))
 cube('foundation',(0,0,.15),(w,l,.3),metal)
 if d['roof_type']=='dome':
  bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=(0,0,h))
  o=bpy.context.object;o.name='pressure shell';o.scale=(w/2,l/2,d['rise']);o.data.materials.append(shell)
  cube('habitat base',(0,0,h/2),(w*.85,l*.85,h),shell)
  cube('airlock',(0,-l*.48,1.3),(2.8,2.5,2.6),metal)
  cube('airlock glazing',(0,-l*.48-1.26,1.5),(1.4,.05,1.5),glass)
 elif d['roof_type']=='terraced':
  for i in range(5):
   f=1-i*.14;z=(i+.5)*h/5
   cube('terraced structural tier',(0,0,z),(w*f,l*f,h/5),shell)
   cube('terrace band',(0,0,z+h/10),(w*f+.25,l*f+.25,.3),accent)
   for j in range(5):
    cube('glazing',((j-2)*w*f/6,-l*f/2-.03,z),(w*f/8,.06,h/7),glass)
 else:
  cube('main structure',(0,0,h/2),(w,l,h),shell)
  if kind=='modern_factory':
   for i in range(4):
    x=(i-1.5)*w/4
    cube('sawtooth roof panel',(x,0,h+.9),(w/4,l,.2),metal,-math.atan2(2,w/4))
    cube('clerestory',(x+w/8,0,h+.8),(.12,l,1.6),glass)
   cube('loading door',(0,-l/2-.05,2),(4,.1,4),metal)
  elif kind=='future_transit':
   for i in range(9):
    x=-w/2+(i+.5)*w/9
    cube('canopy rib',(x,0,h+.4),(.2,l+.8,.8),accent)
   cube('station entrance',(0,-l/2-.05,2),(w*.6,.1,4),glass)
  else:
   for floor in range(max(1,int(h/3))):
    z=1.5+floor*3
    for j in range(max(2,int(w/2))):
     x=-w/2+(j+.5)*w/max(2,int(w/2))
     for sign in (-1,1):
      cube('facade glazing',(x,sign*(l/2+.04),z),(1.25,.08,1.9),glass)
    cube('floor trim',(0,0,z+1.3),(w+.12,l+.12,.14),metal)
   cube('roof parapet',(0,0,h+.15),(w+.2,l+.2,.3),metal)
   cube('entrance',(0,-l/2-.1,1.25),(2.4,.15,2.5),glass)
   if kind=='modern_hospital':
    cube('entrance canopy',(0,-l/2-1.4,3),(5,3,.25),accent)
