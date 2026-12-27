"""Materialize the procedural parts efficiently, preserving semantic groups for editing."""
import bpy
from collections import defaultdict
from geometry import EMISSION
from palette_atlas import atlas


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(color, rgb):
    mat = bpy.data.materials.new(color)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    if hasattr(mat, "cycles") and hasattr(mat.cycles, "emission_sampling"):
        mat.cycles.emission_sampling = "NONE"
    bs = mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb,1)
    bs.inputs['Roughness'].default_value = .29 if color in ('ocean','blue','light') else .68
    if color in ('silver','steel','iron','gold'):
        bs.inputs['Metallic'].default_value = .43
    if color in EMISSION:
        bs.inputs['Emission Color'].default_value = (*rgb,1)
        bs.inputs['Emission Strength'].default_value = 1.38
    return mat


def create(model):
    reset()
    groups = defaultdict(list)
    scale = model.design['scale']
    for part in model.parts:
        groups[part.role if model.lod==3 else 'Exterior'].append(part)
    materials = {}
    objects = []
    for role, parts in groups.items():
        verts, faces, indices, slots = [], [], [], {}
        for part in parts:
            start = len(verts)
            verts.extend(tuple(x*scale for x in v) for v in part.vertices)
            faces.extend(tuple(i+start for i in face) for face in part.faces)
            idx = slots.setdefault(part.color,len(slots))
            indices.extend([idx]*len(part.faces))
        mesh = bpy.data.meshes.new(role)
        mesh.from_pydata(verts,[],faces)
        for color in slots:
            if color not in materials:
                materials[color] = material(color,model.colors[color])
            mesh.materials.append(materials[color])
        mesh.polygons.foreach_set('material_index',indices)
        mesh.update()
        if mesh.validate(verbose=True):
            raise ValueError('Malformed input mesh '+role)
        obj = bpy.data.objects.new(role,mesh)
        bpy.context.collection.objects.link(obj)
        objects.append(obj)
        if model.lod==3 and role not in ('dome','meridian','garden shrub','petal','foliage'):
            modifier = obj.modifiers.new('Edge highlights','BEVEL')
            shortest = min((mesh.vertices[a].co-mesh.vertices[b].co).length
                           for a,b in (edge.vertices for edge in mesh.edges))
            modifier.width = min(scale*.021,shortest*.2)
            modifier.segments = 2
            modifier.harden_normals = True
            modifier.limit_method = 'ANGLE'
            modifier.angle_limit = .59
        elif model.lod<3:
            atlas(obj,model)
    bpy.context.view_layer.update()
    if model.lod==3 and model.design['era']=='catalog':
        # A bevel can shorten a sloped leg. Reground the evaluated mesh.
        from mathutils import Matrix
        graph = bpy.context.evaluated_depsgraph_get()
        floor = min(v.co.z for obj in objects for v in obj.evaluated_get(graph).data.vertices)
        if abs(floor) > 1e-6:
            for obj in objects:
                obj.data.transform(Matrix.Translation((0,0,-floor)))
            bpy.context.view_layer.update()
    return objects


def export(path):
    result = bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
        export_apply=True,export_cameras=False,export_lights=False,
        export_draco_mesh_compression_enable=False)
    if 'FINISHED' not in result:
        raise RuntimeError('GLB export failed')
