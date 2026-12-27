"""Optional private, source-pinned parts lists for individual exterior drafts."""
from math import isfinite
from geometry import Model

SHAPES = {'box':6,'beam':7,'drum':6}


def apply_recipe(card,recipe):
    if card['action'] not in ('draft','review'):
        raise ValueError('Ineligible catalog entry')
    if recipe['digest']!=card['digest']:
        raise ValueError('Stale recipe')
    parts=recipe['parts']
    if not isinstance(parts,list) or not 1<=len(parts)<=1500:
        raise ValueError('Expected 1..1500 parts')
    for part in parts:
        kind=part['shape']
        v=part['values']
        if not part.get('role') or len(v)!=SHAPES[kind] or not all(
                type(x) in (float,int) and isfinite(x) and abs(x)<=500 for x in v):
            raise ValueError('Invalid part')
        if part['level'] not in (0,1,2,3):
            raise ValueError('Invalid level')
        if min(v[6:] if kind=='beam' else v[3:])<=0:
            raise ValueError('Invalid dimensions')
    return dict(card,action='draft',family='recipe',recipe=parts)


def build(design,lod,parts):
    m=Model(design,lod)
    for part in parts:
        if part['level']>lod:
            continue
        v=part['values']
        role,color=part['role'],part['color']
        if part['shape']=='box':
            m.box(role,color,v[:3],v[3:])
        elif part['shape']=='beam':
            m.beam(role,color,v[:3],v[3:6],v[6])
        else:
            m.drum(role,color,v[:3],v[3:5],v[5],6+4*lod)
    if not m.parts:
        raise ValueError('Missing silhouette')
    return m.finish()
