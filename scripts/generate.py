"""Run from Blender in background mode. Each job writes to a clean review folder."""
import os
from pathlib import Path
import sys
import tempfile
import json
import traceback

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from architecture import plan
from assembly import assemble
from design_similarity import similarity, signature
from glb import inspect_glb, LIMITS
from quality import create, export
from structural_quality import audit
from studio import studio, render

OUT = Path(os.getenv('ASSET_OUTPUT','review')).resolve()


def request(index,attempt):
    options = {key:os.getenv('BUILDING_'+key.upper()) or None
               for key in ('function','climate','era')}
    return plan(index,os.getenv('BUILDING_TYPE'),**options,attempt=attempt,
                size=os.getenv('BUILDING_SIZE') or 'standard',
                shape=os.getenv('BUILDING_SHAPE') or 'auto',
                scale=os.getenv('BUILDING_SCALE') or '1')


def make(index,attempt,stage,history,card=None):
    name = f'building_{index:05d}'
    if card:
        import catalog
        name = card['id']
        design = catalog.design(card,attempt)
    else:
        design = request(index,attempt)
    views = {}
    reports = {}
    checks = {}
    resolution = int(os.getenv('PREVIEW_SIZE','1024'))
    samples = int(os.getenv('PREVIEW_SAMPLES','48'))
    if not 256<=resolution<=4096 or not 1<=samples<=512:
        raise ValueError('Invalid preview settings')
    # Sample cheaper tiers and reject near-identical designs before rendering.
    sig = None if card else signature(design)
    nearest = max((similarity(sig,x) for x in history),default=0.)
    if nearest>.978:
        raise ValueError('Too similar to an earlier design in this batch')
    for lod,tier in enumerate(('R2','R1','R0','master')):
        if design['era']=='catalog':
            import kits
            from collections import Counter
            if design['archetype']=='recipe':
                import recipes
                model = recipes.build(design,lod,card['recipe'])
            else:
                model = kits.build(design,lod)
            checks[tier] = dict(part_counts=dict(Counter(p.role for p in model.parts)))
        else:
            model = assemble(design,lod)
            checks[tier] = audit(model)
        objects = create(model)
        suffix = '' if tier=='master' else '_'+tier
        path = stage/(name+suffix+'.glb')
        export(path)
        reports[tier] = inspect_glb(path,tier)
        if tier=='master':
            scene = bpy.context.scene
            scene.unit_settings.system = 'METRIC'
            scene['architecture_plan'] = json.dumps(design)
            scene.render.engine = 'CYCLES'
            if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(
                    filepath=str(stage/(name+'.blend')),compress=True,copy=True):
                raise RuntimeError('Unable to save editable Blender file')
            setup = studio(objects)
            views['hero'] = render(setup,stage/(name+'.png'),resolution,samples=samples)
            for view in ('rear','front','top'):
                views[view] = render(setup,stage/(name+'_'+view+'.png'),
                                     max(256,resolution//2),view,max(4,samples//3))
            render(setup,stage/(name+'_R3.png'),128,samples=max(4,samples//3))
    counts = [reports[key]['triangles'] for key in LIMITS]
    if any(a<=b for a,b in zip(counts,counts[1:])):
        raise ValueError('Non-decreasing level of detail')
    data = dict(id=name,type='building',format='glb',status='needs_visual_review',
                style=design['archetype'],variation_seed=design['seed'],attempt=attempt,
                quality_tier='editable_master_with_mobile_lods',architecture_plan=design,
                geometry_qa=reports['master'],triangles=counts[0],exports=reports,
                structural_qa=checks,visual_qa=views,preview=name+'.png',
                nearest_design_score=nearest,blender=bpy.app.version_string)
    if card:
        data.update(type='catalog_draft',source_card=card,nearest_design_score=None)
    (stage/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    return sig


def main():
    start = int(os.getenv('ASSET_START','0'))
    count = int(os.getenv('ASSET_COUNT','5'))
    if start<0 or not 1<=count<=20:
        raise ValueError('Expected nonnegative index and batch size 1..20')
    OUT.mkdir(exist_ok=True,parents=True)
    history = []
    for i in range(start,start+count):
        name = f'building_{i:05d}'
        if any(OUT.glob(name+'[._]*')):
            raise FileExistsError(f'{name} already exists. Use a new output folder or start index.')
        request(i,0)
        for attempt in range(3):
            try:
                with tempfile.TemporaryDirectory(dir=OUT,prefix='.stage-') as temp:
                    stage = Path(temp)
                    sig = make(i,attempt,stage,history)
                    for file in sorted(stage.iterdir(),key=lambda f:f.suffix=='.json'):
                        file.replace(OUT/file.name)
                    history.append(sig)
                print('GENERATED',name,flush=True)
                break
            except ValueError:
                if attempt==2:
                    raise
                traceback.print_exc()


if __name__=='__main__':
    main()
