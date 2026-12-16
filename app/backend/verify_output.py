"""Independent readback of the restricted SVG grammar emitted by our serializer.
No claims about arbitrary SVG or physical print. PDF is parser/structure checked.
"""
from io import BytesIO
import math
import re
import xml.etree.ElementTree as ET
from pypdf import PdfReader
from pypdf.generic import ArrayObject
from backend.coverage import line,circular,assert_equivalent,assert_disjoint,arc_intervals
from backend.geometry import record_bounds
from orthoforge.domain.layout import check_alignment,passing
from orthoforge.domain.projection import scale_label

NS='{http://www.w3.org/2000/svg}'

def finite(*a):
    if not all(math.isfinite(x) for x in a):raise ValueError('Non-finite serialized geometry')
    return a

def parse_records(group):
    records=[]
    for e in group:
        if len(e) or (e.text or '').strip() or (e.tail or '').strip():raise ValueError('Unexpected content inside drawing primitive')
        if e.tag==NS+'line':
            if set(e.attrib)!={'x1','y1','x2','y2'}:raise ValueError('Unexpected line presentation or transform')
            x,y,u,v=finite(*(float(e.get(k)) for k in ('x1','y1','x2','y2')))
            records.append(line((x,210-y),(u,210-v)))
        elif e.tag==NS+'circle':
            if set(e.attrib)!={'cx','cy','r'}:raise ValueError('Unexpected circle presentation or transform')
            x,y,r=finite(*(float(e.get(k)) for k in ('cx','cy','r')))
            if r<=0:raise ValueError('Invalid radius')
            records.append(circular((x,210-y),r))
        elif e.tag==NS+'path':
            if set(e.attrib)!={'d'}:raise ValueError('Unexpected arc presentation or transform')
            # Our restricted SVG arc grammar: circular, unrotated, y-down CCW.
            t=e.get('d','').split()
            if len(t)!=11 or t[0]!='M' or t[3]!='A' or t[6]!='0' or t[8]!='0' or t[7] not in ('0','1'):raise ValueError('Unsupported serialized arc')
            x,y,r,ry,u,v=finite(*(float(t[i]) for i in (1,2,4,5,9,10)))
            y,v=210-y,210-v;dx=u-x;dy=v-y;d=math.hypot(dx,dy)
            if r<=0 or abs(r-ry)>1e-8 or d<=0 or d>2*r+1e-7:raise ValueError('Invalid circular arc')
            h=math.sqrt(max(0,r*r-d*d/4));sign=1 if t[7]=='0' else -1
            cx=(x+u)/2-sign*dy*h/d;cy=(y+v)/2+sign*dx*h/d
            a=math.atan2(y-cy,x-cx);b=math.atan2(v-cy,u-cx);span=(b-a)%(2*math.pi)
            records.append(circular((cx,cy),r,a,span))
        else:raise ValueError('Unexpected serialized drawing primitive')
    return records

def _element(node, tag, attributes, *, leaf=False, text=None):
    """Exact serializer allowlist; never interpret arbitrary presentation CSS."""
    if node.tag!=NS+tag or node.attrib!=attributes:
        raise ValueError('Unexpected SVG element or attributes: '+str(node.tag))
    if (node.tail or '').strip():raise ValueError('Unexpected SVG mixed content')
    if leaf and len(node):raise ValueError('Unexpected SVG descendants')
    if text is not None and node.text!=text:raise ValueError('Unexpected SVG label')
    if text is None and not (leaf and tag=='text') and (node.text or '').strip():
        raise ValueError('Unexpected SVG text')


def _svg_structure(text,layout,views):
    # The serializer emits neither XML directives nor DTDs/comments. Reject them
    # before parsing, including stylesheets outside the root element.
    if '<?' in text or '<!' in text:raise ValueError('Unsupported SVG directive')
    try:root=ET.fromstring(text)
    except ET.ParseError as exc:raise ValueError('Malformed SVG') from exc
    _element(root,'svg',{'width':'297mm','height':'210mm','viewBox':'0 0 297 210'})
    if len(root)!=8:raise ValueError('Unexpected SVG root-child inventory')
    paper,border,header,group,labels,rule,footer,source=root
    _element(paper,'rect',{'width':'297','height':'210','fill':'#FAFAF8'},leaf=True)
    _element(border,'rect',{'x':'10','y':'10','width':'277','height':'190','fill':'none','stroke':'#17212B','stroke-width':'0.25'},leaf=True)
    _element(header,'g',{'font-family':'sans-serif','fill':'#17212B'})
    if len(header)!=2:raise ValueError('Unexpected SVG heading inventory')
    _element(header[0],'text',{'x':'15','y':'19','font-size':'5','font-weight':'bold'},leaf=True,text='ORTHOFORGE / ENGINEERING DRAWING')
    _element(header[1],'text',{'x':'15','y':'26','font-size':'3.2'},leaf=True)
    suffix=f' | {layout.convention} | {scale_label(layout.scale)} | mm'
    heading=header[1].text or ''
    if not heading.endswith(suffix) or not heading[:-len(suffix)].strip():raise ValueError('Unexpected SVG model or scale label')
    _element(group,'g',{'id':'DrawingContent','fill':'none','stroke':'#17212B'})
    expected_ids=[name+'-'+kind for name in views for kind in ('hidden','visible')]
    if set(views)!=set(layout.views) or len(expected_ids)!=8 or [x.get('id') for x in group]!=expected_ids:
        raise ValueError('Unexpected drawing group inventory or order')
    _element(labels,'g',{'font-family':'sans-serif','font-size':'3.3','fill':'#17212B','text-anchor':'middle'})
    if len(labels)!=len(layout.views):raise ValueError('Unexpected view-label inventory')
    for node,(name,p) in zip(labels,layout.views.items()):
        _element(node,'text',{'x':str(p.center[0]),'y':str(210-p.rect[1]+5)},leaf=True,text=name.upper()+' VIEW')
    _element(rule,'path',{'d':'M10 184 H287','stroke':'#17212B','stroke-width':'0.25'},leaf=True)
    _element(footer,'text',{'x':'15','y':'191','font-family':'sans-serif','font-size':'3','fill':'#17212B'},leaf=True)
    # RC1 historical evidence remains readable without rewriting frozen outputs.
    if footer.text not in {f'OCCT exact-mode HLR | Web Studio RC{i} candidate | Not independently certified' for i in (1,2)}:
        raise ValueError('Unexpected SVG footer')
    _element(source,'text',{'x':'15','y':'196','font-family':'sans-serif','font-size':'3','fill':'#17212B'},leaf=True)
    if not re.fullmatch(r'A4 LANDSCAPE / PRINT AT 100% / MODEL UNITS mm(?: / SHA-256 [0-9a-f]{16})?',source.text or ''):
        raise ValueError('Unexpected SVG source label')
    return group


def verify_svg(text,layout,views):
    group=_svg_structure(text,layout,views)
    raw={}
    for name,p in layout.views.items():
        parsed={}; normalized_groups={}
        for kind in ('visible','hidden'):
            g=group.find(f'{NS}g[@id="{name}-{kind}"]')
            expected={'id':name+'-'+kind,'stroke-width':'0.22' if kind=='hidden' else '0.35'}
            if kind=='hidden':expected['stroke-dasharray']='2 1'
            if g is None:raise ValueError('Missing drawing view')
            _element(g,'g',expected)
            rec=parse_records(g);parsed[kind]=rec
            # Inverse measured sheet coordinates to model coordinates. No planned
            # coordinate is supplied as an observed measurement.
            b=p.model_bounds;s=layout.scale;cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2
            def point(q):return ((q[0]-p.center[0])/s+cx,(q[1]-p.center[1])/s+cy)
            normalized=[]
            for r in rec:
                q=dict(r);q['points']=[point(v) for v in r['points']];q['length']/=s
                if 'center' in q:q['center']=point(q['center']);q['radius']/=s
                normalized.append(q)
            assert_equivalent(views[name][kind],normalized,name+' serialized '+kind)
            normalized_groups[kind]=normalized
        assert_disjoint(normalized_groups['visible'],normalized_groups['hidden'],name+' serialized')
        box=record_bounds(parsed['visible']);x=(box[0]+box[2])/2;y=(box[1]+box[3])/2
        raw[name]=((box[0]-x,box[1]-y,box[2]-x,box[3]-y),(x,y))
    checks=check_alignment(layout,raw)
    if not passing(checks):raise ValueError('Serialized SVG placement failed: '+str(checks))
    return checks

def verify_pdf(data,views=None):
    doc=PdfReader(BytesIO(data),strict=True)
    if len(doc.pages)!=1:raise ValueError('PDF must have one page')
    p=doc.pages[0]
    def number(value):
        if hasattr(value,'get_object'):value=value.get_object()
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):raise ValueError('Invalid PDF numeric page property')
        return float(value)
    rotation=number(p.get('/Rotate',0));unit=number(p.get('/UserUnit',1))
    if not math.isfinite(rotation) or not math.isfinite(unit) or rotation!=0 or unit!=1:
        raise ValueError('Unexpected PDF page configuration')
    # PdfReader resolves inheritable MediaBox/CropBox/Rotate via the page tree.
    # Check all four coordinates, not only width/height. Serializer uses origin 0.
    def box_mm(box):
        if hasattr(box,'get_object'):box=box.get_object()
        if not isinstance(box,ArrayObject) or len(box)!=4:raise ValueError('Invalid PDF page box array')
        q=tuple(number(x)*25.4/72 for x in box)
        if len(q)!=4 or not all(math.isfinite(x) for x in q) or q[2]<=q[0] or q[3]<=q[1]:
            raise ValueError('Invalid PDF page box')
        return q
    media=box_mm(p.get('/MediaBox'))
    crop=box_mm(p.get('/CropBox',p.get('/MediaBox')))
    target=(0,0,297,210);tol=.01 # existing page-size allowance, millimetres
    effective=(max(media[0],crop[0]),max(media[1],crop[1]),min(media[2],crop[2]),min(media[3],crop[3]))
    for box in (media,crop,effective):
        if box[2]<=box[0] or box[3]<=box[1] or any(abs(a-b)>tol for a,b in zip(box,target)) or abs(box[2]-box[0]-297)>tol or abs(box[3]-box[1]-210)>tol:
            raise ValueError('PDF effective page is not uncropped A4 landscape')
    if any(abs(a-b)>tol for a,b in zip(media,crop)):
        raise ValueError('PDF CropBox differs from MediaBox')
    ops=p.get_contents().operations
    if not any(op in (b'l',b'c') for _,op in ops) or not any(op==b'S' for _,op in ops):raise ValueError('No vector stroke content')
    strokes=sum(op==b'S' for _,op in ops)
    if views is not None:
        expected=2+sum(1 if r['type']=='Line' else len(arc_intervals(r)) for v in views.values() for records in v.values() for r in records) # border, footer, actual drawing strokes
        if strokes!=expected:raise ValueError('PDF vector stroke count mismatch')
    return {'pages':1,'page_mm':[297,210],'vector_strokes':strokes,'scope':'structure and page size; not independent PDF feature or physical print certification'}
