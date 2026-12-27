"""Exact palette atlas for generated constant-color, non-emissive materials.
Complex and emissive shaders remain untouched. No lighting is baked.
"""
import bpy, math
def atlas(obj):
 slots=list(obj.data.materials)
 colors={}
 for i,m in enumerate(slots):
  if not m or not m.use_nodes:continue
  nodes=m.node_tree.nodes
  bs=nodes.get('Principled BSDF')
  if not bs or len(nodes)!=2:continue
  if any(s.is_linked for s in bs.inputs):continue
  if bs.inputs['Emission Strength'].default_value!=0:continue
  if abs(bs.inputs['Roughness'].default_value-.85)>.001 or bs.inputs['Metallic'].default_value!=0:continue
  colors[i]=tuple(bs.inputs['Base Color'].default_value)
 if len(colors)<2:return
 palette=list(dict.fromkeys(colors.values()))
 side=2**math.ceil(math.log2(max(2,math.ceil(math.sqrt(len(palette))))))
 image=bpy.data.images.new('RuntimePalette',width=side,height=side,alpha=True,float_buffer=False)
 image.colorspace_settings.name='sRGB'
 pixels=[0.0]*(side*side*4)
 for i,c in enumerate(palette):
  pixels[i*4:i*4+4]=[12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055 for x in c[:3]]+[c[3]]
 image.pixels.foreach_set(pixels);image.update();image.pack()
 mat=bpy.data.materials.new('RuntimePalette');mat.use_nodes=True
 bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.85
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;tex.interpolation='Closest'
 uv=obj.data.uv_layers.get('PaletteUV') or obj.data.uv_layers.new(name='PaletteUV')
 node=mat.node_tree.nodes.new('ShaderNodeUVMap');node.uv_map=uv.name
 mat.node_tree.links.new(node.outputs['UV'],tex.inputs['Vector'])
 mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
 idx=len(slots);obj.data.materials.append(mat)
 for p in obj.data.polygons:
  if p.material_index not in colors:continue
  k=palette.index(colors[p.material_index])
  for loop in p.loop_indices:uv.data[loop].uv=((k%side+.5)/side,(k//side+.5)/side)
  p.material_index=idx
