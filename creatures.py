"""Animals and people that move: four legs, two legs, snake. Same action names as the birds
(stand, walk, hop, talk, explain, point, shrug, peck = eat, sleep, scared, cry).  All face right."""
import math, functools
from PIL import Image, ImageDraw
from things import Pen, OUT
from fast import move
W,H,FLOOR=640,480,462
TAU=2*math.pi
def part(draw):
    p=Pen(W,H); draw(p); return p.done()
def turn(im,deg,pivot,dx=0,dy=0): return move(im,deg,pivot,dx,dy)   # positive = clockwise
@functools.lru_cache(None)
def quad_face(mouth,shut,sleeping):
    p=Pen(W,H); eyes(p,437,165,16,shut,48)
    if mouth: p.oval(495,240,22,4+mouth*3.5,(130,40,45),shade=False,line=2)
    elif not sleeping: p.line([(478,240),(495,247),(512,240)],w=3)
    return p.done()
@functools.lru_cache(None)
def person_face(mouth,shut,mustache):
    p=Pen(W,H); eyes(p,310,132,13,shut,40)
    if mustache: p.poly([(300,166),(340,160),(385,168),(382,178),(340,172),(305,180)],(70,45,30))
    if mouth: p.oval(342,185,17,3+mouth*3.3,(130,40,45),shade=False,line=2)
    else: p.line([(328,184),(342,190),(357,184)],w=3)
    return p.done()
def eyes(p,x,y,r,shut,gap=None):
    for ex in (x,x+(gap or r*2.2)):
        if shut: p.line([(ex-r,y),(ex,y+r*.7),(ex+r,y)],w=4)
        else:
            p.oval(ex,y,r,r*1.15,(255,255,255),shade=False,line=2); p.oval(ex+r*.25,y+2,r*.55,r*.65,(35,22,20),shade=False,line=0)
            p.oval(ex+r*.45,y-r*.3,r*.2,r*.2,(255,255,255),shade=False,line=0)

# ---------------- four legs ----------------
ANIMALS={
 "golden_cow":dict(size=330,body=(250,195,45),light=(255,235,150),spot=(255,218,90),horns=(255,250,215),ear="side",muzzle=(255,215,170),tail="tuft",shine=True),
 "cow":dict(size=330,body=(245,240,232),light=(255,255,255),spot=(70,55,50),horns=(235,220,180),ear="side",muzzle=(250,185,180),tail="tuft"),
 "goat":dict(size=260,body=(205,170,130),light=(240,220,190),horns=(150,120,90),ear="side",muzzle=(240,215,190),tail="short",beard=True),
 "cat":dict(size=200,body=(240,145,55),light=(255,220,170),spot=(205,100,35),ear="point",tail="long",whisk=True),
 "dog":dict(size=230,body=(165,105,60),light=(235,200,155),ear="flop",tail="long",muzzle=(235,200,155)),
}
@functools.lru_cache(None)
def quad_parts(name):
    a=ANIMALS[name]; c=a["body"]; dark=tuple(int(v*.75) for v in c)
    def leg(x,col):
        def d(p):
            p.poly([(x-26,300),(x+26,300),(x+18,438),(x-18,438)],col)
            p.poly([(x-20,436),(x+20,436),(x+24,FLOOR-2),(x-24,FLOOR-2)],(95,65,50))
        return part(d)
    def tail(p):
        if a["tail"]=="long": p.line([(140,270),(90,240),(70,180),(92,140)],OUT,28); p.line([(140,270),(90,240),(70,180),(92,140)],c,21)
        elif a["tail"]=="short": p.poly([(140,255),(95,215),(112,265)],c)
        else: p.line([(135,260),(92,290),(82,350)],OUT,15); p.line([(135,260),(92,290),(82,350)],c,9); p.oval(82,362,19,28,(110,75,45))
    def body(p):
        p.oval(265,285,150,90,c); p.oval(275,335,95,34,a["light"],shade=False,line=0)
        if a.get("spot"):
            for x,y,rx,ry in ((200,250,42,30),(300,300,30,22),(350,245,26,30)): p.oval(x,y,rx,ry,a["spot"],shade=False,line=0)
    def head(p):
        p.poly([(345,250),(415,170),(470,215),(410,310)],c,line=0)
        if a["ear"]=="point":
            for x in (405,470): p.poly([(x,140),(x+22,70),(x+52,135)],c)
        if a.get("horns"):
            for x,s in ((425,-1),(492,1)): p.poly([(x-12,135),(x+s*30,70),(x+14,132)],a["horns"])
        if a["ear"]=="side":
            p.oval(388,160,38,18,dark); p.oval(530,158,34,18,dark)
        p.oval(460,185,76,70,c)
        if a["ear"]=="flop":
            p.oval(400,190,24,58,dark); p.oval(522,185,22,55,dark)
        if a.get("muzzle"):
            p.oval(490,222,56,36,a["muzzle"]); p.oval(470,214,6,9,dark,shade=False,line=0); p.oval(512,214,6,9,dark,shade=False,line=0)
        else: p.poly([(486,203),(508,203),(497,215)],(230,100,110))
        if a.get("whisk"):
            for dy in (-6,8,22): p.line([(520,215+dy/2),(575,208+dy)],w=2); p.line([(470,215+dy/2),(420,208+dy)],w=2)
        if a.get("beard"): p.poly([(470,252),(515,252),(488,300)],(245,235,215))
    return dict(far=[leg(205,dark),leg(355,dark)],near=[leg(170,c),leg(325,c)],tail=part(tail),body=part(body),head=part(head))

def quad(name,act,t,talk=None):
    act,*extra=sorted(act.split("+"),key=lambda n:("walk","hop","scared","sleep").index(n) if n in ("walk","hop","scared","sleep") else 9)
    a=ANIMALS[name]; q=quad_parts(name); s=math.sin
    bob=s(t*TAU*.5)*2; head=s(t*TAU*.4)*3; tail=s(t*TAU*.6)*10; legs=[0,0]; hy=0; mouth=0; shut=(t%3)>2.85; lift=0; dx=0
    if act=="walk": w=s(t*TAU*1.3); legs=[w*24,-w*24]; bob=-abs(s(t*TAU*1.3))*7; head=w*5; tail=w*18
    elif act=="hop": u=abs(s(t*TAU*.9)); lift=-u*60; legs=[u*30,-u*30]
    elif act in ("talk","explain","point","shrug","cry"):
        mouth=max(0,s(t*TAU*3.2)); head=s(t*TAU*.9)*8+(-10 if act=="shrug" else 0); tail=s(t*TAU)*18
        if act in ("explain","point"): lift_leg=(s(t*TAU*.7)+1)/2; legs=[0,0]; q_front=-45*lift_leg
        if act=="cry": head=16+s(t*TAU*2)*3; shut=True
    elif act=="peck": head=38+s(t*TAU*2.5)*6; hy=18; mouth=max(0,s(t*TAU*2.5))*.5
    elif act=="sleep": head=26; hy=40; bob=40+s(t*TAU*.35)*3; shut=True; tail=0
    elif act=="scared": dx=s(t*TAU*9)*5; head=-12; tail=-30; mouth=.8; shut=False
    for e in extra:   # things done at the same time
        if e=="peck": head=38+s(t*TAU*2.5)*6; hy=18; mouth=max(mouth,max(0,s(t*TAU*2.5))*.5)
        elif e in ("talk","explain","point","shrug"): mouth=max(mouth,max(0,s(t*TAU*3.2))); head+=s(t*TAU*.9)*7
    if talk is not None: mouth=talk
    out=Image.new("RGBA",(W,H)); put=out.alpha_composite
    base=bob+lift
    for im,x,ang in zip(q["far"],(205,355),(legs[1],legs[0])):
        put(turn(im,0 if act=="sleep" else ang,(x,310),dx,lift))
    put(turn(q["tail"],tail,(140,265),dx,base))
    put(turn(q["body"],0,(265,285),dx,base))
    front=-45*(s(t*TAU*.7)+1)/2 if act in ("explain","point") else None
    for i,(im,x,ang) in enumerate(zip(q["near"],(170,325),legs)):
        if i==1 and front is not None: ang=front
        put(turn(im,0 if act=="sleep" else ang,(x,310),dx,lift))
    # head with its own face
    h=q["head"].copy(); h.alpha_composite(quad_face(round(max(0,mouth)*4) if mouth>.05 else 0,shut,act=="sleep"))
    put(turn(h,head,(385,250),dx,base+hy))
    if a.get("shine"):
        d=ImageDraw.Draw(out)
        for i,(x,y) in enumerate(((150,200),(330,120),(560,120),(240,310),(420,330))):
            r=max(0,s(t*TAU*.8+i*1.7))*18
            if r>2: d.polygon([(x,y-r),(x+r*.25,y-r*.25),(x+r,y),(x+r*.25,y+r*.25),(x,y+r),(x-r*.25,y+r*.25),(x-r,y),(x-r*.25,y-r*.25)],fill=(255,255,225,245))
    return out

# ---------------- snake ----------------
SNAKES={"snake":dict(size=190,body=(90,175,70),belly=(215,225,110)),"cobra":dict(size=240,body=(150,105,60),belly=(235,205,130),hood=True)}
def snake(name,act,t,talk=None):
    act,*extra=sorted(act.split("+"),key=lambda n:("walk","hop","scared","sleep").index(n) if n in ("walk","hop","scared","sleep") else 9)
    a=SNAKES[name]; K=2; im=Image.new("RGBA",(W*K,H*K)); d=ImageDraw.Draw(im); s=math.sin
    speed={"walk":1.4,"scared":3.0,"sleep":0.05}.get(act,.45); amp=30 if act=="walk" else 20
    pts=[]
    for i in range(46):   # tail (left) to neck
        u=i/45; x=50+u*370; r=8+min(1,u*1.8)*30
        y=FLOOR-r-max(0,s(u*13-t*TAU*speed))*amp*(1-u*.5)
        pts.append((x,y,r))
    rise=0 if act in ("walk","sleep") else 150 if act in ("scared","talk","explain","point") else 100
    sway=s(t*TAU*.8)*22
    x0,y0,r0=pts[-1]
    for i in range(1,31):   # raised neck
        u=i/30; pts.append((x0+math.sin(u*math.pi)*55+u*55+sway*u*u,y0-rise*u,r0*(1-.15*u)))
    hx,hy=pts[-1][0]+18,pts[-1][1]-6
    def oval(x,y,rx,ry,c): d.ellipse([(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K],fill=c)
    for x,y,r in pts: oval(x,y,r+4,r+4,OUT)
    if a.get("hood") and rise: oval(hx-30,hy+28,64,74,OUT); oval(hx-30,hy+28,60,70,a["body"]); oval(hx-22,hy+34,34,48,a["belly"])
    oval(hx,hy,50,37,OUT)
    for i,(x,y,r) in enumerate(pts):
        oval(x,y,r,r,a["body"]); oval(x,y+r*.45,r*.6,r*.42,a["belly"])
    for x,y,r in pts[4::7]: oval(x,y-r*.45,r*.32,r*.32,tuple(int(v*.7) for v in a["body"]))
    oval(hx,hy,46,33,a["body"])
    if act=="sleep":
        d.line([((hx-6)*K,(hy-8)*K),((hx+12)*K,(hy-6)*K)],fill=OUT,width=4*K)
    else:
        oval(hx+4,hy-13,15,17,OUT); oval(hx+4,hy-13,13,15,(255,240,90)); oval(hx+9,hy-12,4,11,(30,20,20))
    if (t*2.2)%1<.45 and act!="sleep":
        L=38+s(t*40)*6
        d.line([((hx+42)*K,(hy+8)*K),((hx+42+L)*K,(hy+14)*K),((hx+56+L)*K,(hy+4)*K)],fill=(220,40,70),width=5*K,joint="curve")
        d.line([((hx+42+L)*K,(hy+14)*K),((hx+56+L)*K,(hy+24)*K)],fill=(220,40,70),width=5*K)
    return im.resize((W,H),Image.LANCZOS)

# ---------------- two legs (people) ----------------
PEOPLE={"man":dict(size=430,shirt=(60,120,200),pant=(225,215,195),hat=(150,110,75)),
        "hunter":dict(size=440,shirt=(95,125,60),pant=(110,90,65),hat=(80,60,45),mustache=True),
        "boy":dict(size=330,shirt=(225,80,70),pant=(70,80,130),hat=(240,190,60))}
SKIN=(245,190,145)
@functools.lru_cache(None)
def person_parts(name):
    a=PEOPLE[name]; dk=lambda c: tuple(int(v*.75) for v in c)
    def leg(x,c): return part(lambda p:(p.poly([(x-24,300),(x+24,300),(x+18,440),(x-18,440)],c),p.oval(x+10,447,34,14,(75,50,40))))
    def arm(c): return part(lambda p:(p.poly([(298,205),(342,205),(335,305),(306,305)],c),p.oval(320,318,18,19,SKIN)))
    def body(p): p.poly([(272,200),(368,200),(384,335),(256,335)],a["shirt"]); p.line([(320,205),(320,300)],dk(a["shirt"]),4)
    def head(p):
        p.oval(320,135,72,72,SKIN); p.oval(250,140,12,18,SKIN)
        p.oval(320,83,72,36,a["hat"]); p.oval(322,100,80,13,dk(a["hat"]))
        p.oval(372,150,13,11,(235,165,125),shade=False,line=2)
    return dict(legs=[leg(300,dk(a["pant"])),leg(340,a["pant"])],arms=[arm(dk(a["shirt"])),arm(a["shirt"])],body=part(body),head=part(head))
def person(name,act,t,talk=None):
    act,*extra=sorted(act.split("+"),key=lambda n:("walk","hop","scared","sleep").index(n) if n in ("walk","hop","scared","sleep") else 9)
    a=PEOPLE[name]; q=person_parts(name); s=math.sin
    legs=0; arms=[s(t*TAU*.4)*4,-s(t*TAU*.4)*4]; head=s(t*TAU*.35)*3; bob=s(t*TAU*.5)*2; mouth=0; shut=(t%3)>2.85; dx=0
    if act=="walk": w=s(t*TAU*1.2); legs=w*24; arms=[w*30,-w*30]; bob=-abs(w)*8
    elif act=="hop": u=abs(s(t*TAU*.9)); bob=-u*60; arms=[-150*u,150*u]
    elif act in ("talk","explain"):
        big=1 if act=="explain" else .55
        mouth=max(0,s(t*TAU*3.2)); arms=[-(30+55*(s(t*TAU*.9)+1)/2)*big,(20+40*(s(t*TAU*.7)+1)/2)*big]; head=s(t*TAU*.9)*7
    elif act=="point": mouth=max(0,s(t*TAU*3)); arms=[0,-95+s(t*TAU*2)*4]; head=4
    elif act=="shrug": mouth=max(0,s(t*TAU*2))*.5; arms=[65,-65]; head=-10
    elif act=="peck": arms=[-55,-75+s(t*TAU*2)*20]; head=18
    elif act=="sleep": head=22; shut=True; arms=[0,0]
    elif act=="scared": dx=s(t*TAU*9)*5; arms=[150,-150]; mouth=1; shut=False
    elif act=="cry": arms=[-125,-135]; head=14; shut=True; mouth=.5+s(t*TAU*3)*.3
    for e in extra:
        if e=="peck": arms[1]=-75+s(t*TAU*2)*20; head=18
        elif e in ("talk","explain","point","shrug"):
            mouth=max(mouth,max(0,s(t*TAU*3.2))); head+=s(t*TAU*.9)*6; arms[1]=-30-50*(s(t*TAU*.9)+1)/2
    if talk is not None: mouth=talk
    out=Image.new("RGBA",(W,H)); put=out.alpha_composite
    lift=bob if act=="hop" else 0
    put(turn(q["arms"][0],arms[0],(320,220),dx-12,bob))
    put(turn(q["legs"][0],-legs,(300,320),dx,lift)); put(turn(q["legs"][1],legs,(340,320),dx,lift))
    put(turn(q["body"],0,(320,270),dx,bob))
    h=q["head"].copy(); h.alpha_composite(person_face(round(max(0,mouth)*4) if mouth>.05 else 0,shut,bool(a.get("mustache"))))
    put(turn(h,head,(320,200),dx,bob))
    put(turn(q["arms"][1],arms[1],(320,220),dx+6,bob))
    return out

KINDS={**{n:(quad,v) for n,v in ANIMALS.items()},**{n:(snake,v) for n,v in SNAKES.items()},**{n:(person,v) for n,v in PEOPLE.items()}}
SIZE={n:v["size"] for n,(f,v) in KINDS.items()}
@functools.lru_cache(maxsize=600)
def frame(name,action,k,talk=None):
    """frame number k (24 per second)"""
    return KINDS[name][0](name,action,k/24,talk)
@functools.lru_cache(None)
def top(name):
    return frame(name,"stand",0).getbbox()[1]
