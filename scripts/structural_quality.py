"""Reject invalid architecture before rendering. Coordinates are in module space."""
from collections import Counter
from math import hypot


def audit(m):
    roles = Counter(p.role for p in m.parts)
    by_role = {}
    for p in m.parts:
        by_role.setdefault(p.role,[]).append(p)
    if not roles['entrance']:
        raise ValueError('No entrance')
    landmarks = {
        'stone_farmhouse': {'silo','silo cap'},
        'rustic_workshop': {'kiln','kiln hood','kiln stack'},
        'village_inn': {'gallery roof','gallery post'},
        'forest_lodge': {'portico','log post','portico roof'},
    }.get(m.kind,set())
    if landmarks-set(roles):
        raise ValueError('Missing landmark for '+m.kind)
    boxes = [p.bounds() for p in m.parts]
    if abs(min(box[2][0] for box in boxes)) > 1e-5:
        raise ValueError('Invalid ground pivot')
    roof = m.design['roof_type']
    if 'gable' in roof:
        if roles['slope']!=2 or not roles['gable'] or not roles['ridge cap']:
            raise ValueError('Incomplete gable')
        if m.lod==3:
            if roles['shingle']<100:
                raise ValueError('Insufficient roof coverage')
            half = m.w/2+(.66 if m.kind=='alpine_chalet' else .395)
            for tile in by_role['shingle']:
                sign = 1 if sum(v[0] for v in tile.vertices)>0 else -1
                offsets = [(m.rise*x*sign+half*(z-m.h-m.rise))/hypot(m.rise,half)
                           for x,y,z in tile.vertices]
                if abs(min(offsets)-.062)>.001 or abs(max(offsets)-.14)>.001:
                    raise ValueError('Misaligned shingle')
    elif roof=='arched':
        sections = by_role.get('canopy',[])
        heights = [sum(v[2] for v in p.vertices)/len(p.vertices) for p in sections]
        if (len(heights)<6 or roles['pier']<4 or max(heights)-min(heights)<m.rise*.6
                or any(a+c>=2*b for a,b,c in zip(heights,heights[1:],heights[2:]))):
            raise ValueError('Flat or unsupported canopy')
    elif roof=='dome':
        if roles['dome']<16 or min(v[2] for p in by_role['dome'] for v in p.vertices)<m.h-.001:
            raise ValueError('Invalid hemisphere')
    elif roof=='sawtooth':
        if roles['sawtooth']<4 or roles['clerestory']!=roles['sawtooth']:
            raise ValueError('Incomplete sawtooth roof')
    elif roles['tier'] != (5 if roof=='terraced' else 1):
        raise ValueError('Missing building tier')
    # Only solids placed in the approach can obstruct a door. Decorative trim,
    # door hardware and steps may deliberately overlap the entrance plane.
    for door in by_role['entrance']:
        (l,r),(front,_),(_,top) = door.bounds()
        for p,((a,b),(c,d),(low,high)) in zip(m.parts,boxes):
            if p.role in ('pier','pillar','window','garden shrub','tree','column',
                          'ticket kiosk','pier foot','spine','guard','wing','porch post','gallery post','log post'):
                if b>l+.01 and a<r-.01 and c<front and d>front-1 and high>.48 and low<top:
                    raise ValueError('Blocked entrance: '+p.role)
    # Test that the main structure is connected to the ground, allowing the
    # small clearances between decorative cladding and its support.
    required = {'slope','stack','canopy','pier','tier','entrance','dome','sawtooth',
                'airlock','foundation','walls','girder','porch roof','wing','bench'} | landmarks
    pending = {i for i,b in enumerate(boxes) if b[2][0]>.001}
    reached = set(range(len(boxes)))-pending
    while any(m.parts[i].role in required for i in pending):
        layer = set()
        for i in pending:
            a = boxes[i]
            for j in reached:
                b = boxes[j]
                if (a[2][0]<=b[2][1]+.025 and b[2][0]<=a[2][1]+.025 and
                    a[0][0]<=b[0][1]+.025 and b[0][0]<=a[0][1]+.025 and
                    a[1][0]<=b[1][1]+.025 and b[1][0]<=a[1][1]+.025):
                    layer.add(i)
                    break
        if not layer:
            raise ValueError('Disconnected: '+str({m.parts[i].role for i in pending
                                                  if m.parts[i].role in required}))
        pending -= layer
        reached |= layer
    return dict(part_counts=dict(roles),support_check='structural AABB',roof=roof)
