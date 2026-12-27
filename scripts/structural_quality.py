"""Conservative broad-phase support audit. Decorative contacts are intentional."""
from mathutils import Vector
def bounds(o):
 p=[o.matrix_world@Vector(v) for v in o.bound_box]
 return tuple(min(v[i] for v in p) for i in range(3)),tuple(max(v[i] for v in p) for i in range(3))
def audit(objects):
 meshes=[o for o in objects if o.type=='MESH']
 boxes=[bounds(o) for o in meshes]
 if not boxes:raise ValueError('No structural geometry')
 ground=min(a[2] for a,b in boxes)
 reached={i for i,(a,b) in enumerate(boxes) if a[2]<=ground+.08}
 pending=set(range(len(boxes)))-reached
 while pending:
  new=set()
  for i in pending:
   a,b=boxes[i]
   for j in reached:
    c,d=boxes[j]
    if all(a[k]<=d[k]+.08 and c[k]<=b[k]+.08 for k in range(3)):
     new.add(i);break
  if not new:break
  reached.update(new);pending-=new
 return {'method':'AABB connectivity, not engineering simulation','unsupported_candidates':[meshes[i].name for i in sorted(pending)],'mesh_count':len(meshes)}
