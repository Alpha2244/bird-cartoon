"""Story things (nest, eggs, food...), drawn big and smooth. Each returns a transparent picture."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
OUT=(70,40,30,255); K=3
class Pen:
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new("RGBA",(w*K,h*K))
    def _paint(s,mask,col,shade=True,line=3):
        box=mask.getbbox()
        if not box: return
        x0,y0=max(0,box[0]-40),max(0,box[1]-40)
        box=(x0,y0,min(mask.width,box[2]+40),min(mask.height,box[3]+40))
        m=mask.crop(box); im=s.im.crop(box)   # only work on the shape itself: much faster
        if line:
            im.paste(OUT,(0,0),m.filter(ImageFilter.MaxFilter(line*K//2*2+1)))
        im.paste(tuple(col)+(255,),(0,0),m)
        if shade:   # soft shadow below right, soft light above left
            for dx,dy,c,a in ((-12,-12,(60,20,60),80),(12,12,(255,255,230),110)):
                e=ImageChops.subtract(m,ImageChops.offset(m,dx*K//2,dy*K//2)).filter(ImageFilter.GaussianBlur(3*K))
                e=ImageChops.multiply(e,m).point(lambda v:v*a//255); im.paste(c+(255,),(0,0),e)
        s.im.paste(im,box[:2])
    def poly(s,pts,col,**k):
        m=Image.new("L",s.im.size); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in pts],fill=255); s._paint(m,col,**k)
    def oval(s,x,y,rx,ry,col,**k):
        m=Image.new("L",s.im.size); ImageDraw.Draw(m).ellipse([(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K],fill=255); s._paint(m,col,**k)
    def line(s,pts,col=OUT,w=3):
        ImageDraw.Draw(s.im).line([(x*K,y*K) for x,y in pts],fill=tuple(col[:3])+(255,),width=int(w*K),joint="curve")
    def done(s): return s.im.resize((s.w,s.h),Image.LANCZOS)

def egg_pts(x,bottom,h,n=60):   # narrow top, round bottom
    r=h/2; cy=bottom-r
    return [(x+r*.78*math.sin(a)*(1-.13*math.cos(a)),cy-r*math.cos(a)) for a in (i*2*math.pi/n for i in range(n))]
EGG=(255,244,222)
def _egg(p,x,b,h,col=EGG):
    p.poly(egg_pts(x,b,h),col)
    for dx,dy,r in ((-.12,-.62,.035),(.15,-.42,.025),(-.18,-.3,.02),(.08,-.72,.018)): p.oval(x+dx*h,b+dy*h,r*h,r*h,(214,176,130),shade=False,line=0)
def _crack(p,x,b,h):
    pts=[(-.27,-.55),(-.14,-.63),(-.05,-.52),(.06,-.66),(.13,-.54),(.27,-.6)]
    p.line([(x+dx*h,b+dy*h) for dx,dy in pts],w=4)
    p.line([(x+.06*h,b-.66*h),(x+.02*h,b-.8*h),(x+.08*h,b-.86*h)],w=3)
def _shell(p,x,b,h,top=False,col=EGG):
    """lower half (or the top cap) of a broken egg"""
    pts=egg_pts(x,b,h,120); mid=b-h*(.46 if not top else .56)
    part=[q for q in pts if (q[1]<=mid if top else q[1]>=mid)]
    part.sort(key=lambda q:q[0],reverse=not top)
    a,z=part[-1][0],part[0][0]
    teeth=[(a+(z-a)*i/8,mid+(h*.07 if i%2 else -h*.05)*(1 if 0<i<8 else 0)) for i in range(9)]
    p.poly(part+teeth,col)
def _chick(p,x,b,h):
    y=b-h*.55
    for dx in (-.04,.03): p.line([(x+dx*h,y-h*.24),(x+dx*h*3,y-h*.37)],(230,160,20),4)
    p.oval(x,y,h*.26,h*.25,(255,218,60))
    for dx in (-.1,.1):
        p.oval(x+dx*h,y-h*.05,h*.06,h*.07,(255,255,255),shade=False,line=2)
        p.oval(x+dx*h,y-h*.04,h*.033,h*.042,(35,20,20),shade=False,line=0)
        p.oval(x+dx*h+h*.012,y-h*.06,h*.012,h*.012,(255,255,255),shade=False,line=0)
        p.oval(x+dx*h*1.8,y+h*.05,h*.04,h*.028,(255,150,130),shade=False,line=0)
    p.poly([(x-h*.07,y+h*.03),(x+h*.07,y+h*.03),(x,y+h*.13)],(255,135,30))

def egg():
    p=Pen(180,210); _egg(p,90,202,190); return p.done()
def egg_cracked():
    p=Pen(180,210); _egg(p,90,202,190); _crack(p,90,202,190); return p.done()
def egg_hatching():
    p=Pen(220,270); _chick(p,110,262,190); _shell(p,110,262,190)
    _shell(p,112,190,150,top=True); return p.done()
def egg_broken():
    p=Pen(330,170); p.oval(165,140,120,24,(255,252,240),shade=False); p.oval(175,138,34,17,(255,190,30))
    _shell(p,75,158,160); _shell(p,265,236,160,top=True); return p.done()

def _twigs(p,r,cx,y,rx,ry,n,front):
    cols=((150,95,45),(180,125,60),(120,75,35),(205,155,80))
    for i in range(n):
        a=r.uniform(0,math.pi) if front else r.uniform(math.pi,2*math.pi)
        d=r.uniform(.55,1.0); x=cx+math.cos(a)*rx*d; yy=y+math.sin(a)*ry*d
        ang=r.uniform(-.45,.45); l=r.uniform(20,55)
        q=[(x-math.cos(ang)*l,yy-math.sin(ang)*l),(x,yy+r.uniform(-6,6)),(x+math.cos(ang)*l,yy+math.sin(ang)*l)]
        p.line(q,OUT,5); p.line(q,r.choice(cols),3)
def _nest(inside=()):
    p=Pen(420,260); r=random.Random(4)
    p.oval(210,160,175,55,(130,82,38)); _twigs(p,r,210,160,175,55,60,False)
    p.oval(210,158,135,32,(90,55,28),shade=False,line=0)
    for f,x,b,h in inside: f(p,x,b,h)
    p.poly([(35,165)]+[(210-175*math.cos(a),165+80*math.sin(a)) for a in (i*math.pi/30 for i in range(31))]+[(385,165),(300,184),(210,192),(120,184)],(165,108,50))
    _twigs(p,r,210,183,170,55,110,True); return p.done()
def nest(): return _nest()
def nest_eggs(): return _nest([(_egg,148,192,105),(_egg,272,192,105),(_egg,210,200,120)])
def nest_cracked_egg():
    return _nest([(_egg,148,192,105),(_egg,272,192,105),(lambda p,x,b,h:(_egg(p,x,b,h),_crack(p,x,b,h)),210,200,120)])
def nest_hatching():
    def h(p,x,b,s): _chick(p,x,b,s); _shell(p,x,b,s)
    return _nest([(_egg,135,192,105),(_egg,290,192,105),(h,212,205,150)])

def grain():
    p=Pen(260,110); r=random.Random(2)
    p.oval(130,88,110,18,(214,164,60))
    for _ in range(90):
        a=r.random()*7; d=r.random()**.5
        x=130+math.cos(a)*100*d; y=80+math.sin(a)*18*d-(1-d)*30
        p.oval(x,y,8,5,r.choice(((250,205,70),(235,180,55),(255,225,120))),shade=False,line=2)
    return p.done()
def worm():
    p=Pen(220,130); pts=[(25+i*14,95-22*math.sin(i*.75)) for i in range(12)]
    for x,y in pts: p.oval(x,y,17,17,(240,130,140),line=3)
    x,y=pts[-1]; p.oval(x+8,y-8,22,22,(250,145,150))
    for dx in (4,18): p.oval(x+dx,y-14,6,7,(255,255,255),shade=False,line=2); p.oval(x+dx+1,y-13,3,3.5,(30,20,20),shade=False,line=0)
    return p.done()
def mango():
    p=Pen(190,200); p.line([(100,45),(108,14)],(110,70,30),7)
    p.poly([(105,25),(140,6),(176,18),(142,42)],(80,170,60))
    p.oval(92,115,70,78,(255,180,30)); p.oval(108,135,42,45,(250,120,40),shade=False,line=0); return p.done()
def water_pot():
    p=Pen(220,240); p.oval(110,150,95,82,(190,100,55)); p.poly([(72,85),(148,85),(140,48),(80,48)],(175,88,48))
    p.oval(110,48,44,14,(200,110,60)); p.oval(110,48,30,8,(90,190,235),shade=False)
    p.line([(22,140),(60,152),(110,157),(160,152),(198,140)],(250,210,120),8); return p.done()
def basket():
    p=Pen(300,240)
    for x,y,c in ((95,110,(225,55,55)),(155,95,(255,180,35)),(210,112,(120,185,55))): p.oval(x,y,45,45,c)
    p.poly([(30,115),(270,115),(232,225),(68,225)],(200,140,70))
    for y in (145,175,205): p.line([(45,y),(255,y)],(140,90,40),5)
    for x in range(70,250,36): p.line([(x,118),(x+(150-x)*.18,222)],(140,90,40),4)
    p.oval(150,117,128,13,(215,160,85)); return p.done()
def net():
    p=Pen(380,260)
    for i in range(-6,13):
        for a,b in (((i*40,30),(i*40+200,240)),((i*40+200,30),(i*40,240))):
            p.line([a,b],(90,75,60),3)
    m=Image.new("L",p.im.size); ImageDraw.Draw(m).pieslice([15*K,20*K,365*K,460*K],180,360,fill=255)
    p.im.putalpha(ImageChops.multiply(p.im.getchannel("A"),m))
    p.line([(15+175*(1-math.cos(a)),240-220*math.sin(a)) for a in (i*math.pi/40 for i in range(41))],(120,80,45),10)
    return p.done()
def gift():
    p=Pen(220,220); p.poly([(30,85),(190,85),(190,212),(30,212)],(220,60,90)); p.poly([(18,62),(202,62),(202,95),(18,95)],(240,85,110))
    p.poly([(95,62),(125,62),(125,212),(95,212)],(255,215,70))
    p.oval(80,45,32,19,(255,215,70)); p.oval(140,45,32,19,(255,215,70)); p.oval(110,55,15,14,(255,190,40)); return p.done()

def necklace():
    p=Pen(220,170); gold=(255,200,40)
    pts=[(110-92*math.cos(a),22+105*math.sin(a)) for a in (i*math.pi/18 for i in range(19))]
    for x,y in pts: p.oval(x,y,12,12,gold,line=2)
    p.oval(110,134,27,29,gold); p.oval(110,134,14,16,(220,35,60))
    p.oval(104,127,5,6,(255,255,255),shade=False,line=0)
    for x,y in ((40,120),(180,95),(160,150),(62,45)):
        p.poly([(x,y-16),(x+4,y-4),(x+16,y),(x+4,y+4),(x,y+16),(x-4,y+4),(x-16,y),(x-4,y-4)],(255,255,220),shade=False,line=0)
    return p.done().resize((132,102),Image.LANCZOS)

THINGS={f.__name__:f for f in (necklace,egg,egg_cracked,egg_hatching,egg_broken,nest,nest_eggs,nest_cracked_egg,nest_hatching,
                               grain,worm,mango,water_pot,basket,net,gift)}
