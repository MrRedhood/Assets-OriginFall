"""Solid, outward-wound parts in metres. X across the entrance, Z up."""
from dataclasses import dataclass
from math import cos, sin, pi, sqrt, isfinite
import random

# Linear RGB. Keep the two emissive treatments independently switchable at runtime.
COLORS = dict(
    wood=(.155,.062,.034), oak=(.43,.175,.075), honey=(.61,.29,.115),
    brick=(.56,.17,.085), clay=(.75,.30,.14), grout=(.068,.055,.049),
    stone=(.34,.32,.28), chalk=(.63,.57,.47), iron=(.054,.075,.084),
    gold=(.94,.56,.115), moss=(.34,.48,.125), pine=(.08,.22,.073),
    grass=(.425,.555,.20), fern=(.19,.37,.076), bloom=(.91,.135,.08),
    light=(1.,.59,.205), led=(.22,.92,1.), snow=(.83,.88,.91),
    steel=(.14,.22,.285), pearl=(.63,.735,.76), silver=(.38,.51,.56),
    navy=(.025,.058,.095), blue=(.042,.215,.34), ocean=(.086,.345,.465),
    jade=(.018,.475,.50), red=(.82,.08,.05), sand=(.73,.47,.25),
    asphalt=(.12,.17,.21), cobalt=(.055,.17,.52))
EMISSION = {'led', 'light'}


@dataclass
class Part:
    role: str
    color: str
    vertices: list
    faces: list
    priority: int

    @property
    def cost(self):
        return sum(len(f)-2 for f in self.faces)

    def bounds(self):
        return [(min(axis), max(axis)) for axis in zip(*self.vertices)]


def cross(a,b):
    x,y,z = a
    i,j,k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


def unit(v):
    length = sqrt(sum(x*x for x in v))
    if length < 1e-7:
        raise ValueError('Collapsed segment')
    return tuple(x/length for x in v)


class Model:
    def __init__(self, design, lod):
        self.design = design
        self.lod = lod  # 3 editable master, 2 near, 1 medium, 0 distant
        self.rng = random.Random(design['seed'])
        self.colors = COLORS.copy()
        self.parts = []
        self.w, self.d, self.h, self.rise = (
            design[key]/design['scale'] for key in ('width','depth','height','rise'))
        self.kind = design['archetype']
        self.variant = design['variant']

    def add(self, role, color, verts, faces, p=0):
        if color not in self.colors or not all(isfinite(c) for v in verts for c in v):
            raise ValueError('Invalid part: ' + role)
        self.parts.append(Part(role, color, verts, faces, p))

    def loft(self, role, color, base, top, p=0):
        # Both contours are CCW when viewed from the top.
        n = len(base)
        sides = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(role,color,base+top,[tuple(reversed(range(n))),tuple(range(n,2*n)),*sides],p)

    def box(self, role, color, center, dims, p=0, axes=((1,0,0),(0,1,0),(0,0,1))):
        if min(dims) <= 0:
            raise ValueError('Invalid dimensions: '+role)
        u,v,w = [tuple(x*size*.5 for x in a) for a,size in zip(axes,dims)]
        def layer(z):
            return [tuple(c+x*i+y*j+z*k for c,i,j,k in zip(center,u,v,w))
                    for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.loft(role,color,layer(-1),layer(1),p)

    def beam(self, role, color, a, b, width, p=0):
        vec = tuple(y-x for x,y in zip(a,b))
        z = unit(vec)
        x = unit(cross((0,1,0) if abs(z[1]) < .95 else (1,0,0),z))
        self.box(role,color,tuple((i+j)/2 for i,j in zip(a,b)),
                 (width,width,sqrt(sum(i*i for i in vec))),p,(x,cross(z,x),z))

    def prism(self, role, color, profile, y, depth, p=0):
        # CCW profile in XZ faces negative Y.
        self.loft(role,color,*[[(x,y+sign*depth/2,z) for x,z in profile]
                               for sign in (1,-1)],p)

    def drum(self, role, color, center, radii, height, n=12, p=0, taper=1):
        x,y,z = center
        rx,ry = radii
        def ring(level,f):
            return [(x+rx*f*cos(2*pi*i/n),y+ry*f*sin(2*pi*i/n),level) for i in range(n)]
        self.loft(role,color,ring(z-height/2,1),ring(z+height/2,taper),p)

    def tuft(self, role, color, x,y,z,r,p=0):
        self.drum(role,color,(x,y,z+r*.48),(r*.92,r*.79),r,5,p,.48)
        part = self.parts[-1]
        part.vertices = [(i,j,k+self.rng.uniform(-.23,.23)*r if a>=5 else k)
                         for a,(i,j,k) in enumerate(part.vertices)]
        # Fan the uneven crown into planar triangles.
        part.faces[1:2] = [(5,i,i+1) for i in range(6,9)]

    def finish(self):
        # Never decimate a roof, remove a support or split an ornament group.
        limit = [250,800,2500,120000][self.lod]
        kept = []
        left = limit
        for priority in sorted({a.priority for a in self.parts}):
            group = [a for a in self.parts if a.priority == priority]
            cost = sum(a.cost for a in group)
            if cost <= left:
                kept.extend(group)
                left -= cost
            elif not priority:
                raise ValueError(f'{self.kind} level {self.lod} requires {cost} triangles')
        self.parts = kept
        return self
