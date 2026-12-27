"""Orthographic product views, fitted in projected space for long and tall buildings."""
import bpy
from mathutils import Vector
from visual_quality import evaluate


def studio(objects):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.use_light_tree = False
    scene.cycles.sample_clamp_indirect = 2.5
    scene.cycles.max_bounces = 4
    import _cycles
    scene.cycles.use_denoising = bool(getattr(_cycles,'with_openimagedenoise',False))
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new('Studio sky')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.71,.812,1,1)
    bg.inputs[1].default_value = .48
    points = [o.matrix_world@v.co for o in objects for v in o.data.vertices]
    low = Vector(tuple(map(min,zip(*points))))
    high = Vector(tuple(map(max,zip(*points))))
    center = (low+high)/2
    span = max(high-low)
    for offset,energy,tint,radius in [
            ((.64,-.92,1.44),80,(1,.829,.645),.72),
            ((-.89,-.41,.66),17,(.68,.811,1),.88),
            ((.19,.92,1.27),50,(1,.89,.76),.59)]:
        bpy.ops.object.light_add(type='AREA',location=center+Vector(offset)*span)
        light = bpy.context.object
        light.data.shape = 'DISK'
        light.data.size = span*radius
        light.data.color = tint
        light.data.energy = energy*span**2
        light.rotation_euler = (center-light.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    scene.camera = cam = bpy.context.object
    cam.data.type = 'ORTHO'
    cam.data.clip_end = span*10
    return scene,points,center,span


def render(setup, path, resolution, view='hero', samples=12):
    scene,points,center,span = setup
    eye = Vector({'hero':(.81,-1.23,.755),'rear':(-1.12,.93,.617),
                  'front':(.01,-1,.19),'top':(.11,-.2,1)}[view]).normalized()
    cam = scene.camera
    orientation = (-eye).to_track_quat('-Z','Y')
    cam.rotation_euler = orientation.to_euler()
    xy = [orientation.inverted()@(p-center) for p in points]
    x,y,_ = zip(*xy)
    offset = Vector(((max(x)+min(x))/2,(max(y)+min(y))/2,0))
    cam.location = center+orientation@offset+eye*span*3
    cam.data.ortho_scale = max(max(x)-min(x),max(y)-min(y))*1.15
    scene.render.resolution_x = scene.render.resolution_y = resolution
    scene.cycles.samples = samples
    scene.render.filepath = str(path)
    scene.view_settings.exposure = -1.29
    for attempt in range(2):
        bpy.ops.render.render(write_still=True)
        try:
            return evaluate(str(path))
        except ValueError as error:
            if attempt:
                raise
            if 'framing' in str(error) or 'Clipped' in str(error):
                cam.data.ortho_scale *= 1.08
            else:
                scene.view_settings.exposure -= .65
