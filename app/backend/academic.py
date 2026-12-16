"""RVCE educational reconstruction constructors; exact B-rep primitives only.
Specs are independent of the geometry kernel. No changes to HLR or admission.
"""
import cadquery as cq

from backend.catalogue import SPECIFICATIONS


def primitive(op):
    if op['kind']=='box':return cq.Solid.makeBox(*op['size'],cq.Vector(*op['origin']))
    if op['kind']=='cylinder':
        direction={'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[op['axis']]
        return cq.Solid.makeCylinder(op['radius'],op['length'],cq.Vector(*op['origin']),cq.Vector(*direction))
    if op['kind']!='profile':raise ValueError('Unknown academic primitive')
    plane,at=op['plane'],op['offset'];axis={'XY':(0,0,1),'XZ':(0,1,0),'YZ':(1,0,0)}[plane]
    def point(q):
        a,b=q;return cq.Vector(*({'XY':(a,b,at),'XZ':(a,at,b),'YZ':(at,a,b)}[plane]))
    path=op['path'];first=last=point(path[0]);edges=[]
    for item in path[1:]:
        if isinstance(item,dict):
            end=point(item['end']);edges.append(cq.Edge.makeThreePointArc(last,point(item['arc_mid']),end))
        else:
            end=point(item)
            if (end-last).Length>1e-10:edges.append(cq.Edge.makeLine(last,end))
        last=end
    if (last-first).Length>1e-10:edges.append(cq.Edge.makeLine(last,first))
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges),[],cq.Vector(*(v*op['length'] for v in axis)))


def construct(fid):
    spec=SPECIFICATIONS[fid];solid=None
    for op in spec['operations']:
        part=primitive(op)
        if solid is None:
            if op['operation']!='add':raise ValueError('Academic model must begin with material')
            solid=part
        elif op['operation']=='add':solid=solid.fuse(part)
        elif op['operation']=='cut':solid=solid.cut(part)
        else:raise ValueError('Unknown operation')
    return solid.clean()
