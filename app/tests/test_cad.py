import unittest, tempfile, hashlib, math, sys, xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from io import BytesIO
from backend.geometry import *
from backend.render import svg,pdf
from geometry_compare import assert_equivalent,assert_disjoint
from native_oracles import check_fixture, compare_drawings
from pypdf import PdfReader

def adapted(layout, views):
    # Preserve RC4-R1 oracle input contract: centred, scaled, Y-up records.
    converted={}
    for name,r in views.items():
        b=layout.views[name].model_bounds;s=layout.scale;cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
        def conv(rec):
            q=dict(rec);q['points']=[((x-cx)*s,(y-cy)*s) for x,y in rec['points']];q['length']*=s
            if 'radius' in q:q['radius']*=s;q['center']=((q['center'][0]-cx)*s,(q['center'][1]-cy)*s)
            return q
        converted[name]={k:[conv(rec) for rec in records] for k,records in r.items()}
    return SimpleNamespace(layout=layout,report={'views':converted})

class CAD(unittest.TestCase):
    def test_no_freecad(self):
        self.assertFalse(any(k=='FreeCAD' or k.startswith('FreeCAD.') for k in sys.modules))
    def test_roundtrip_and_oracles(self):
        with tempfile.TemporaryDirectory() as d:
            for fid in M01_FIXTURES:
                with self.subTest(fid=fid):
                    p=Path(d)/(fid+'.step');s,sha=roundtrip(fid,p);l,v,c=drawing(s);a=adapted(l,v);check_fixture(fid,a)
                    self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),sha)
                    self.assertTrue(passing(c));self.assertEqual(len(s.Solids()),1)
                    for rec in v.values():assert_disjoint(rec['visible'],rec['hidden'])
    def test_invariance(self):
        for fid in M01_FIXTURES:
            s=build(fid);l,v,_=drawing(s,scale=1);a=adapted(l,v)
            for convention,scale,hidden in [('Third angle',1,True),('First angle',.5,True),('First angle',1,False)]:
                l2,v2,_=drawing(s,convention=convention,scale=scale,hidden=hidden);b=adapted(l2,v2);compare_drawings(a,b,('visible','hidden') if hidden else ('visible',))
                for k in v2:
                    self.assertAlmostEqual(l2.views[k].size[0],l.views[k].size[0]*scale)
                    if not hidden:self.assertFalse(v2[k]['hidden'])
                if convention=='Third angle':self.assertGreater(l2.views['Right'].center[0],l2.views['Front'].center[0])
    def test_orientation(self):
        for fid in M01_FIXTURES:
            for front in frames.__globals__['FRONTS']:
                l,v,c=drawing(build(fid),front=front);self.assertTrue(passing(c))
        # Distinguish rear-facing pocket from front-facing pocket.
        v=hlr(build('OF-S09'),frames()['Rear']);self.assertEqual(len(v['visible']),4);self.assertEqual(len(v['hidden']),4)
        from native_oracles import rectangle
        assert_equivalent(v['hidden'],[line(a,b) for a,b in rectangle(-21,6,-9,16)])
    def test_export(self):
        l,v,_=drawing(build('OF-S04'));root=ET.fromstring(svg(l,v,'OF-S04'));self.assertEqual(root.attrib['viewBox'],'0 0 297 210');self.assertEqual(len(root.findall('.//{http://www.w3.org/2000/svg}circle')),1)
        doc=PdfReader(BytesIO(pdf(l,v,'OF-S04')),strict=True);p=doc.pages[0];self.assertAlmostEqual(float(p.mediabox.width)*25.4/72,297,places=3);self.assertAlmostEqual(float(p.mediabox.height)*25.4/72,210,places=3);self.assertIn(b' c',p.get_contents().get_data())
    def test_actual_svg_scale_and_placement(self):
        ns={'s':'http://www.w3.org/2000/svg'}
        for fid in ('OF-S04','OF-S09'):
            s=build(fid)
            for conv in ('First angle','Third angle'):
                for scale in (1,.5):
                    l,v,_=drawing(s,convention=conv,scale=scale)
                    root=ET.fromstring(svg(l,v,fid));self.assertEqual(root.attrib['width'],'297mm')
                    def extent(name):
                        ls=root.findall(f'.//s:g[@id="{name}-visible"]/s:line',ns)
                        xs=[float(e.attrib[k]) for e in ls for k in ('x1','x2')];ys=[float(e.attrib[k]) for e in ls for k in ('y1','y2')]
                        return max(xs)-min(xs),max(ys)-min(ys),(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
                    w,d,h=ALL_FIXTURES[fid]['dimensions'];f,t,r,z=[extent(k) for k in ('Front','Top','Right','Left')]
                    for a,b in zip((f,t,r,z),((w,h),(w,d),(d,h),(d,h))):
                        self.assertAlmostEqual(a[0],b[0]*scale,places=6);self.assertAlmostEqual(a[1],b[1]*scale,places=6)
                    self.assertAlmostEqual(f[2],t[2]);self.assertAlmostEqual(f[3],r[3]);self.assertAlmostEqual(f[3],z[3]);self.assertEqual(r[2]<f[2],conv=='First angle');self.assertEqual(t[3]>f[3],conv=='First angle')
                    if fid=='OF-S04':
                        c=root.find('.//s:circle',ns);self.assertAlmostEqual(float(c.attrib['r']),8*scale)
    def test_admission(self):
        with tempfile.TemporaryDirectory() as d:
            for name,content in [('bad.step',b'junk'),('empty.step',b''),('bad.FCStd',b'ISO-10303-21;')]:
                p=Path(d)/name;p.write_bytes(content)
                with self.assertRaises(ValueError):read_step(p)
    def test_complete_three_fixtures(self):
        from native_oracles import rectangle
        for fid in M01_FIXTURES:
            l,v,_=drawing(build(fid));w,d,h=ALL_FIXTURES[fid]['dimensions'];boxes={'Front':(0,0,w,h),'Top':(0,0,w,d),'Right':(0,0,d,h),'Left':(-d,0,0,h)}
            for k,b in boxes.items():
                expected=[line(a,z) for a,z in rectangle(*b)]
                if k=='Front' and fid=='OF-S04':
                    from geometry_compare import circular
                    expected.append(circular((22,12),8))
                if k=='Front' and fid=='OF-S09':expected.extend(line(a,z) for a,z in rectangle(9,6,21,16))
                assert_equivalent(expected,v[k]['visible'])
                n=0 if fid=='OF-S01' or k=='Front' else (2 if fid=='OF-S04' else 3)
                self.assertEqual(len(v[k]['hidden']),n)

if __name__=='__main__':unittest.main()
