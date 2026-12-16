import asyncio, tempfile, unittest, math, sys, os, hashlib
from pathlib import Path
from unittest.mock import patch
import cadquery as cq
from backend.geometry import *
from backend.render import svg,pdf
from backend.verify_output import verify_svg,verify_pdf
from backend.coverage import circular,assert_equivalent,assert_disjoint
from backend.server import run_worker
from native_oracles import check_fixture,compare_drawings
from test_cad import adapted

class ExpandedCAD(unittest.TestCase):
    def test_all_roundtrips(self):
        with tempfile.TemporaryDirectory() as d:
            for fid in SUPPORTED:
                with self.subTest(fid=fid):
                    p=Path(d)/(fid+'.step');s,digest=roundtrip(fid,p);l,v,c=drawing(s);check_fixture(fid,adapted(l,v));verify_svg(svg(l,v,fid),l,v);verify_pdf(pdf(l,v,fid),v);self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),digest)
    def test_all_orientations_and_invariance(self):
        for fid in SUPPORTED:
            for front in ('-Y','+X','+Y','-X'):
                with self.subTest(fid=fid,front=front):
                    s=build(fid);l,v,_=drawing(s,front);a=adapted(l,v)
                    for conv,sc,h in [('Third angle',l.scale,True),('First angle',l.scale/2,True),('First angle',l.scale,False)]:
                        b,w,_=drawing(s,front,conv,sc,h);compare_drawings(a,adapted(b,w),('visible','hidden') if h else ('visible',));verify_svg(svg(b,w,fid),b,w)
    def test_mixed_topology_direct_and_step(self):
        s=build('OF-S01')
        extras=[cq.Vertex.makeVertex(100,100,100),cq.Edge.makeLine(cq.Vector(100,100,100),cq.Vector(110,100,100)),s.Faces()[0],s.Shells()[0],build('OF-S09')]
        with tempfile.TemporaryDirectory() as d:
            for i,extra in enumerate(extras):
                with self.subTest(kind=extra.ShapeType()):
                    c=cq.Compound.makeCompound([s,extra]);p=Path(d)/f'{i}.step';c.exportStep(str(p))
                    with self.assertRaises(ValueError):validate(c)
                    with self.assertRaises(ValueError):read_step(p)
            wrapped=cq.Compound.makeCompound([cq.Compound.makeCompound([s])]);self.assertAlmostEqual(validate(wrapped).Volume(),72000)
    def test_genuine_partial_circles(self):
        s=cq.Solid.makeCylinder(20,30,cq.Vector(20,20,0)).intersect(cq.Solid.makeBox(20,40,30,cq.Vector(20,0,0)))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'half.step';s.exportStep(str(p));s=read_step(p)
            l,v,_=drawing(s);assert_equivalent(v['Top']['visible'],[circular((20,20),20,-math.pi/2,math.pi),line((20,0),(20,40))]);self.assertIn(' A ',svg(l,v,'half'));verify_svg(svg(l,v,'half'),l,v);verify_pdf(pdf(l,v,'half'),v)
    def test_circular_subtraction(self):
        c=circular((5,10),8);half=circular((5,10),8,0,math.pi)
        result=subtract([c,c],[half]);assert_equivalent(result,[circular((5,10),8,math.pi,math.pi)]);assert_disjoint(result,[half])
    def test_unsupported_ellipse_fails_closed(self):
        s=cq.Solid.makeCylinder(10,20).rotate((0,0,0),(1,0,0),30)
        with self.assertRaisesRegex(ValueError,'Unsupported projected curve'):hlr(s,frames()['Front'])
    def test_serialized_svg_mutation(self):
        l,v,_=drawing(build('OF-S04'));text=svg(l,v,'S04')
        import xml.etree.ElementTree as ET
        root=ET.fromstring(text);ns='{http://www.w3.org/2000/svg}';g=root.find(f'.//{ns}g[@id="Front-visible"]');g[0].set('x1','0')
        with self.assertRaises((ValueError,AssertionError)):verify_svg(ET.tostring(root,encoding='unicode'),l,v)
        for key,val in [('transform','translate(9 0)'),('display','none'),('opacity','0')]:
            root=ET.fromstring(text);root.find(f'.//{ns}g[@id="Front-visible"]').set(key,val)
            with self.assertRaises(ValueError):verify_svg(ET.tostring(root,encoding='unicode'),l,v)
    def test_worker_timeout_and_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);marker=p/'late'
            async def run():
                with self.assertRaises(TimeoutError):await run_worker([sys.executable,'-c',f'import time;time.sleep(1);open({str(marker)!r},"w").write("bad")'],cwd=p,env=os.environ.copy(),deadline=.1,log_path=p/'log')
                await asyncio.sleep(1.1)
            asyncio.run(run());self.assertFalse(marker.exists())
    def test_worker_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            # No sitecustomize, user site, PYTHONPATH or third-party imports in this diagnostic child.
            # This is a bounded test budget, not a production worker deadline.
            code,log=asyncio.run(run_worker([sys.executable,'-I','-S','-c','import sys;print("diagnostic",file=sys.stderr);sys.exit(7)'],cwd=p,env=os.environ.copy(),deadline=10,log_path=p/'log'))
            self.assertEqual(code,7);self.assertIn('diagnostic',log)
            self.assertIn('diagnostic',(p/'log').read_text())
