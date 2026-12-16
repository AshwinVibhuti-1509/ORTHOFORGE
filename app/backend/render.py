"""A4 vector output from exact-mode HLR records; no mesh data used."""
from xml.sax.saxutils import escape
from io import BytesIO
import math
from backend.coverage import arc_intervals
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from orthoforge.domain.projection import scale_label

def transform(layout,name,p):
    v=layout.views[name];b=v.model_bounds;s=layout.scale
    return (v.center[0]+s*(p[0]-(b[0]+b[2])/2),v.center[1]+s*(p[1]-(b[1]+b[3])/2))

def svg(layout,views,name,source_sha=""):
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">','<rect width="297" height="210" fill="#FAFAF8"/>','<rect x="10" y="10" width="277" height="190" fill="none" stroke="#17212B" stroke-width="0.25"/>', '<g font-family="sans-serif" fill="#17212B">','<text x="15" y="19" font-size="5" font-weight="bold">ORTHOFORGE / ENGINEERING DRAWING</text>',f'<text x="15" y="26" font-size="3.2">{escape(name)} | {layout.convention} | {scale_label(layout.scale)} | mm</text>','</g>','<g id="DrawingContent" fill="none" stroke="#17212B">']
    for view,rec in views.items():
        for kind in ('hidden','visible'):
            style='stroke-width="0.22" stroke-dasharray="2 1"' if kind=='hidden' else 'stroke-width="0.35"'
            out.append(f'<g id="{view}-{kind}" {style}>')
            for r in rec[kind]:
                if r['type']=='Line':
                    (x,y),(x2,y2)=[transform(layout,view,p) for p in r['points']];out.append(f'<line x1="{x:.9f}" y1="{210-y:.9f}" x2="{x2:.9f}" y2="{210-y2:.9f}"/>')
                else:
                    x,y=transform(layout,view,r['center']);rad=layout.scale*r['radius']
                    for lo,hi in arc_intervals(r):
                        if hi-lo>=2*math.pi-1e-10:
                            out.append(f'<circle cx="{x:.9f}" cy="{210-y:.9f}" r="{rad:.9f}"/>')
                        else:
                            a,b=x+rad*math.cos(lo),210-y-rad*math.sin(lo)
                            c,d=x+rad*math.cos(hi),210-y-rad*math.sin(hi)
                            out.append(f'<path d="M {a:.9f} {b:.9f} A {rad:.9f} {rad:.9f} 0 {int(hi-lo>math.pi)} 0 {c:.9f} {d:.9f}"/>')
            out.append('</g>')
    out.append('</g><g font-family="sans-serif" font-size="3.3" fill="#17212B" text-anchor="middle">')
    for v,p in layout.views.items():out.append(f'<text x="{p.center[0]}" y="{210-p.rect[1]+5}">{v.upper()} VIEW</text>')
    out.extend(['</g>','<path d="M10 184 H287" stroke="#17212B" stroke-width="0.25"/>','<text x="15" y="191" font-family="sans-serif" font-size="3" fill="#17212B">OCCT exact-mode HLR | Web Studio RC2 candidate | Not independently certified</text>',f'<text x="15" y="196" font-family="sans-serif" font-size="3" fill="#17212B">A4 LANDSCAPE / PRINT AT 100% / MODEL UNITS mm{escape(" / SHA-256 "+source_sha[:16]) if source_sha else ""}</text>','</svg>'])
    return '\n'.join(out)

def pdf(layout,views,name,source_sha=""):
    buf=BytesIO();c=canvas.Canvas(buf,pagesize=(297*mm,210*mm));c.setTitle('ORTHOFORGE Web Studio RC2');c.scale(mm,mm);c.setStrokeColorRGB(.09,.13,.17);c.setLineWidth(.25);c.rect(10,10,277,190)
    c.setFont('Helvetica-Bold',5);c.drawString(15,191,'ORTHOFORGE / ENGINEERING DRAWING');c.setFont('Helvetica',3.2);c.drawString(15,184,f'{name} | {layout.convention} | {scale_label(layout.scale)} | mm')
    for view,rec in views.items():
        for kind in ('hidden','visible'):
            c.setLineWidth(.22 if kind=='hidden' else .35);c.setDash([2,1] if kind=='hidden' else [])
            for r in rec[kind]:
                if r['type']=='Line':a,b=[transform(layout,view,p) for p in r['points']];c.line(*a,*b)
                else:
                    x,y=transform(layout,view,r['center']);rad=layout.scale*r['radius']
                    for lo,hi in arc_intervals(r):
                        if hi-lo>=2*math.pi-1e-10:c.circle(x,y,rad,stroke=1,fill=0)
                        else:c.arc(x-rad,y-rad,x+rad,y+rad,math.degrees(lo),math.degrees(hi-lo))
        p=layout.views[view];c.setFont('Helvetica',3.3);c.drawCentredString(p.center[0],p.rect[1]-5,view.upper()+' VIEW')
    c.setDash([]);c.setLineWidth(.25);c.line(10,26,287,26);c.setFont('Helvetica',3);c.drawString(15,19,'OCCT exact-mode HLR | Web Studio RC2 candidate | Not independently certified');c.drawString(15,14,'A4 LANDSCAPE / PRINT AT 100% / MODEL UNITS mm'+(' / SHA-256 '+source_sha[:16] if source_sha else ''));c.showPage();c.save();return buf.getvalue()
