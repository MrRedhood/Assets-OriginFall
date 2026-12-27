"""Bake a small swatch atlas with an inset shingle field for mobile roofs."""
import bpy
import numpy as np
from geometry import EMISSION


def bitmap(name, array, srgb=False):
    h,w = array.shape[:2]
    image = bpy.data.images.new(name,width=w,height=h,alpha=False)
    image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    if srgb:
        array = np.where(array<.0031308,array*12.92,1.055*array**(1/2.4)-.055)
    rgba = np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3] = array.clip(0,1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    return image


def atlas(obj,model):
    mesh = obj.data
    mats = list(mesh.materials)
    names = [mat.name for mat in mats]
    n = 256 if model.lod==2 else 128
    color = np.zeros((n,n,3))
    normal = np.zeros_like(color)
    normal[:,:,:] = (.5,.5,1.)
    occlusion = np.ones_like(color)
    cell = n//8
    for i,name in enumerate(names):
        x,y = i%8*cell,i//8*cell
        color[y:y+cell,x:x+cell] = model.colors[name]
    if len(names)>32:
        raise ValueError('Palette overflow')
    tiled = 'gable' in model.design['roof_type'] and model.lod==2
    if tiled:
        # Project rows along the slope. Bake the grout, height derivative and
        # recess shadow once per roof in the upper half of the atlas.
        yy,xx = np.mgrid[:n//2,:n]
        u = (xx-4)/(n-9)*round((model.d+.72)/.38)
        v = (yy-4)/(n//2-9)*round(((model.w/2+.4)**2+model.rise**2)**.5/.325)
        dist = np.minimum(abs(u-u.round()),abs(v-v.round()))
        height = np.clip(dist*8,0,1)
        gy,gx = np.gradient(height)
        normals = np.stack([-gx,-gy,np.ones_like(gx)],axis=-1)
        normal[n//2:] = .5+.5*normals/np.linalg.norm(normals,axis=-1,keepdims=True)
        occlusion[n//2:] = (.64+.36*height)[:,:,None]
        variation = 1+.097*np.sin(41*u.astype(int)+13*v.astype(int))
        color[n//2:] = (variation*(.43+.57*height))[:,:,None]*model.colors['tile2']
    mat = bpy.data.materials.new('ExteriorAtlas')
    mat.use_nodes = True
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    bs = nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = .68
    def texture(name,data,srgb=False):
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = bitmap(name,data,srgb)
        return tex.outputs['Color']
    links.new(texture('Albedo',color,True),bs.inputs['Base Color'])
    if tiled:
        bump = nodes.new('ShaderNodeNormalMap')
        links.new(texture('TileNormals',normal),bump.inputs['Color'])
        links.new(bump.outputs['Normal'],bs.inputs['Normal'])
        group = bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree')
        group.interface.new_socket(name='Occlusion',in_out='INPUT',socket_type='NodeSocketFloat')
        out = nodes.new('ShaderNodeGroup')
        out.node_tree = group
        links.new(texture('TileOcclusion',occlusion),out.inputs['Occlusion'])
    uv = mesh.uv_layers.new(name='AtlasUV')
    new_indices = []
    lamps = []
    # The eaves, annexes and porch roofs can use the same tile color but
    # have independent local dimensions. Only the main slopes use this UV frame.
    roles = [part.role for part in model.parts for _ in part.faces]
    for face in mesh.polygons:
        idx = face.material_index
        name = names[idx]
        if name in EMISSION and idx not in lamps:
            lamps.append(idx)
        new_indices.append(1+lamps.index(idx) if idx in lamps else 0)
        for corner in face.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[corner].vertex_index].co/model.design['scale']
            if tiled and roles[face.index]=='slope' and face.normal.z>.45:
                half = model.w/2+(.66 if model.kind=='alpine_chalet' else .395)
                u = .5+y/(model.d+.72)
                v = 1-(abs(x)-.07*abs(face.normal.x))/half
                if face.normal.x<0:
                    u = 1-u
                uv.data[corner].uv = ((4.5+u*(n-9))/n,.5+(4.5+v*(n//2-9))/n)
            else:
                # Finite area even on solid swatches, for tangent generation.
                a,b = [(x,y),(y,z),(x,z)][0 if abs(face.normal.z)>.55 else
                                           1 if abs(face.normal.x)>.55 else 2]
                uv.data[corner].uv = ((idx%8+.5+a/100)/8,(idx//8+.5+b/100)/8)
    mesh.materials.clear()
    mesh.materials.append(mat)
    for i in lamps:
        mesh.materials.append(mats[i])
    mesh.polygons.foreach_set('material_index',new_indices)
    mesh.update()
