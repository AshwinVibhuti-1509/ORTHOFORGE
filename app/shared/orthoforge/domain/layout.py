"""A4 landscape first/third-angle layout in Y-up millimetres."""
from dataclasses import dataclass
from math import isfinite
from .projection import frames, scale_label, MODEL_TOL, SHEET_TOL

WIDTH, HEIGHT = 297, 210
# 10 mm border, 24 mm top header, 24 mm footer. Label strips below views.
X0, X1, Y0, Y1 = 15,282,33,177
GAP_X, GAP_Y, LABEL = 12,10,9
SCALES = (10,5,2,1,.5,.2,.1,.05,.02,.01,.005,.002,.001)

@dataclass(frozen=True)
class Placement:
    center: tuple
    model_bounds: tuple
    size: tuple

    @property
    def rect(self):
        x,y = self.center
        w,h = self.size
        return x-w/2,y-h/2,x+w/2,y+h/2

@dataclass(frozen=True)
class Layout:
    scale: float
    convention: str
    front: str
    views: dict


def make_layout(bounds, front='-Y', convention='First angle', scale=None):
    if convention not in ('First angle','Third angle'):
        raise ValueError('Unknown drawing convention')
    fs=frames(front)
    ranges={k:bounds.projected(fs[k]) for k in ('Front','Top','Right','Left')}
    w,h=(ranges['Front'][2]-ranges['Front'][0],ranges['Front'][3]-ranges['Front'][1])
    d=ranges['Top'][3]-ranges['Top'][1]
    maximum=min((X1-X0-2*GAP_X)/(w+2*d),(Y1-Y0-GAP_Y-2*LABEL)/(h+d))
    if scale is None:
        scale=next((s for s in SCALES if s<=min(1,maximum)),None)
        if scale is None:
            raise ValueError('Model too large for supported A4 scales')
    scale_label(scale)
    if scale>maximum+1e-12:
        raise ValueError(f'Scale {scale_label(scale)} does not fit A4; choose Auto or a smaller scale')
    w,d,h = w*scale,d*scale,h*scale
    cx=(X0+X1)/2
    total=h+d+GAP_Y+2*LABEL
    bottom=(Y0+Y1-total)/2
    first=convention=='First angle'
    if first:
        ty=bottom+LABEL+d/2
        fy=bottom+LABEL+d+GAP_Y+LABEL+h/2
    else:
        fy=bottom+LABEL+h/2
        ty=bottom+LABEL+h+GAP_Y+LABEL+d/2
    side=w/2+GAP_X+d/2
    centers={'Front':(cx,fy),'Top':(cx,ty),'Right':(cx-side if first else cx+side,fy),
             'Left':(cx+side if first else cx-side,fy)}
    sizes={'Front':(w,h),'Top':(w,d),'Right':(d,h),'Left':(d,h)}
    return Layout(scale,convention,front,{k:Placement(centers[k],ranges[k],sizes[k]) for k in centers})


def check_alignment(layout, raw):
    """raw maps view to (Xmin,Ymin,Xmax,Ymax), already scaled and Y-up.

    Offset from model coordinate to sheet uses observed native min and actual
    view positions supplied separately by the adapter, not just planned centers.
    """
    s=layout.scale
    checks={}
    origins={}
    for k,p in layout.views.items():
        b,position=raw[k]
        if not all(isfinite(x) for x in (*b,*position)):
            raise ValueError('Non-finite native geometry')
        x,y=position
        expected=p.model_bounds
        err=max(abs((b[2]-b[0])/s-(expected[2]-expected[0])),
                abs((b[3]-b[1])/s-(expected[3]-expected[1])))
        checks[k+'_extent_mm']=(err,MODEL_TOL)
        checks[k+'_placement_mm']=(max(abs(a-c) for a,c in zip(position,p.center)),SHEET_TOL)
        # Centering is a separate constraint, not fitted to an internal feature.
        checks[k+'_centering_mm']=(max(abs(b[0]+b[2]),abs(b[1]+b[3]))/(2*s),MODEL_TOL)
        origins[k]=(x+b[0]-s*expected[0],y+b[1]-s*expected[1])
    for a,b,axis in [('Front','Top',0),('Front','Right',1),('Front','Left',1)]:
        delta=abs(origins[a][axis]-origins[b][axis])
        key=a+'_'+b
        checks[key+'_model_mm']=(delta/s,MODEL_TOL)
        checks[key+'_sheet_mm']=(delta,SHEET_TOL)
    return checks


def passing(checks):
    return bool(checks) and all(isfinite(value) and value<=limit for value,limit in checks.values())
