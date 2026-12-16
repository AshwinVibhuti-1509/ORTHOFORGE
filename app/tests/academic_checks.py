"""Independent selected-feature checks for the documented educational reconstruction.
Not a full comparison to the original manual or a complete HLR oracle.
"""
import math
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from backend.catalogue import SPECIFICATIONS
from backend.geometry import bounds, frames
from backend.coverage import circular, line, assert_covered, assert_disjoint, assert_equivalent
from orthoforge.domain.projection import MODEL_TOL


def verify_reconstruction(fid, solid, views=None, front=None):
    spec=SPECIFICATIONS[fid];front=front or spec['front']
    assert solid.isValid() and len(solid.Solids())==1, fid
    assert max(abs(a-b) for a,b in zip(bounds(solid).dimensions,spec['dimensions']))<=MODEL_TOL, fid+' extents'
    if spec['volume'] is not None:assert abs(solid.Volume()-spec['volume'])<=.1, fid+' independent volume'
    for probe in spec['feature_probes']:
        assert solid.isInside(cq.Vector(*probe['point']),1e-7)==probe['material'], (fid,probe)
    cylinders=[]
    for face in solid.Faces():
        if face.geomType()=='CYLINDER':
            cylinder=BRepAdaptor_Surface(face.wrapped).Cylinder();axis=cylinder.Axis();p=axis.Location();d=axis.Direction()
            cylinders.append((cylinder.Radius(),(p.X(),p.Y(),p.Z()),(d.X(),d.Y(),d.Z())))
    def axis_match(p,r,i):
        assert any(abs(rad-r)<=MODEL_TOL and abs(d[i])>1-1e-7 and all(abs(pos[k]-p[k])<=MODEL_TOL for k in range(3) if k!=i) for rad,pos,d in cylinders), (fid,'cylindrical surface',p,r)
    checked_bores=0;checked_slots=0;checked_view_features=0
    for op in spec['operations']:
        if op['operation']!='cut':continue
        if op['kind']=='cylinder':
            p=op['origin'];r=op['radius'];i='XYZ'.index(op['axis']);axis_match(p,r,i);checked_bores+=1
            depth=op.get('effective_depth',op['length']);q=list(p);q[i]+=depth/2
            assert not solid.isInside(cq.Vector(*q),1e-7),(fid,'bore axis blocked',op)
            if views is not None and op.get('feature_type')!='open circular relief':
                for name,frame in frames(front).items():
                    if name in views and abs(frame.n[i])>.999:
                        assert_covered([circular(frame.project(p),r)],views[name]['visible']+views[name]['hidden'],fid+' '+name+' cylindrical bore')
                        checked_view_features+=1
        if op.get('feature_type')=='obround slot':
            (a,z),(b,_)=op['slot']['centers'];r=op['slot']['radius'];y=op['offset'];axis_match((a,y,z),r,1);axis_match((b,y,z),r,1)
            for x in (a,(a+b)/2,b):assert not solid.isInside(cq.Vector(x,y+op['length']/2,z),1e-7),(fid,'slot blocked')
            checked_slots+=1
            if views is not None:
                for name,frame in frames(front).items():
                    if name not in views or abs(frame.n[1])<.999:continue
                    x1,x2=sorted([frame.project((a,y,z))[0],frame.project((b,y,z))[0]])
                    expected=[line((x1,z-r),(x2,z-r)),line((x1,z+r),(x2,z+r)),circular((x1,z),r,math.pi/2,math.pi),circular((x2,z),r,-math.pi/2,math.pi)]
                    assert_covered(expected,views[name]['visible']+views[name]['hidden'],fid+' '+name+' obround slot')
                    checked_view_features+=1
    if views is not None:
        for name,rec in views.items():assert_disjoint(rec['visible'],rec['hidden'],fid+' '+name)
    return {'scope':'reconstructed extents, selected material/void probes, analytic bore/slot surface and axial projected coverage; not complete reference equivalence', 'material_void_probes':len(spec['feature_probes']),'cylindrical_cut_axes':checked_bores,'obround_slots':checked_slots,'axial_projection_features':checked_view_features,'independent_volume':spec['volume'] is not None}


def compare_raw(a,b,hidden=True):
    for name in a:
        assert_equivalent(a[name]['visible'],b[name]['visible'],name+' visible invariance')
        if hidden:assert_equivalent(a[name]['hidden'],b[name]['hidden'],name+' hidden invariance')
        else:assert not b[name]['hidden']
