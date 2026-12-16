"""Model-space geometry coverage; synthetic records or native Y-up records.
Supported exact comparison classes: straight segments and circular arcs. Fail closed
for other curves instead of comparing sparse samples as if they were exact geometry.
"""
import math

TOL = .01
TAU = 2 * math.pi


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def line(a, b):
    return {'type': 'Line', 'points': [a, b], 'length': math.dist(a, b)}


def circular(center, radius, start=0., sweep=TAU):
    return {'type': 'Circle', 'center': center, 'radius': radius,
            'length': abs(sweep)*radius,
            'points': [(center[0]+radius*math.cos(start+sweep*t),
                        center[1]+radius*math.sin(start+sweep*t)) for t in (0,.25,.5,.75,1)]}


def kind(record):
    name = record['type'].lower()
    if name in ('line', 'linesegment'):
        return 'line'
    if name in ('circle', 'arc', 'arcofcircle'):
        return 'circle'
    raise AssertionError('Unsupported exact coverage curve: '+name)


def union(intervals):
    merged = []
    for lo, hi in sorted(intervals):
        if hi <= lo:
            continue
        if merged and lo <= merged[-1][1]+1e-10:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


def measure(intervals):
    return sum(hi-lo for lo,hi in union(intervals))


def points(record):
    p = [tuple(q[:2]) for q in record['points']]
    require(len(p)>=2 and all(len(q)==2 and all(math.isfinite(x) for x in q) for q in p), 'Invalid curve points')
    length = record['length']
    require(math.isfinite(length) and length>0, 'Invalid edge length')
    return p


def line_coverage(records, a, b):
    dx,dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx,dy)
    require(length>0, 'Degenerate reference line')
    ux,uy = dx/length,dy/length
    intervals=[]
    for r in records:
        if r['type'].lower() not in ('line','linesegment'):
            continue
        p=[(q[0]-a[0],q[1]-a[1]) for q in points(r)]
        require(abs(math.dist(p[0],p[-1])-r['length'])<=TOL, 'Inconsistent line length')
        if any(abs(-uy*x+ux*y)>TOL for x,y in p):
            continue
        lo,hi=sorted(ux*x+uy*y for x,y in (p[0],p[-1]))
        intervals.append((max(0,lo),min(length,hi)))
    return measure(intervals),length


def arc_intervals(r):
    p=points(r); center=tuple(r['center'][:2]); radius=r['radius']
    require(len(center)==2 and all(math.isfinite(x) for x in center) and math.isfinite(radius) and radius>0,'Invalid circle')
    require(all(abs(math.dist(q,center)-radius)<=TOL for q in p),'Off-circle sample')
    span=r['length']/radius
    require(0<span<=TAU+TOL/radius,'Invalid arc length')
    angles=[math.atan2(y-center[1],x-center[0]) % TAU for x,y in p]
    # Native samples are ordered at equal curve parameters. Test both directions
    # against all samples, including the endpoint; no endpoint-only chord guess.
    options=[]
    for sign in (1,-1):
        error=max(abs(math.remainder(a-(angles[0]+sign*span*i/(len(p)-1)),TAU))*radius for i,a in enumerate(angles))
        if error<=TOL:options.append((error,sign))
    require(options,'Arc samples disagree with angular length')
    if span>=TAU-1e-10:return [(0.,TAU)]
    require(len(options)==1 or span*radius<=TOL,'Ambiguous arc orientation')
    # Small reversed arcs can fit both directions within the model tolerance.
    # Choose the closer sampled traversal, not the first admissible sign.
    sign=min(options)[1]
    start=(angles[0] if sign==1 else angles[0]-span)%TAU
    end=start+span
    return [(start,min(end,TAU))]+ ([(0.,end-TAU)] if end>TAU else [])


def circle_coverage(records, reference):
    radius=reference['radius']; center=reference['center'][:2]
    target=arc_intervals(reference); found=[]
    for r in records:
        if r['type'].lower() not in ('circle','arc','arcofcircle'):
            continue
        if abs(r['radius']-radius)<=TOL and math.dist(r['center'][:2],center)<=TOL:
            found.extend(arc_intervals(r))
    overlap=[(max(a,c),min(b,d)) for a,b in target for c,d in union(found)]
    return measure(overlap)*radius, measure(target)*radius


def coverage(records, reference):
    if kind(reference)=='line':
        p=points(reference)
        return line_coverage(records,p[0],p[-1])
    return circle_coverage(records,reference)


# Consolidation uses a floating-point identity threshold, NOT the 0.01 mm
# acceptance tolerance. Distinct supporting curves must not be erased by merging
# them merely because their individual pieces are small.
IDENTITY = 1e-9


def consolidate(records):
    lines, circles = [], []
    for r in records:
        if kind(r) == 'line':
            p=points(r); a,b=p[0],p[-1]
            length=math.dist(a,b)
            require(length>0 and abs(length-r['length'])<=TOL,'Inconsistent line length')
            u=((b[0]-a[0])/length,(b[1]-a[1])/length)
            require(all(abs(-u[1]*(q[0]-a[0])+u[0]*(q[1]-a[1]))<=TOL for q in p),'Non-collinear line samples')
            # Group collinear supporting lines independent of endpoint ordering.
            for group in lines:
                origin,axis,intervals=group
                if abs(axis[0]*u[1]-axis[1]*u[0])>IDENTITY:
                    continue
                if any(abs(-axis[1]*(q[0]-origin[0])+axis[0]*(q[1]-origin[1]))>IDENTITY for q in (a,b)):
                    continue
                break
            else:
                origin,axis,intervals=a,u,[]
                lines.append((origin,axis,intervals))
            intervals.append(tuple(sorted(sum((q[i]-origin[i])*axis[i] for i in (0,1)) for q in (a,b))))
        else:
            intervals=arc_intervals(r);center=tuple(r['center'][:2]);radius=r['radius']
            for c,rad,covered in circles:
                if math.dist(c,center)<=IDENTITY and abs(rad-radius)<=IDENTITY:
                    break
            else:
                c,rad,covered=center,radius,[]
                circles.append((c,rad,covered))
            covered.extend(intervals)
    result=[]
    for origin,axis,intervals in lines:
        def at(t):return tuple(origin[i]+axis[i]*t for i in (0,1))
        result.extend(line(at(lo),at(hi)) for lo,hi in union(intervals))
    for center,radius,intervals in circles:
        result.extend(circular(center,radius,lo,hi-lo) for lo,hi in union(intervals))
    return result


def assert_covered(expected, actual, label='geometry'):
    # A single budget for total distinct unmatched length, not one allowance per
    # edge. Consolidation makes the budget independent of equivalent splitting.
    reference=consolidate(expected); candidates=consolidate(actual)
    residuals=[]
    for r in reference:
        covered,total=coverage(candidates,r)
        residuals.append(max(0.,total-covered))
    missing=math.fsum(residuals)
    require(missing<=TOL+IDENTITY,f'{label}: total uncovered geometry {missing:.9g} mm (limit {TOL} mm)')


def assert_equivalent(expected, actual, label='geometry'):
    # Independent residual budget in each direction; duplicates are unioned.
    expected=tuple(expected); actual=tuple(actual)
    assert_covered(expected,actual,label+' missing')
    assert_covered(actual,expected,label+' additional')


def assert_disjoint(visible, hidden, label='geometry'):
    visible=consolidate(visible); hidden=consolidate(hidden)
    overlap=math.fsum(coverage(visible,r)[0] for r in hidden)
    require(overlap<=TOL+IDENTITY,label+': visible/hidden overlap')
