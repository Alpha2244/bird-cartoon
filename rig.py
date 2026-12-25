"""Meena's family and Badmash Khan in moving parts and plays actions.json on them."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

from bird_draw import B,layer,sc,fill,circ,bez,shape,OUT,S
N=500

# ---- the family (same settings as the approved pictures) ----
Y=((255,208,35),(232,145,15),(255,242,135),(255,246,195),(252,185,22),(248,160,18))
def bird(*col,**k):
    p=dict(head=(285,170,92,88),torso=(225,305,100,78),legl=45,iris=(95,55,30),lash=False); p.update(k)
    return dict(parts=B(*col,**p),**{n:p[n] for n in ("head","torso","legl","iris","lash")})
FAMILY={
 "meena": lambda: bird(*Y,head=(285,178,96,92),torso=(228,315,90,72),lash=True,acc=("dupatta",),crest=None,iris=(35,125,85),legl=38),
 "khaond":lambda: bird((255,170,30),(205,100,10),(255,215,100),(255,232,170),(230,130,15),(200,105,15),head=(285,162,94,90),torso=(225,305,108,86),vc=(125,35,45),vd=(80,15,30),acc=("vest","pakol","mustache","blush")),
 "zwe":   lambda: bird((255,215,50),(235,155,20),(255,245,150),(255,248,205),(250,190,30),(250,190,30),head=(272,212,102,96),torso=(232,345,68,56),bk=(.72,.72),tailk="stub",legl=26,crest="tuft",cc=(240,120,30),vc=(30,110,80),vd=(15,70,55),acc=("vest",)),
 "lor":   lambda: bird(*Y,head=(272,212,102,96),torso=(232,345,66,54),bk=(.72,.72),tailk="stub",legl=26,crest="curl",cc=(255,190,30),lash=True,acc=("flower",),iris=(35,125,85)),
 "badmash":lambda: bird((235,110,40),(175,60,20),(255,170,80),(255,215,140),(30,120,100),(25,95,90),tailk="long",crest="spikes",cc=(220,35,40),torso=(225,305,108,88),brow="angry",vc=(45,55,95),vd=(25,30,60),acc=("vest","mustache"),mc=(175,45,25),iris=(120,60,20)),
}

def face(b,eyes,brows):
    """eyes and eyebrows are drawn fresh so they can change"""
    im=layer(N,N); D=ImageDraw.Draw(im); hx,hy=b["head"][:2]
    def line(p,w): D.line(sc(p),fill=OUT,width=int(w*S),joint="curve")
    for i,(ex,ey,w,h) in enumerate(((hx-10,hy-10,26,31),(hx+46,hy-12,21,30))):
        if eyes in ("closed","happy"):
            k=16 if eyes=="closed" else -18
            line(bez((ex-w,ey+2),(ex-8,ey+k),(ex+8,ey+k),(ex+w,ey+2)),6)
            top=ey-12
        else:
            wide=1.16 if eyes=="wide" else 1.0; q=.62 if eyes=="wide" else 1.0
            ww,hh=w*wide,h*wide
            fill(im,circ(ex,ey,ww,hh),(255,255,255),(212,224,242),None,3)
            fill(im,circ(ex+5,ey+3,w*.66*q,h*.64*q),b["iris"],None,None,0)
            fill(im,circ(ex+6,ey+4,w*.4*q,h*.4*q),(30,18,18),None,None,0)
            fill(im,circ(ex+11,ey-6,6.5,7.5),(255,255,255),None,None,0)
            if eyes=="half": fill(im,shape(((ex-ww,ey),(ex-ww,ey-hh-8),(ex+ww,ey-hh-8),(ex+ww,ey)),((ex+ww,ey),(ex+8,ey+6),(ex-8,ey+6),(ex-ww,ey))),(255,196,45),None,None,3)
            else: line(bez((ex-ww,ey-6),(ex-ww*.6,ey-hh-6),(ex+ww*.6,ey-hh-6),(ex+ww,ey-6)),5.5)
            top=ey-hh
        if b["lash"] and eyes!="happy":
            yy=top+4 if eyes!="closed" else ey+10
            for k in (-1,0,1):
                if eyes=="closed": line([(ex+k*10,yy),(ex+k*14,yy+10)],4)
                else: line([(ex-w*.55+k*7,yy),(ex-w*.55+k*11-9,yy-15)],4)
        by=ey-h-20
        inner,outer=(1,-1) if i==0 else (-1,1)   # inner end of the brow is towards the beak
        if brows=="sad": line([(ex-18*inner,by+12),(ex+18*inner,by-6)],6)
        elif brows=="raised": line(bez((ex-18,by-8),(ex-6,by-22),(ex+6,by-22),(ex+18,by-8)),6)
        else: line(bez((ex-18,by+6),(ex-6,by-6),(ex+6,by-6),(ex+18,by+4)),6)
    return im.resize((N,N),Image.LANCZOS)

A=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'actions.json')))["actions"]
def val(keys,t,d=0.0):
    if not keys: return d
    if t<=keys[0][0]: return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=t<=b:
            u=(t-a)/(b-a); u=u*u*(3-2*u); return x+(y-x)*u
    return keys[-1][1]
def step(keys,t,d):
    for k,v in keys or []:
        if t>=k: d=v
    return d

CW,CH,OX,OY=700,700,100,150
def canvas(im):
    c=Image.new("RGBA",(CW,CH)); c.alpha_composite(im,(OX,OY)); return c
def move(im,rot=0,pivot=(0,0),dx=0,dy=0,sx=1,sy=1,anchor=None):
    if rot: im=im.rotate(-rot,resample=Image.BICUBIC,center=pivot)
    if sx!=1 or sy!=1:
        ax,ay=anchor or pivot
        im=im.transform(im.size,Image.AFFINE,(1/sx,0,ax-ax/sx,0,1/sy,ay-ay/sy),Image.BICUBIC)
    if dx or dy: im=im.transform(im.size,Image.AFFINE,(1,0,-dx,0,1,-dy),Image.BICUBIC)
    return im
def dim(im,k=.78):
    out=ImageEnhance.Brightness(im.convert("RGB")).enhance(k).convert("RGBA"); out.putalpha(im.getchannel("A")); return out

def pose(b,action,time):
    """one frame of `action` at `time` seconds, on a 700x700 transparent canvas; feet line at b['floor']"""
    a=A[action]; t=(time/a["seconds"])%1.0 if a["loop"] else min(1.0,time/a["seconds"])
    p=b["parts"]; hx,hy,hr,hry=b["head"]; tx,ty,rx,ry=b["torso"]
    floor=ty+ry+b["legl"]+OY; H=floor-(hy-hry+OY)
    ch=lambda part,key,d=0.0: val(a.get(part,{}).get(key),t,d) if isinstance(a.get(part),dict) else d
    sq=ch("body","squash")
    body=dict(rot=ch("body","rot"),pivot=(tx+OX,ty+OY+ry*.35))
    bdx,bdy=ch("body","x")*H,ch("body","y")*H
    def upper(im):   # everything above the legs follows the body
        im=move(im,body["rot"],body["pivot"])
        return move(im,pivot=(tx+OX,floor),dx=bdx,dy=bdy,sx=1+sq*.7,sy=1-sq)
    neck=(hx+OX-25,hy+OY+hry*.75)
    def headpart(im):
        return upper(move(im,ch("head","rot"),neck,ch("head","x")*H,ch("head","y")*H))
    out=Image.new("RGBA",(CW,CH))
    put=out.alpha_composite
    wpiv=(tx+2+5*rx/100+OX,ty-25+5*rx/100+OY)
    wn=ch("wing_near","rot")
    if "wing_far" in a:   # second wing, only seen when the wings open
        put(upper(move(dim(canvas(p["wing_near"])),ch("wing_far","rot"),wpiv,dx=34,dy=-22)))
    put(upper(move(canvas(p["tail"]),ch("tail","rot"),(tx-rx+30+OX,ty+OY+5))))
    air=max(0,-bdy)
    for leg,x in (("leg_far",tx-28),("leg_near",tx+22)):
        put(move(canvas(p[leg]),ch(leg,"rot"),(x+OX,ty+ry-12+OY),bdx,min(0,bdy),1,ch(leg,"scale",1),(x+OX,floor)))
    put(upper(canvas(p["body"])))
    if "vest" in p: put(upper(canvas(p["vest"])))
    for n in ("crest","head"):
        if n in p: put(headpart(canvas(p[n])))
    eyes=step(a.get("eyes"),t,"open"); brows=a.get("brows","soft")
    key=(eyes,brows)
    if key not in b.setdefault("faces",{}): b["faces"][key]=face(b,eyes,brows)
    put(headpart(canvas(b["faces"][key])))
    op=val(a.get("beak_lower"),t)
    bx,by=hx+28+OX,hy+26+OY
    if op>.03:   # dark inside of the mouth
        m=layer(CW,CH); u=1.0
        fill(m,[(bx+2,by+10),(bx+46,by+14),(bx+36,by+19+op*27),(bx+14,by+18+op*22)],(120,35,40),None,None,2)
        put(headpart(m.resize((CW,CH),Image.LANCZOS)))
    put(headpart(move(canvas(p["beak_lower"]),op*28,(bx+2,by+14),dy=op*9)))
    put(headpart(canvas(p["beak_upper"])))
    if "acc" in p: put(headpart(canvas(p["acc"])))
    if "body_top" in p: put(upper(canvas(p["body_top"])))
    put(upper(move(canvas(p["wing_near"]),wn,wpiv)))
    for e in a.get("effects",[]):
        fx=Image.new("RGBA",(CW,CH)); d=ImageDraw.Draw(fx)
        def drop(x,y,r):
            d.polygon([(x-r*.85,y),(x,y-r*2),(x+r*.85,y)],fill=(120,200,255,240)); d.ellipse([x-r,y-r*.7,x+r,y+r*1.2],fill=(120,200,255,240),outline=(30,110,190,255),width=2)
        if e=="tears":
            for ex in (hx-14+OX,hx+50+OX):
                for k in (0,.5):
                    u=(t*2+k)%1; drop(ex-u*14,hy+12+OY+u*85,7+3*u)
        if e=="sweat_drop": drop(hx-78+OX,hy-45+OY+t*26,15)
        put(headpart(fx))
    return glow(out),floor
def glow(full):
    box=full.getbbox(); im=full.crop(box)   # only work on the bird, much faster
    al=im.getchannel("A")
    rgb=ImageEnhance.Color(im.convert("RGB")).enhance(1.22)
    inner=al.filter(ImageFilter.MinFilter(9))
    for col,dx,dy,k in (((255,235,170),-18,16,.7),((255,150,60),16,-12,.4)):
        e=ImageChops.subtract(inner,ImageChops.offset(al,dx,dy)).filter(ImageFilter.GaussianBlur(6))
        e=ImageChops.multiply(e,inner).point(lambda v:int(v*k))
        rgb=Image.composite(ImageChops.screen(rgb,Image.new("RGB",im.size,col)),rgb,e)
    out=rgb.convert("RGBA"); out.putalpha(al)
    res=Image.new("RGBA",full.size); res.paste(out,box[:2]); return res

def frame(b,action,time):
    """same as pose(), but remembers frames so repeated cycles are not drawn twice"""
    a=A[action]; n=max(1,round(a["seconds"]*24))
    k=round(time*24)%n if a["loop"] else min(n,round(time*24))
    c=b.setdefault("frames",{})
    if (action,k) not in c: c[action,k]=pose(b,action,k/24)
    return c[action,k]
