"""Run privately with Blender. Publish only validated draft directories."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import records
from generate import make
from validate import validate


def batch(root, output, limit, selected=(), namespace=None):
    root=root.resolve()
    output=output.resolve()
    factory=Path(__file__).resolve().parents[1]
    if output.is_relative_to(factory) or output.is_relative_to(root):
        raise ValueError('Use a separate private output folder outside both checkouts')
    if not 1<=limit<=100:
        raise ValueError('Batch limit must be 1..100')
    cards={card['id']:card for card in records(root)}
    if set(selected)-cards.keys():
        raise ValueError('Unknown catalog ID')
    if namespace and not any(key.startswith(namespace+'-') for key in cards):
        raise ValueError('Unknown namespace')
    output.mkdir(parents=True,exist_ok=True)
    summary=Counter()
    errors=[]
    attempts=0
    for key,card in cards.items():
        if (selected and key not in selected) or (namespace and not key.startswith(namespace+'-')):
            continue
        action=card['action']
        if action!='draft':
            summary[action]+=1
            if action=='blocked' or selected:
                errors.append((key,action))
            continue
        dest=output/key
        if dest.exists():
            try:
                meta=json.loads((dest/(key+'.json')).read_text())
                if meta['source_card']!=card:
                    raise ValueError('Source changed')
                validate(dest,1)
                summary['resumed']+=1
            except Exception as exc:
                errors.append((key,'Prior output needs review: '+str(exc)))
            continue
        if attempts>=limit:
            summary['queued']+=1
            continue
        attempts+=1
        for retry in range(3):
            try:
                with tempfile.TemporaryDirectory(dir=output,prefix='.draft-') as temp:
                    stage=Path(temp)/key
                    stage.mkdir()
                    make(0,retry,stage,[],card)
                    validate(stage,1)
                    stage.rename(dest)
                summary['created']+=1
                break
            except Exception as exc:
                if retry==2 or not isinstance(exc,ValueError):
                    errors.append((key,str(exc)))
                    break
    report=dict(counts=summary,failures=errors)
    with tempfile.NamedTemporaryFile('w',dir=output,delete=False) as stream:
        json.dump(report,stream,indent=2)
    os.replace(stream.name,output/'batch-report.json')
    print('CATALOG',report,flush=True)
    if errors:
        raise RuntimeError('Catalog exceptions recorded in private batch report')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('root',type=Path)
    cli.add_argument('output',type=Path)
    cli.add_argument('--limit',type=int,default=5)
    cli.add_argument('--ids',nargs='+',default=[])
    cli.add_argument('--namespace')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    batch(args.root,args.output,args.limit,args.ids,args.namespace)
