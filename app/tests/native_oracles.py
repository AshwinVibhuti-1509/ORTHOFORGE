"""Independent feature coordinate checks against native Y-up, scaled edge records."""
import math
TOL=.01

def require(condition,message):
    if not condition: raise AssertionError(message)

def normalized(drawing,view,kind):
    p=drawing.layout.views[view];b=p.model_bounds;s=drawing.layout.scale
    cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
    result=[]
    for r in drawing.report['views'][view][kind]:
        rec=dict(r);rec['points']=[(q[0]/s+cx,q[1]/s+cy) for q in r['points']]
        rec['length']/=s
        if 'center' in r:rec['center']=(r['center'][0]/s+cx,r['center'][1]/s+cy)
        if 'radius' in r:rec['radius']/=s
        result.append(rec)
    return result

from geometry_compare import (line, circular, line_coverage as coverage,
                              assert_equivalent, assert_disjoint, assert_covered)

def rectangle(a,b,c,d):return [((a,b),(c,b)),((c,b),(c,d)),((c,d),(a,d)),((a,d),(a,b))]

def segments(drawing,view,kind,expected):
    result=[]
    for a,b in expected:
        actual,length=coverage(normalized(drawing,view,kind),a,b)
        require(abs(actual-length)<=TOL,f'{view} {kind} segment {a}→{b}: {actual} of {length}')
        other='visible' if kind=='hidden' else 'hidden'
        overlap,_=coverage(normalized(drawing,view,other),a,b)
        require(overlap<=TOL,f'{view}: hidden line overlaps visible')
        result.append({'view':view,'kind':kind,'start':a,'end':b,'coverage_mm':actual,'expected_mm':length})
    return result

def circle(drawing,view,center,radius,kind='visible'):
    expected=circular(center,radius)
    records=normalized(drawing,view,kind)
    assert_covered([expected],records,f'{view} {kind} circle')
    other=normalized(drawing,view,'hidden' if kind=='visible' else 'visible')
    assert_disjoint(other,[expected],view)
    return {'view':view,'kind':kind,'center':center,'radius':radius,'circumference':2*math.pi*radius}


def complete_outline(drawing,view,expected,expected_hidden=()):
    visible=normalized(drawing,view,'visible'); hidden=normalized(drawing,view,'hidden')
    assert_equivalent(expected,visible,view+' visible')
    assert_equivalent(expected_hidden,hidden,view+' hidden')
    assert_disjoint(visible,hidden,view)
    return {'view':view,'scope':'complete visible and hidden coverage'}


def polygon(vertices):
    return [line(a,b) for a,b in zip(vertices,vertices[1:]+vertices[:1])]


def compare_drawings(a,b,kinds=('visible','hidden')):
    require(a.layout.front==b.layout.front,'Different view orientation')
    for view in a.layout.views:
        for kind in kinds:
            assert_equivalent(normalized(a,view,kind),normalized(b,view,kind),view+' '+kind)
    return {'views':list(a.layout.views),'classes':list(kinds),'comparison':'bidirectional normalized coverage'}

def check_fixture(fid,drawing):
    results=[]
    def lines(view,kind,expected):results.extend(segments(drawing,view,kind,expected))
    if fid in ('OF-S01','OF-G01'):
        w,d,h=(60,40,30) if fid=='OF-S01' else (100,60,40)
        for v,b in [('Front',(0,0,w,h)),('Top',(0,0,w,d)),('Right',(0,0,d,h)),('Left',(-d,0,0,h))]:
            results.append(complete_outline(drawing,v,[line(a,b) for a,b in rectangle(*b)]))
    elif fid in ('OF-S06','OF-G06'):
        r,h=(20,50) if fid=='OF-S06' else (25,70)
        results.append(complete_outline(drawing,'Top',[circular((r,r),r)]))
        for v,b in [('Front',(0,0,2*r,h)),('Right',(0,0,2*r,h)),('Left',(-2*r,0,0,h))]:
            results.append(complete_outline(drawing,v,[line(a,b) for a,b in rectangle(*b)]))
    elif fid in ('OF-S02','OF-G02'):
        w,d,h,step,base=(70,40,35,25,15) if fid=='OF-S02' else (100,60,40,40,20)
        results.append(complete_outline(drawing,'Front',polygon([(0,0),(w,0),(w,base),(step,base),(step,h),(0,h)])))
        results.append(complete_outline(drawing,'Top',[line(a,b) for a,b in rectangle(0,0,w,d)]+[line((step,0),(step,d))]))
        results.append(complete_outline(drawing,'Right',[line(a,b) for a,b in rectangle(0,0,d,h)]+[line((0,base),(d,base))]))
        results.append(complete_outline(drawing,'Left',[line(a,b) for a,b in rectangle(-d,0,0,h)],[line((-d,base),(0,base))]))
    elif fid in ('OF-S03','OF-G03'):
        w,d,h,step=(70,50,20,25) if fid=='OF-S03' else (100,60,30,40)
        results.append(complete_outline(drawing,'Top',polygon([(0,0),(w,0),(w,20),(step,20),(step,d),(0,d)])))
        results.append(complete_outline(drawing,'Front',[line(a,b) for a,b in rectangle(0,0,w,h)],[line((step,0),(step,h))]))
        results.append(complete_outline(drawing,'Right',[line(a,b) for a,b in rectangle(0,0,d,h)]+[line((20,0),(20,h))]))
        results.append(complete_outline(drawing,'Left',[line(a,b) for a,b in rectangle(-d,0,0,h)],[line((-20,0),(-20,h))]))
    elif fid=='OF-S04':
        results.append(circle(drawing,'Front',(22,12),8))
        lines('Top','hidden',[((14,0),(14,40)),((30,0),(30,40))])
        lines('Right','hidden',[((0,4),(40,4)),((0,20),(40,20))])
        lines('Left','hidden',[((-40,4),(0,4)),((-40,20),(0,20))])
    elif fid=='OF-S05':
        results.append(circle(drawing,'Top',(20,15),7))
        lines('Front','hidden',[((13,12),(13,30)),((27,12),(27,30)),((13,12),(27,12))])
    elif fid in ('OF-S07','OF-G07'):
        w,d,h,low=(60,40,45,0) if fid=='OF-S07' else (100,60,60,20)
        front=[(0,0),(w,0),(w,h)]+([(0,low)] if low else [])
        results.append(complete_outline(drawing,'Front',polygon(front)))
        results.append(complete_outline(drawing,'Top',[line(a,b) for a,b in rectangle(0,0,w,d)]))
        results.append(complete_outline(drawing,'Right',[line(a,b) for a,b in rectangle(0,0,d,h)],[line((0,low),(d,low))] if low else []))
        results.append(complete_outline(drawing,'Left',[line(a,b) for a,b in rectangle(-d,0,0,h)]+([line((-d,low),(0,low))] if low else [])))
    elif fid=='OF-S08':
        results.append(circle(drawing,'Top',(15,30),5))
        lines('Top','visible',rectangle(55,12,70,24))
        lines('Front','hidden',[((55,12),(70,12)),((55,12),(55,20)),((70,12),(70,20))])
    elif fid=='OF-S09':
        lines('Front','visible',rectangle(9,6,21,16))
        lines('Top','hidden',[((9,0),(9,11)),((21,0),(21,11)),((9,11),(21,11))])
        lines('Right','hidden',[((0,6),(11,6)),((0,16),(11,16)),((11,6),(11,16))])
        lines('Left','hidden',[((-11,6),(0,6)),((-11,16),(0,16)),((-11,6),(-11,16))])
    elif fid in ('OF-G04','OF-G05'):
        results.append(circle(drawing,'Top',(50,30),10))
        z=0 if fid=='OF-G04' else 28
        lines('Front','hidden',[((40,z),(40,40)),((60,z),(60,40))])
        lines('Right','hidden',[((20,z),(20,40)),((40,z),(40,40))])
        lines('Left','hidden',[((-40,z),(-40,40)),((-20,z),(-20,40))])
        if z:
            for v,a,b in [('Front',40,60),('Right',20,40),('Left',-40,-20)]:
                lines(v,'hidden',[((a,z),(b,z))])
    elif fid=='OF-G08':
        results.append(circle(drawing,'Top',(20,30),8))
        lines('Top','visible',rectangle(60,10,80,25))
        lines('Front','hidden',[((12,0),(12,40)),((28,0),(28,40)),((60,12),(80,12)),((60,12),(60,20)),((80,12),(80,20))])
    else:raise ValueError(fid)
    for rec in results:rec.setdefault('scope','selected-feature smoke check (not complete coverage)')
    return results
