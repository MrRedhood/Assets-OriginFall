"""Re-open each exported file without Blender. Never promote an asset to approved."""
from pathlib import Path
import json
import os
import re
import struct
import zlib
from glb import LIMITS, check, inspect_glb


def png(path):
    raw = path.read_bytes()
    check(raw.startswith(b'\x89PNG\r\n\x1a\n'),'Invalid PNG '+path.name)
    offset = 8
    chunks = []
    while offset<len(raw):
        n,kind = struct.unpack_from('>I4s',raw,offset)
        end = offset+8+n
        check(zlib.crc32(raw[offset+4:end])==struct.unpack_from('>I',raw,end)[0],
              'Damaged preview '+path.name)
        chunks.append(kind)
        offset = end+4
    check(chunks and chunks[0]==b'IHDR' and chunks[-1]==b'IEND' and b'IDAT' in chunks,
          'Incomplete PNG '+path.name)


def validate(root,expected=None):
    ids = {f.stem for f in root.glob('building_*.json')}
    bases = {f.stem for f in root.glob('building_*.glb') if re.fullmatch(r'building_\d+',f.stem)}
    check(ids and ids==bases,'Missing master or metadata')
    if expected is not None:
        check(len(ids)==int(expected),'Incomplete batch')
    seen = set()
    outputs = set()
    for name in sorted(ids):
        meta = json.loads((root/(name+'.json')).read_text())
        check(meta['id']==name and meta['status']=='needs_visual_review','Bad design card')
        previous = float('inf')
        for tier in LIMITS:
            file = root/(name+('' if tier=='master' else '_'+tier)+'.glb')
            outputs.add(file)
            report = inspect_glb(file,tier)
            check(report==meta['exports'][tier],'Export mismatch '+file.name)
            if tier=='master':
                check(report['triangles']==meta['triangles'],'Incorrect triangle count')
                check(report['geometry_hash'] not in seen,'Duplicate master')
                seen.add(report['geometry_hash'])
            check(report['triangles']<previous,'LOD failed to simplify')
            previous = report['triangles']
        check((root/(name+'.blend')).stat().st_size>1024,'Missing editable source')
        for suffix in ('','_front','_rear','_top','_R3'):
            png(root/(name+suffix+'.png'))
        print(name, meta['style'], [meta['exports'][tier]['triangles'] for tier in LIMITS])
    check(set(root.glob('*.glb'))==outputs,'Unexpected GLB in review batch')


if __name__=='__main__':
    validate(Path(os.getenv('ASSET_OUTPUT','review')),os.getenv('ASSET_COUNT'))
