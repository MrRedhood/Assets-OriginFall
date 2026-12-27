"""Numerical preview checks; not a substitute for artistic review."""
import bpy
def evaluate(path):
 im=bpy.data.images.load(path,check_existing=False)
 try:
  import numpy as np
  pixels=np.empty(len(im.pixels),dtype=np.float32)
  im.pixels.foreach_get(pixels)
  w,h=im.size
  a=pixels.reshape(h,w,4)
  mask=a[:,:,3]>.5
  coverage=float(mask.mean())
  if not .08<coverage<.85:raise ValueError('Invalid subject framing')
  if mask[0,:].any() or mask[-1,:].any() or mask[:,0].any() or mask[:,-1].any():raise ValueError('Clipped preview')
  lum=a[:,:,:3][mask]@np.array([.2126,.7152,.0722])
  mean=float(lum.mean());contrast=float(lum.std())
  if not .04<mean<.95 or contrast<.025:raise ValueError('Poor exposure or contrast')
  return dict(coverage=coverage,luminance=mean,contrast=contrast,review='numerical_only')
 finally:bpy.data.images.remove(im)
