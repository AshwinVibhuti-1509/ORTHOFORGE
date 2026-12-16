"""Right-handed orthographic frames. No CAD or GUI dependencies."""
from dataclasses import dataclass
from itertools import product
from math import isfinite

MODEL_TOL = 0.01
SHEET_TOL = 0.10
BASIS_TOL = 1e-10
EXPORT_REL_TOL = 0.001
Z = (0, 0, 1)


def vector(values):
    v = tuple(float(x) for x in values)
    if len(v) != 3 or not all(isfinite(x) for x in v):
        raise ValueError("Expected three finite coordinates")
    return v


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    x,y,z = a
    u,v,w = b
    return (y*w-z*v, z*u-x*w, x*v-y*u)


def neg(a):
    return tuple(-x for x in a)


@dataclass(frozen=True)
class Frame:
    u: tuple
    v: tuple
    n: tuple

    def __post_init__(self):
        for name in ('u','v','n'):
            object.__setattr__(self, name, vector(getattr(self,name)))
        if any(abs(dot(a,a)-1)>BASIS_TOL for a in (self.u,self.v,self.n)):
            raise ValueError('Frame must be normalized')
        if any(abs(a-b)>BASIS_TOL for a,b in zip(cross(self.u,self.v),self.n)):
            raise ValueError('Frame must be right-handed and orthonormal')

    def project(self, p):
        p = vector(p)
        return (dot(p,self.u), dot(p,self.v))


# Clockwise quarter turns viewed from +Z are NOT used: these are positive Z rotations.
FRONTS = {'-Y':(0,-1,0), '+X':(1,0,0), '+Y':(0,1,0), '-X':(-1,0,0)}


def frames(front='-Y'):
    if front not in FRONTS:
        raise ValueError('Unsupported front observer direction')
    n = FRONTS[front]
    u = cross(Z,n)
    return {'Front':Frame(u,Z,n), 'Top':Frame(u,neg(n),Z),
            'Right':Frame(neg(n),Z,u), 'Left':Frame(n,Z,neg(u)),
            'Rear':Frame(neg(u),Z,neg(n))}


@dataclass(frozen=True)
class Bounds:
    low: tuple
    high: tuple

    def __post_init__(self):
        object.__setattr__(self,'low',vector(self.low))
        object.__setattr__(self,'high',vector(self.high))
        if any(a>=b for a,b in zip(self.low,self.high)):
            raise ValueError('Solid extents must be strictly positive')

    @property
    def dimensions(self):
        return tuple(b-a for a,b in zip(self.low,self.high))

    def projected(self, frame):
        pts = [frame.project(p) for p in product(*zip(self.low,self.high))]
        return (min(p[0] for p in pts), min(p[1] for p in pts),
                max(p[0] for p in pts), max(p[1] for p in pts))


def scale_label(s):
    if not isfinite(s) or s<=0:
        raise ValueError('Scale must be positive and finite')
    return f'{s:g}:1' if s>=1 else f'1:{1/s:g}'
