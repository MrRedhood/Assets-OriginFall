import os,json,glob,struct,sys
root=os.environ.get('ASSET_OUTPUT','generated')
errors=[]
for path in sorted(glob.glob(root+'/*.glb')):
 name=os.path.splitext(os.path.basename(path))[0]
 data=open(path,'rb').read()
 meta_path=os.path.join(root,name+'.json')
 png_path=os.path.join(root,name+'.png')
 if not os.path.isfile(png_path) or open(png_path,'rb').read(8)!=bytes.fromhex('89504e470d0a1a0a'):errors.append(name+': missing or invalid PNG preview')
 if len(data)<20 or data[:4]!=b'glTF' or struct.unpack_from('<I',data,4)[0]!=2 or struct.unpack_from('<I',data,8)[0]!=len(data):errors.append(name+': invalid GLB')
 if len(data)>8_000_000:errors.append(name+': exceeds 8 MB budget')
 if not os.path.exists(meta_path):errors.append(name+': missing metadata');continue
 meta=json.load(open(meta_path))
 if meta.get('triangles',10**9)>12000:errors.append(name+': triangle budget exceeded')
 if not any(e.startswith(name+':') for e in errors):
  meta['status']='validated'
  with open(meta_path,'w') as f:json.dump(meta,f,indent=2)
if not glob.glob(root+'/*.glb'):errors.append('No assets generated')
if errors:print('\n'.join(errors));sys.exit(1)
print('All generated GLBs validated')
