"""Decode the subset of GLB 2 emitted by this generator, including mesh buffers."""
from hashlib import sha256
import json
import struct
import numpy as np

LIMITS = {'master': 200000, 'R0': 2500, 'R1': 800, 'R2': 250}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def inspect_glb(path, tier):
    raw = path.read_bytes()
    check(1000<len(raw)<=8000000,'File outside size budget')
    magic,version,size,n,kind = struct.unpack_from('<4sIII4s',raw)
    check((magic,version,size,kind)==(b'glTF',2,len(raw),b'JSON'),'Invalid GLB header')
    doc = json.loads(raw[20:20+n])
    size,kind = struct.unpack_from('<I4s',raw,20+n)
    buf = memoryview(raw)[28+n:]
    check(kind==b'BIN\0' and len(buf)==size and len(doc['buffers'])==1 and
          doc['buffers'][0]['byteLength']<=size and 'uri' not in doc['buffers'][0],
          'Invalid binary chunk')
    check(not doc.get('cameras') and not doc.get('extensions',{}).get('KHR_lights_punctual'),
          'Studio object in export')
    for view in doc['bufferViews']:
        offset = view.get('byteOffset',0)
        check(view['buffer']==0 and offset>=0 and 0<view['byteLength']<=size-offset,
              'Bad buffer view')
    for image in doc.get('images',[]):
        check('bufferView' in image and 'uri' not in image,'External texture')
    def read(index, kind):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        dtype = np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        check(a['type']==kind and (dtype.kind=='f')==(kind!='SCALAR'),'Unexpected accessor')
        length = {'SCALAR':1,'VEC3':3,'VEC2':2}[kind]
        count = a['count']
        stride = view.get('byteStride',length*dtype.itemsize)
        start = a.get('byteOffset',0)
        check(count>0 and start>=0 and stride>=length*dtype.itemsize and
              start+(count-1)*stride+length*dtype.itemsize<=view['byteLength'],'Bad accessor')
        array = np.ndarray((count,length),dtype,buf,view.get('byteOffset',0)+start,
                           strides=(stride,dtype.itemsize))
        check(np.isfinite(array).all(),'Non-finite attribute')
        return array
    triangles = 0
    digest = sha256()
    points = []
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            check(prim.get('mode',4)==4,'Unsupported primitive')
            v = read(prim['attributes']['POSITION'],'VEC3')
            idx = read(prim['indices'],'SCALAR').reshape(-1,3)
            check(idx.max()<len(v),'Index outside vertex buffer')
            a,b,c = v[idx].transpose(1,0,2)
            area = np.linalg.norm(np.cross(b-a,c-a),axis=1)
            check(area.min()>1e-12,'Degenerate triangle '+mesh.get('name',''))
            triangles += len(idx)
            digest.update(v.tobytes())
            digest.update(idx.tobytes())
            points.append(v)
            if tier!='master':
                uv = read(prim['attributes']['TEXCOORD_0'],'VEC2')
                check(len(uv)==len(v) and uv.min()>=0 and uv.max()<=1,'Invalid atlas UV')
    check(0<triangles<=LIMITS[tier],'Invalid triangle count')
    count = len(doc['materials'])
    if tier!='master':
        check(count<=2 and len(doc['meshes'])==1 and doc.get('images'),'Runtime batching failed')
    coords = np.concatenate(points)
    check(abs(float(coords[:,1].min()))<.0001,'Not grounded')
    return dict(triangles=triangles,materials=count,bytes=len(raw),geometry_hash=digest.hexdigest(),
                extent=np.ptp(coords,axis=0).round(4).tolist(),sha256=sha256(raw).hexdigest())
