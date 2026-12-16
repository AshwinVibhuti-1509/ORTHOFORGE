"""Generate genuine academic STEP sources, HLR exports, and CAD-mesh thumbnails.
Run from source root with pinned runtime. Does not regenerate original S/G fixtures.
"""
import base64,hashlib,json,math,sys,platform,importlib.metadata as md
from pathlib import Path
from dataclasses import asdict
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'shared'),str(ROOT/'tests')]
from backend.catalogue import SPECIFICATIONS
from backend.geometry import roundtrip,drawing,bounds,mesh,passing
from backend.render import svg,pdf
from backend.verify_output import verify_svg,verify_pdf
from academic_checks import verify_reconstruction,compare_raw
import numpy as np
from PIL import Image


def thumbnail(solid,front,direction=None):
    # Offline CAD-derived illustration, depth-buffered software rasterization.
    # Not engineering HLR, and not a screenshot of the website.
    m=mesh(solid);p=np.asarray(m['vertices'],dtype=float);tri=np.asarray(m['triangles'],dtype=int)
    directions={'-Y':(1,-1,0.85),'+Y':(-1,1,0.85),'+X':(1,1,.85),'-X':(-1,-1,.85)}
    n=np.array(direction or directions[front],dtype=float);n/=np.linalg.norm(n);u=np.cross([0.,0.,1.],n);u/=np.linalg.norm(u);v=np.cross(n,u)
    projected=np.column_stack((p@u,-p@v));depth=p@n;low=projected.min(0);high=projected.max(0);center=(low+high)/2
    w,h=360,240;scale=min((w-44)/(high[0]-low[0]),(h-35)/(high[1]-low[1]));xy=(projected-center)*scale+[w/2,h/2]
    zbuf=np.full((h,w),-np.inf);rgb=np.zeros((h,w,4),dtype=np.uint8);normals=np.zeros((h,w,3),dtype=np.float32)
    light=np.array([-.3,-.6,1.]);light/=np.linalg.norm(light)
    for face in tri:
        a,b,c=xy[face];normal=np.cross(p[face[1]]-p[face[0]],p[face[2]]-p[face[0]]);length=np.linalg.norm(normal)
        if length<1e-12:continue
        normal/=length;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(den)<1e-8:continue
        x0=max(0,int(np.floor(min(a[0],b[0],c[0]))));x1=min(w-1,int(np.ceil(max(a[0],b[0],c[0]))));y0=max(0,int(np.floor(min(a[1],b[1],c[1]))));y1=min(h-1,int(np.ceil(max(a[1],b[1],c[1]))));
        if x0>x1 or y0>y1:continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1];xx=xx+.5;yy=yy+.5
        aa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den;bb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;cc=1-aa-bb
        zz=aa*depth[face[0]]+bb*depth[face[1]]+cc*depth[face[2]];reg=zbuf[y0:y1+1,x0:x1+1];mask=(aa>=-1e-7)&(bb>=-1e-7)&(cc>=-1e-7)&(zz>reg)
        if not np.any(mask):continue
        reg[mask]=zz[mask];f=.54+.46*abs(float(normal@light));col=np.array([148,193,220])*f+np.array([11,19,26]);rgb[y0:y1+1,x0:x1+1][mask]=[*np.clip(col,0,255).astype(np.uint8),255];normals[y0:y1+1,x0:x1+1][mask]=normal
    # Darken true silhouette and strong normal discontinuities; no mesh edges.
    filled=rgb[:,:,3]>0;edge=np.zeros((h,w),dtype=bool)
    for axis in (0,1):
        other=np.roll(filled,1,axis=axis);on=filled&other
        edge |= filled&~other
        diff=np.linalg.norm(normals-np.roll(normals,1,axis=axis),axis=2);edge |= on&(diff>.65)
    rgb[edge,:3]=(rgb[edge,:3]*.65).astype(np.uint8)
    from io import BytesIO
    im=Image.fromarray(rgb);buf=BytesIO();im.save(buf,format='PNG',optimize=True)
    return buf.getvalue()


def main():
    evidence=ROOT/'evidence'/'academic1';evidence.mkdir(parents=True,exist_ok=True)
    steps=ROOT/'fixtures'/'steps';assets=ROOT/'frontend'/'assets'/'models'
    manifest=steps/'STEP-SHA256.json';digests=json.loads(manifest.read_text())
    summary={'platform':platform.platform(),'python':sys.version,'packages':{k:md.version(k) for k in ('cadquery','cadquery-ocp','numpy','pillow','reportlab','pypdf')},'models':{}}
    for fid,spec in SPECIFICATIONS.items():
        p=steps/(fid+'.step');s,digest=roundtrip(fid,p);l,v,c=drawing(s,spec['front']);assert passing(c);oracle=verify_reconstruction(fid,s,v)
        txt=svg(l,v,fid,digest);data=pdf(l,v,fid,digest);sc=verify_svg(txt,l,v);pc=verify_pdf(data,v)
        assert passing(sc) and hashlib.sha256(p.read_bytes()).hexdigest()==digest
        (evidence/(fid+'.svg')).write_text(txt,encoding='utf-8');(evidence/(fid+'.pdf')).write_bytes(data)
        image=thumbnail(s,spec['front'],spec.get('thumbnail_direction'));(evidence/(fid+'-thumbnail.png')).write_bytes(image)
        uri=base64.b64encode(image).decode('ascii');(assets/(fid+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="360" height="240" viewBox="0 0 360 240"><title>{fid} CAD-derived educational thumbnail</title><image width="360" height="240" xlink:href="data:image/png;base64,{uri}"/></svg>',encoding='utf-8')
        rec={'dimensions':bounds(s).dimensions,'volume_mm3':s.Volume(),'valid':s.isValid(),'solid_count':len(s.Solids()),'source_sha256':digest,'front':spec['front'],'scale':l.scale,'faces':len(s.Faces()),'edges':len(s.Edges()),'reconstruction_status':spec['reconstruction_status'],'selected_oracle':oracle,'layout':asdict(l),'views':v,'extracted_checks':c,'svg_readback':sc,'pdf_readback':pc}
        (evidence/(fid+'-geometry.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        summary['models'][fid]={k:val for k,val in rec.items() if k not in ('layout','views','extracted_checks','svg_readback','pdf_readback')};summary['models'][fid]['edge_counts']={k:{kind:len(a) for kind,a in view.items()} for k,view in v.items()};digests[fid]=digest
        print(fid,'PASS: genuine STEP, selected features, SVG/PDF readback, CAD thumbnail',flush=True)
    manifest.write_text(json.dumps(digests,indent=2)+'\n',encoding='utf-8');(evidence/'FEASIBILITY.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

if __name__=='__main__':main()
