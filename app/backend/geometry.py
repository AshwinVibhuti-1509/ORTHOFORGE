"""One CAD kernel: CadQuery/OCP. Exact-mode HLR; straight and circular interval output."""
from pathlib import Path
import math, hashlib
import cadquery as cq
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.BRepAdaptor import BRepAdaptor_Curve
from orthoforge.domain.projection import Bounds, frames, dot
from orthoforge.domain.fixtures import ALL_FIXTURES
from orthoforge.domain.layout import make_layout, check_alignment, passing
from backend.coverage import arc_intervals, circular, union

MAX_BYTES=10*1024*1024
EPS=1e-7 # numerical identity, not engineering acceptance tolerance
SUPPORTED=tuple(ALL_FIXTURES) # Frozen 17-fixture regression scope; AVAILABLE is the complete catalogue.
from backend.catalogue import AVAILABLE, ACADEMIC_FIXTURES, CATALOGUE
M01_FIXTURES=('OF-S01','OF-S04','OF-S09')

def build(fid):
    box=cq.Solid.makeBox
    def B(w,d,h,pos=(0,0,0)): return box(w,d,h,cq.Vector(*pos))
    def C(r,h,pos,axis=(0,0,1)): return cq.Solid.makeCylinder(r,h,cq.Vector(*pos),cq.Vector(*axis))
    def prism(points,d):
        wire=cq.Wire.makePolygon([cq.Vector(x,0,z) for x,z in points],close=True)
        return cq.Solid.extrudeLinear(wire,[],cq.Vector(0,d,0))
    if fid=='OF-S01': s=B(60,40,30)
    elif fid=='OF-S02': s=B(70,40,15).fuse(B(25,40,20,(0,0,15)))
    elif fid=='OF-S03': s=B(70,20,20).fuse(B(25,50,20))
    elif fid=='OF-S04': s=B(60,40,30).cut(C(8,42,(22,-1,12),(0,1,0)))
    elif fid=='OF-S05': s=B(60,40,30).cut(C(7,19,(20,15,12)))
    elif fid=='OF-S06': s=C(20,50,(20,20,0))
    elif fid=='OF-S07': s=prism([(0,0),(60,0),(60,45)],40)
    elif fid=='OF-S08': s=B(90,60,20).fuse(B(30,60,20,(0,0,20))).cut(C(5,42,(15,30,-1))).cut(B(15,12,9,(55,12,12)))
    elif fid=='OF-S09': s=B(48,32,28).cut(B(12,12,10,(9,-1,6)))
    elif fid=='OF-G01': s=B(100,60,40)
    elif fid=='OF-G02': s=B(100,60,20).fuse(B(40,60,20,(0,0,20)))
    elif fid=='OF-G03': s=B(100,60,30).cut(B(60,40,30,(40,20,0)))
    elif fid=='OF-G04': s=B(100,60,40).cut(C(10,42,(50,30,-1)))
    elif fid=='OF-G05': s=B(100,60,40).cut(C(10,13,(50,30,28)))
    elif fid=='OF-G06': s=C(25,70,(25,25,0))
    elif fid=='OF-G07': s=prism([(0,0),(100,0),(100,60),(0,20)],60)
    elif fid=='OF-G08': s=B(100,60,20).fuse(B(40,60,20,(0,0,20))).cut(C(8,42,(20,30,-1))).cut(B(20,15,9,(60,10,12)))
    elif fid in ACADEMIC_FIXTURES:
        from backend.academic import construct
        s=construct(fid)
    else: raise ValueError('Unknown fixture')
    return validate(s.clean())

def validate(shape):
    from OCP.TopoDS import TopoDS_Iterator
    from OCP.TopAbs import TopAbs_COMPOUND, TopAbs_SOLID
    leaves=[]
    def visit(sh):
        if sh.ShapeType()==TopAbs_SOLID: leaves.append(sh); return
        if sh.ShapeType()!=TopAbs_COMPOUND: raise ValueError('Unsupported standalone topology')
        it=TopoDS_Iterator(sh)
        while it.More(): visit(it.Value()); it.Next()
    visit(shape.wrapped)
    if len(leaves)!=1 or not shape.isValid(): raise ValueError('Expected one valid solid, no standalone topology')
    s=cq.Shape.cast(leaves[0])
    if len(s.Faces())>2000 or len(s.Edges())>10000: raise ValueError('Topology exceeds limits')
    if not math.isfinite(s.Volume()) or s.Volume()<=0: raise ValueError('Invalid volume')
    b=bounds(s)
    if max(b.dimensions)>10000 or max(abs(x) for x in (*b.low,*b.high))>1e6: raise ValueError('Unsupported model extent or position')
    return s

def bounds(s):
    b=s.BoundingBox();return Bounds((b.xmin,b.ymin,b.zmin),(b.xmax,b.ymax,b.zmax))

def read_step(path):
    p=Path(path)
    if p.suffix.lower() not in ('.step','.stp') or not p.is_file(): raise ValueError('Only regular STEP/STP files admitted')
    if not 0<p.stat().st_size<=MAX_BYTES: raise ValueError('STEP size outside permitted range')
    raw=p.read_bytes()
    if not raw.lstrip().startswith(b'ISO-10303-21;') or b'END-ISO-10303-21;' not in raw[-4096:]: raise ValueError('Invalid STEP envelope')
    shapes=cq.importers.importStep(str(p)).vals()
    if len(shapes)!=1:raise ValueError("Expected exactly one imported shape")
    return validate(shapes[0])

def roundtrip(fid,path):
    s=build(fid);s.exportStep(str(path));before=hashlib.sha256(path.read_bytes()).hexdigest();s=read_step(path)
    exp=CATALOGUE[fid]
    if max(abs(a-b) for a,b in zip(bounds(s).dimensions,exp['dimensions']))>.01 or (exp['volume'] is not None and abs(s.Volume()-exp['volume'])>.1): raise AssertionError('STEP roundtrip disagrees with analytical fixture')
    return s,before

def line(a,b):return {'type':'Line','points':[a,b],'length':math.dist(a,b)}

def edge_record(e):
    a=e.startPoint().toTuple();b=e.endPoint().toTuple();typ=e.geomType();length=e.Length()
    if not math.isfinite(length) or length<=EPS:return None
    if typ=='LINE': return line(a[:2],b[:2])
    if typ=='CIRCLE':
        c=BRepAdaptor_Curve(e.wrapped);lo,hi=c.FirstParameter(),c.LastParameter()
        pts=[(p.X(),p.Y()) for p in (c.Value(lo+(hi-lo)*t) for t in (0,.25,.5,.75,1))]
        return {'type':'Circle','points':pts,'length':length,'center':e.arcCenter().toTuple()[:2],'radius':e.radius()}
    if typ=='BSPLINE':
        # Edge-on circles may be returned as collinear spline segments. Verify
        # ALL control poles lie on the line and length matches endpoint span.
        c=BRepAdaptor_Curve(e.wrapped).BSpline();ps=[c.Pole(i) for i in range(1,c.NbPoles()+1)]
        dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy)
        if d>EPS and abs(d-length)<EPS and all(abs(dx*(p.Y()-a[1])-dy*(p.X()-a[0]))/d<EPS and abs(p.Z())<EPS for p in ps):
            return line(a[:2],b[:2])
    raise ValueError('Unsupported projected curve: '+typ+'; RC1 fails closed rather than tessellating drawing geometry')

def line_intervals(rec, others):
    a,b=rec['points'];d=rec['length'];u=((b[0]-a[0])/d,(b[1]-a[1])/d)
    intervals=[]
    for r in others:
        if r['type']!='Line':continue
        q=[(p[0]-a[0],p[1]-a[1]) for p in r['points']]
        if any(abs(u[0]*y-u[1]*x)>EPS for x,y in q):continue
        lo,hi=sorted(dot(u,p) for p in q);lo=max(0,lo);hi=min(d,hi)
        if hi>lo:intervals.append((lo,hi))
    end=0.;out=[]
    for lo,hi in sorted(intervals):
        if lo>end+EPS:out.append(line(tuple(a[i]+end*u[i] for i in range(2)),tuple(a[i]+lo*u[i] for i in range(2))))
        end=max(end,hi)
    if d>end+EPS:out.append(line(tuple(a[i]+end*u[i] for i in range(2)),b))
    return out

def same_circle(a,b):
    return (b['type']=='Circle' and math.dist(a['center'],b['center'])<EPS and abs(a['radius']-b['radius'])<EPS)

def subtract(records, blockers):
    # Visible precedence: subtract covered intervals, not whole supporting curves.
    out=[]
    for r in records:
        if r['type']=='Line':out.extend(line_intervals(r,blockers+out))
        elif r['type']=='Circle':
            occupied=union([ab for b in blockers+out if same_circle(r,b) for ab in arc_intervals(b)])
            for lo,hi in arc_intervals(r):
                end=lo
                for a,b in occupied:
                    if b<=end or a>=hi:continue
                    if min(a,hi)>end+EPS/r['radius']:
                        out.append(circular(r['center'],r['radius'],end,min(a,hi)-end))
                    end=max(end,b)
                if hi>end+EPS/r['radius']:
                    out.append(circular(r['center'],r['radius'],end,hi-end))
        else:raise ValueError('Unsupported projected curve')
    return out

def hlr(s,frame):
    algo=HLRBRep_Algo();algo.Add(s.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(*frame.n),gp_Dir(*frame.u))))
    algo.Update();algo.Hide();h=HLRBRep_HLRToShape(algo)
    def extract(names):
        records=[]
        for name in names:
            sh=getattr(h,name)()
            if sh.IsNull():continue
            if not BRepLib.BuildCurves3d_s(sh):raise ValueError('Unable to construct projected curves')
            for e in cq.Shape.cast(sh).Edges():
                r=edge_record(e)
                if r:records.append(r)
        return records
    v=subtract(extract(('VCompound','OutLineVCompound','Rg1LineVCompound')),[])
    hidden=subtract(extract(('HCompound','OutLineHCompound')),v)
    if not v:raise ValueError('No projected visible geometry')
    return {'visible':v,'hidden':hidden}

def record_bounds(records):
    points=[]
    for r in records:
        if r['type']=='Circle':
            x,y=r['center'];d=r['radius'];points.extend(r['points'])
            for lo,hi in arc_intervals(r):
                for theta in (0,math.pi/2,math.pi,3*math.pi/2,2*math.pi):
                    if lo-1e-10<=theta<=hi+1e-10:points.append((x+d*math.cos(theta),y+d*math.sin(theta)))
        else:points.extend(r['points'])
    return (min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points))

def drawing(s,front='-Y',convention='First angle',scale=None,hidden=True):
    b=bounds(s);layout=make_layout(b,front,convention,scale);views={};raw={}
    for name,p in layout.views.items():
        rec=hlr(s,frames(front)[name]); box=record_bounds(rec['visible']);cx=(p.model_bounds[0]+p.model_bounds[2])/2;cy=(p.model_bounds[1]+p.model_bounds[3])/2
        raw[name]=(tuple((v-c)*layout.scale for v,c in zip(box,(cx,cy,cx,cy))),p.center)
        if not hidden:rec['hidden']=[]
        views[name]=rec
    planned=check_alignment(layout,raw)
    checks={k:v for k,v in planned.items() if k.endswith('_extent_mm') or k.endswith('_centering_mm')}
    if not passing(checks):raise ValueError('Extracted geometry extent/centering checks failed: '+str(checks))
    return layout,views,checks

def mesh(s):
    vertices,triangles=s.tessellate(.15,.15)
    if len(triangles)>150000:raise ValueError('Preview mesh exceeds limit')
    return {'vertices':[v.toTuple() for v in vertices],'triangles':triangles}
