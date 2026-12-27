"""Run outside Blender with python -m unittest discover -s tests."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from architecture import PROFILES,plan
from assembly import assemble
from structural_quality import audit


class Buildings(unittest.TestCase):
    def test_matrix(self):
        for kind in PROFILES:
            for i,(shape,size,scale) in enumerate([
                    ('classic','standard',1), ('compact','small',.5),
                    ('wide','large',1.1), ('deep','monumental',2)]):
                with self.subTest(kind=kind,shape=shape):
                    spec = plan(i,kind,size=size,scale=scale,shape=shape)
                    counts = []
                    for lod,limit in enumerate((250,800,2500,120000)):
                        m = assemble(spec,lod)
                        audit(m)
                        count = sum(p.cost for p in m.parts)
                        self.assertLessEqual(count,limit)
                        counts.append(count)
                    self.assertTrue(all(a<b for a,b in zip(counts,counts[1:])),counts)

    def test_canopy_must_arch(self):
        m = assemble(plan(0,'future_transit'),2)
        for part in m.parts:
            if part.role=='canopy':
                part.vertices = [(x,y,m.h) for x,y,z in part.vertices]
        with self.assertRaisesRegex(ValueError,'canopy'):
            audit(m)

    def test_roof_tiles_follow_slope(self):
        m = assemble(plan(0,'alpine_chalet'),3)
        tile = next(p for p in m.parts if p.role=='shingle')
        tile.vertices = [(x,y,z+.4) for x,y,z in tile.vertices]
        with self.assertRaisesRegex(ValueError,'shingle'):
            audit(m)

    def test_clear_entrance(self):
        m = assemble(plan(0,'modern_factory'),2)
        m.box('guard','gold',(0,-m.d/2-.5,1),(1,.5,2))
        with self.assertRaisesRegex(ValueError,'Blocked entrance'):
            audit(m)

    def test_landmark_cannot_disappear_at_distance(self):
        m = assemble(plan(0,'stone_farmhouse'),0)
        m.parts = [p for p in m.parts if p.role!='silo cap']
        with self.assertRaisesRegex(ValueError,'Missing landmark'):
            audit(m)

    def test_invalid_requests(self):
        for request in (dict(scale=0),dict(scale=float('nan')),dict(shape='unknown'),
                        dict(era='modern',requested='village_inn'),dict(function='unknown')):
            with self.assertRaises(ValueError):
                plan(0,**request)

    def test_determinism(self):
        a,b = [assemble(plan(7),2).parts for _ in range(2)]
        self.assertEqual(a,b)
        self.assertNotEqual(a,assemble(plan(7,attempt=1),2).parts)
        self.assertEqual(plan(0,function='transport')['archetype'],'future_transit')
