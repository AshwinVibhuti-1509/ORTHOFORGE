"""RVCE educational library regression checks using genuine STEP and HLR."""
import hashlib,json,unittest,tempfile
from pathlib import Path
from backend.catalogue import SPECIFICATIONS,ACADEMIC_FIXTURES,CATALOGUE,AVAILABLE
from backend.geometry import SUPPORTED,build,read_step,roundtrip,drawing,passing,bounds
from backend.render import svg,pdf
from backend.verify_output import verify_svg,verify_pdf
from backend.coverage import assert_disjoint
from backend.server import bootstrap
from academic_checks import verify_reconstruction,compare_raw

ROOT=Path(__file__).resolve().parents[1]

class AcademicModels(unittest.TestCase):
    def test_catalogue_and_frozen_sources(self):
        boot=bootstrap();self.assertEqual(len(SUPPORTED),17);self.assertEqual(len(SPECIFICATIONS),21);self.assertEqual(len(AVAILABLE),38)
        self.assertEqual(set(boot['supported']),set(CATALOGUE));self.assertEqual(set(boot['fixtures']),set(CATALOGUE))
        self.assertEqual({c:sum(s['category']==c for s in SPECIFICATIONS.values()) for c in {s['category'] for s in SPECIFICATIONS.values()}},{'RVCE — Isometric to Orthographic':8,'RVCE — Orthographic to Isometric':8,'RVCE — Learning Examples':5})
        source=ROOT/'fixtures'/'steps';digests=json.loads((source/'STEP-SHA256.json').read_text())
        self.assertEqual(set(digests),set(AVAILABLE))
        for fid,expected in digests.items():self.assertEqual(hashlib.sha256((source/(fid+'.step')).read_bytes()).hexdigest(),expected)
        for fid in SPECIFICATIONS:self.assertTrue((ROOT/'frontend'/'assets'/'models'/(fid+'.svg')).is_file())
    def test_genuine_constructors_and_step_roundtrips(self):
        with tempfile.TemporaryDirectory() as tmp:
            for fid in SPECIFICATIONS:
                with self.subTest(fid=fid):
                    verify_reconstruction(fid,build(fid));p=Path(tmp)/(fid+'.step');s,digest=roundtrip(fid,p);verify_reconstruction(fid,s);self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),digest)
    def test_frozen_steps_and_actual_exports(self):
        for fid,spec in SPECIFICATIONS.items():
            with self.subTest(fid=fid):
                s=read_step(ROOT/'fixtures'/'steps'/(fid+'.step'));l,v,c=drawing(s,spec['front']);self.assertTrue(passing(c));verify_reconstruction(fid,s,v)
                out=ROOT/'evidence'/'academic1';self.assertTrue(passing(verify_svg((out/(fid+'.svg')).read_text(encoding='utf-8'),l,v)));verify_pdf((out/(fid+'.pdf')).read_bytes(),v)
    def test_all_observers_and_visibility_scale_convention_invariance(self):
        for fid,spec in SPECIFICATIONS.items():
            s=read_step(ROOT/'fixtures'/'steps'/(fid+'.step'))
            for front in ('-Y','+X','+Y','-X'):
                with self.subTest(fid=fid,front=front):
                    l,v,c=drawing(s,front);self.assertTrue(passing(c));verify_reconstruction(fid,s,v,front)
                    for conv,scale,hidden in [('Third angle',l.scale,True),('First angle',l.scale/2,True),('First angle',l.scale,False)]:
                        l2,v2,c2=drawing(s,front,conv,scale,hidden);self.assertTrue(passing(c2));compare_raw(v,v2,hidden)
                        self.assertTrue(passing(verify_svg(svg(l2,v2,fid),l2,v2)))
                        for name in l.views:
                            self.assertAlmostEqual(l2.views[name].size[0]/l.views[name].size[0],scale/l.scale,places=8)
                        self.assertEqual(l2.views['Right'].center[0]<l2.views['Front'].center[0],conv=='First angle')
    def test_reconstruction_provenance(self):
        for fid,s in SPECIFICATIONS.items():
            self.assertEqual(s['units'],'mm');self.assertTrue(s['figure']);self.assertTrue(s['source_photo_name']);self.assertTrue(s['dimension_provenance']['assumed_for_educational_reconstruction']);self.assertTrue(s['operations']);self.assertTrue(s['feature_probes']);self.assertIn('educational reconstruction',s['reconstruction_status']);self.assertTrue(s['volume_derivation']);self.assertIn(s['front'],('-Y','+X','+Y','-X'))
