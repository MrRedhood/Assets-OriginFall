import csv
import gzip
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import catalog
import kits
import recipes


class CatalogTests(unittest.TestCase):
    def test_routes(self):
        for name,family in [('Stone bridge','bridge'),('Bus stop','stop'),
                            ('Cottage','timber_cottage'),('Fire station','shed'),
                            ('Timber Yard','yard'),('Unknown subject','review')]:
            self.assertEqual(catalog.family('BLD',name,''),family)
        self.assertEqual(catalog.family('VIR','Test',''),'ui')
        self.assertEqual(catalog.family('DOM','Test',''),'link')

    def test_source_ranges_and_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            docs=root/'docs'
            (docs/'assets').mkdir(parents=True)
            (docs/'production').mkdir()
            src=docs/'example.md.gz'
            with gzip.open(src,'wt') as f:
                f.write('## BLD-001 — Cottage\n## BLD-002 — Harbor\n')
            paths=['assets/asset_checklist.csv.gz','production/design_routing_index.csv.gz']
            for path in paths:
                with gzip.open(docs/path,'wt') as f:
                    writer=csv.writer(f)
                    writer.writerow('status profile_id source_name source_path source_start_line source_end_line role_hint_from_source visual_hint_from_source environment_hint_from_source'.split())
                    for i,name in enumerate(['Cottage','Harbor','Mismatched'],1):
                        writer.writerow(['✅' if i==2 else 'PENDING_REVIEW',f'BLD-{i:06d}',
                                         name,'docs/example.md.gz',min(i,2),min(i,2),'','',''])
            rows=list(catalog.records(root))
            self.assertEqual([x['action'] for x in rows],['draft','preserve','blocked'])
            self.assertEqual(rows[0]['lines'],[1,1])
            with gzip.open(docs/paths[0],'at') as f:
                f.write('PENDING_REVIEW,BLD-000001\n')
            with self.assertRaises(ValueError):
                list(catalog.records(root))

    def test_kits(self):
        for k in sorted(kits.KINDS):
            for n in (1,2,3):
                with self.subTest(kit=k,capacity=n):
                    spec=catalog.design(dict(id='TST-000001',family=k,name='Test',digest=k))
                    spec['capacity']=n
                    counts=[]
                    for level in range(4):
                        m=kits.build(spec,level)
                        self.assertAlmostEqual(min(v[2] for p in m.parts for v in p.vertices),0)
                        counts.append(sum(p.cost for p in m.parts))
                    self.assertTrue(0<counts[0]<counts[1]<counts[2]<=counts[3],counts)

    def test_private_recipe(self):
        card=dict(id='TST-000001',action='review',digest='rev1',name='sample')
        recipe=dict(digest='rev1',parts=[
            dict(shape='drum',role='column',color='stone',level=0,values=[0,0,1,.5,.5,2])])
        draft=recipes.apply_recipe(card,recipe)
        self.assertEqual(draft['family'],'recipe')
        model=recipes.build(catalog.design(draft),0,draft['recipe'])
        self.assertEqual(model.parts[0].role,'column')
        with self.assertRaises(ValueError):
            recipes.apply_recipe(dict(card,action='preserve'),recipe)
        with self.assertRaises(ValueError):
            recipes.apply_recipe(dict(card,digest='rev2'),recipe)
