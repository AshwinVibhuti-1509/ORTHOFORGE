"""Pure presentation models; no Qt or CAD dependencies."""
from dataclasses import dataclass
from math import cos, sin, radians, isfinite
from ..domain.fixtures import ALL_FIXTURES
from ..domain.layout import make_layout
from ..domain.projection import Bounds, frames, scale_label

THEMES = {
    'Dark': ('#0B1017','#141D28','#1C2836','#293747','#38BDF8','#E6EDF5','#94A3B8'),
    'Light': ('#F2F5F9','#FFFFFF','#E7EEF5','#BBC9D6','#075C91','#172535','#475569'),
}
PRIMARY_FOREGROUND = {'Dark':'#0B1017', 'Light':'#FFFFFF'}
STATUS_COLORS = {'Dark':('#34D399','#FBBF24','#F87171'),
                 'Light':('#087749','#855500','#B42318')}


def contrast_ratio(foreground, background):
    """WCAG relative luminance for the explicit six-digit RGB palettes."""
    def luminance(color):
        channels=[int(color[i:i+2],16)/255 for i in (1,3,5)]
        linear=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in channels]
        return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
    a,b=sorted((luminance(foreground),luminance(background)))
    return (b+.05)/(a+.05)


CATEGORIES = {1:('Foundations','Beginner','Orthogonal extents'),2:('Foundations','Beginner','Stepped boundaries'),3:('Orientation','Intermediate','Asymmetric silhouettes'),4:('Hidden features','Intermediate','Through holes and concealed edges'),5:('Hidden features','Intermediate','Blind-hole termination'),6:('Curves','Beginner','Circular and tangent geometry'),7:('Orientation','Intermediate','Inclined faces'),8:('Hidden features','Advanced','Combined engineering features'),9:('Orientation','Advanced','Front/rear and side orientation')}

def library(query='', category='All'):
    q=query.casefold().strip()
    return [(key, rec, *CATEGORIES[int(key[-2:])]) for key,rec in ALL_FIXTURES.items()
            if (category=='All' or CATEGORIES[int(key[-2:])][0]==category)
            and q in (key+' '+rec['name']+' '+' '.join(CATEGORIES[int(key[-2:])])).casefold()]

def dimensions(values):
    return ' × '.join(f'{x:,.3f}' for x in values)+' mm'

def coordinate_tick(value):
    value=float(value)
    if not isfinite(value) or not 0<=value<=60: raise ValueError('Coordinate outside laboratory range')
    return round(value*10)

def coordinate_value(tick):
    if not isinstance(tick,int) or not 0<=tick<=600: raise ValueError('Invalid coordinate tick')
    return tick/10

def camera(point, yaw=35, pitch=25):
    x,y,z=point; a,b=radians(yaw),radians(pitch)
    return cos(a)*x-sin(a)*y, sin(b)*(sin(a)*x+cos(a)*y)-cos(b)*z

LAB_BOUNDS=Bounds((0,0,0),(60,60,60))
PLANE_CLEARANCE=10


def spatial_plane_distance(frame, convention):
    """Signed coordinate along the outward (object-to-observer) normal."""
    low=sum(min(a*n,b*n) for a,b,n in zip(LAB_BOUNDS.low,LAB_BOUNDS.high,frame.n))
    high=sum(max(a*n,b*n) for a,b,n in zip(LAB_BOUNDS.low,LAB_BOUNDS.high,frame.n))
    if convention=='First angle':return low-PLANE_CLEARANCE
    if convention=='Third angle':return high+PLANE_CLEARANCE
    raise ValueError('Unsupported projection convention')


def spatial_plane_point(frame, convention, u, v):
    distance=spatial_plane_distance(frame,convention)
    return tuple(u*a+v*b+distance*n for a,b,n in zip(frame.u,frame.v,frame.n))


def plane_relationship(convention):
    if convention=='First angle':return 'First angle: observer → object → projection plane (behind the object).'
    if convention=='Third angle':return 'Third angle: observer → projection plane → object (plane between them).'
    raise ValueError('Unsupported projection convention')


def unfolding(point,front,convention,progress):
    """Interpolated educational panels, not rigid physical rotation or HLR.
    Output uses SVG-style A4 coordinates; endpoints use the accepted layout.
    """
    if not 0<=progress<=1: raise ValueError('Progress outside [0,1]')
    layout=make_layout(LAB_BOUNDS,front,convention,.5)
    result={}
    for name,placement in layout.views.items():
        f=frames(front)[name]; u0,v0,u1,v1=placement.model_bounds
        def convert(u,v):
            xyz=spatial_plane_point(f,convention,u,v)
            x,y=camera(tuple(c-30 for c in xyz))
            start=(148.5+x*.85,105+y*.85)
            cx,cy=placement.center
            end=(cx+(u-(u0+u1)/2)*layout.scale,210-(cy+(v-(v0+v1)/2)*layout.scale))
            return tuple(a+(b-a)*progress for a,b in zip(start,end))
        result[name]={'corners':tuple(convert(u,v) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]),'point':convert(*f.project(point))}
    return result

@dataclass
class Animation:
    progress: int=0
    playing: bool=False
    def seek(self,value):
        self.progress=max(0,min(100,int(value)))
        if self.progress==100:self.playing=False
    def play(self):
        if self.progress==100:self.progress=0
        self.playing=True
    def pause(self):self.playing=False
    def reset(self):self.pause();self.progress=0
    def step(self,delta=1):self.seek(self.progress+delta)

STAGES=(('Choose a model','Select a reproducible example for the guided walkthrough. Trusted STEP import is available in Studio.'),('Generate the solid','Load the selected example; the genuine solid and drawing must pass basic checks.'),('Inspect 3D','Open the native model. Rotate, pan and zoom.'),('Generate views','Regenerate the native engineering drawing.'),('First-angle placement','Apply first angle and inspect the native A4 page.'),('Hidden edges','Generate visible-only first; inspect the drawing, then press Next again to generate visible plus hidden. The source, observer, convention and scale stay fixed.'),('Viewing direction','Rotate the front observer by a cardinal quarter-turn.'),('Dimensional consistency','Inspect actual errors and limits.'),('Export','Save a validated engineering drawing to SVG or PDF.'))

@dataclass
class Guide:
    index:int=0
    def reset(self):self.index=0
    def previous(self):self.index=max(0,self.index-1)
    def advance(self, completed):
        if completed and self.index<len(STAGES)-1:self.index+=1
        return completed

@dataclass(frozen=True)
class HiddenSnapshot:
    key: tuple
    hidden: bool
    counts: tuple

    @classmethod
    def capture(cls, source, report, current, expected_hidden):
        if not current or source is None or not report or report.get('pass') is not True:
            raise ValueError('No current validated native drawing for comparison.')
        if report.get('hidden') is not expected_hidden:
            raise ValueError('Unexpected hidden-line configuration.')
        views=report.get('views',{})
        names=('Front','Top','Right','Left')
        if set(views)!=set(names):raise ValueError('Incomplete native view statistics.')
        counts=[]
        for name in names:
            v,h=views[name]['visible_count'],views[name]['hidden_count']
            if type(v) is not int or type(h) is not int or v<=0 or h<0 or (not expected_hidden and h):
                raise ValueError('Invalid native edge counts.')
            counts.append((name,v,h))
        scale=report['scale']
        if not isfinite(scale) or scale<=0:raise ValueError('Invalid native scale.')
        key=(str(source.path),source.sha256,report['front'],report['convention'],scale)
        return cls(key,expected_hidden,tuple(counts))


@dataclass
class HiddenComparison:
    before: HiddenSnapshot|None=None
    after: HiddenSnapshot|None=None

    def reset(self):self.before=self.after=None

    def start(self, snapshot):
        self.reset()
        if snapshot.hidden:raise ValueError('Start with visible-only geometry.')
        self.before=snapshot

    def finish(self, snapshot):
        if self.before is None or not snapshot.hidden or self.before.key!=snapshot.key:
            self.reset();raise ValueError('Comparison source or fixed settings changed; repeat both states.')
        self.after=snapshot

    @property
    def complete(self):return self.before is not None and self.after is not None

    def text(self):
        if self.before is None:return ''
        _,_,front,convention,scale=self.before.key
        rows=[f'Native comparison · {front} · {convention} · {scale_label(scale)}',
              'Before: visible only (validated snapshot)' if self.complete else 'Current: visible only (validated). Inspect the A4 tab, then press Next again.']
        rows.extend(f'{name}: {v} visible / {h} hidden' for name,v,h in self.before.counts)
        if self.complete:
            rows.append('After: visible + hidden (current validated drawing)')
            rows.extend(f'{name}: {v} visible / {h} hidden' for name,v,h in self.after.counts)
            if not any(h for _,_,h in self.after.counts):rows.append('No concealed hard edges reported for this model/orientation.')
            rows.append('Final setting: hidden lines enabled. Counts are observations, not HLR certification.')
        return '\n'.join(rows)


def current_metrics(current, drawing):
    """Never return a stale drawing's data to presentation consumers."""
    if not current or drawing is None:return None
    m,r=drawing.source,drawing.report
    return {'name':m.path.name,'dimensions':dimensions(m.bounds.dimensions),'volume':f'{m.volume:,.3f} mm³',
            'topology':f'1 valid solid · {m.faces} faces · {m.edges} edges', 'fingerprint':m.sha256,
            'scale':scale_label(r['scale']),'convention':r['convention'],'front':r['front'],
            'views':r['views'],'checks':r['checks'],'pass':r['pass']}


def stylesheet(theme):
    if theme=='System':return ''
    bg,surface,elev,border,accent,text,secondary=THEMES[theme]
    success,warning,error=STATUS_COLORS[theme]
    primary_foreground=PRIMARY_FOREGROUND[theme]
    return f'''
    QWidget#OFStudio {{background:{bg};color:{text};font-family:"Segoe UI";font-size:12px;}}
    QWidget#OFStudio QLabel {{color:{text};}}
    QWidget#OFStudio QLabel[role="muted"] {{color:{secondary};}}
    QWidget#OFStudio QLabel[role="brand"] {{font-size:23px;font-weight:700;color:{accent};}}
    QWidget#OFStudio QLabel[role="heading"] {{font-size:16px;font-weight:600;}}
    QWidget#OFStudio QLabel[tone="current"] {{color:{success};}}
    QWidget#OFStudio QLabel[tone="pending"] {{color:{warning};}}
    QWidget#OFStudio QLabel[tone="failed"] {{color:{error};}}
    QWidget#OFStudio QComboBox QAbstractItemView {{background:{surface};color:{text};selection-background-color:{border};}}
    QWidget#OFStudio QLabel[role="metric"] {{font-family:Consolas;font-size:13px;}}
    QWidget#OFStudio QFrame[role="card"], QWidget#OFStudio QGroupBox {{background:{surface};border:1px solid {border};border-radius:7px;}}
    QWidget#OFStudio QGroupBox {{margin-top:12px;padding-top:12px;}}
    QWidget#OFStudio QGroupBox::title {{subcontrol-origin:margin;left:10px;color:{secondary};}}
    QWidget#OFStudio QPushButton, QWidget#OFStudio QComboBox, QWidget#OFStudio QLineEdit, QWidget#OFStudio QDoubleSpinBox {{background:{elev};color:{text};border:1px solid {border};border-radius:5px;padding:6px;min-height:20px;}}
    QWidget#OFStudio QPushButton:hover {{border-color:{accent};}}
    QWidget#OFStudio QPushButton:focus, QWidget#OFStudio QComboBox:focus {{border:2px solid {accent};}}
    QWidget#OFStudio QPushButton[role="primary"] {{background:{accent};color:{primary_foreground};font-weight:600;}}
    QWidget#OFStudio QPushButton:disabled, QWidget#OFStudio QPushButton[role="primary"]:disabled {{color:{secondary};background:{surface};}}
    QWidget#OFStudio QScrollArea, QWidget#OFStudio QPlainTextEdit, QWidget#OFStudio QTableWidget {{background:{surface};color:{text};border:1px solid {border};}}
    QWidget#OFStudio QHeaderView::section {{background:{elev};color:{text};padding:4px;border:1px solid {border};}}
    QWidget#OFStudio QTableWidget {{alternate-background-color:{elev};gridline-color:{border};selection-background-color:{border};}}
    QWidget#OFStudio QCheckBox {{color:{text};spacing:6px;}}
    QWidget#OFStudio QProgressBar {{background:{surface};border:1px solid {border};color:{text};text-align:center;}}
    QWidget#OFStudio QProgressBar::chunk {{background:{accent};}}
    '''
