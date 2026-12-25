"""Draws any background from a few words: place + time + mood."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1280,720
SKY={"day":((95,175,240),(215,240,255)),"evening":((110,80,170),(255,175,115)),"night":((8,14,45),(45,60,110)),
     "dark":((25,8,35),(150,40,40)),"rain":((80,95,120),(170,185,200))}
def grad(a,b,h=H):
    g=Image.new("RGB",(1,h))
    for y in range(h): g.putpixel((0,y),tuple(int(a[i]+(b[i]-a[i])*y/(h-1)) for i in range(3)))
    return g.resize((W,h)).convert("RGBA")
def glow(im,x,y,r,col,strength=1.0):
    m=Image.new("L",im.size); ImageDraw.Draw(m).ellipse([x-r,y-r,x+r,y+r],fill=int(255*strength))
    m=m.filter(ImageFilter.GaussianBlur(r*.55)); im.paste(Image.new("RGBA",im.size,col+(255,)),(0,0),m)
def poly(d,p,col,line=(55,35,30),w=4):
    d.polygon(p,fill=col)
    if line: d.line(p+[p[0]],fill=line,width=w,joint="curve")
def hills(d,base,amp,col,ph):
    d.polygon([(x,base+amp*math.sin(x/170+ph)+amp*.4*math.sin(x/60+ph*2)) for x in range(-20,W+40,20)]+[(W+40,H),(-20,H)],fill=col)
def tree(d,x,y,s,r,leaf=((52,128,52),(84,156,54),(120,178,60)),trunk=(130,84,50)):
    poly(d,[(x-14*s,y),(x-9*s,y-90*s),(x+9*s,y-90*s),(x+14*s,y)],trunk,None)
    for _ in range(38):
        a=r.random()*6.28; q=r.random()**.5; cx=x+70*s*q*math.cos(a); cy=y-135*s+55*s*q*math.sin(a); k=r.uniform(16,27)*s
        d.ellipse([cx-k,cy-k,cx+k,cy+k],fill=r.choice(leaf))
def flowers(d,r,y0,n=260):
    for i in range(n):
        x=r.uniform(0,W); y=r.uniform(y0,H); k=(y-y0)/(H-y0)*.8+.4
        for j in (-1,0,1): d.line([(x,y),(x+j*7*k,y-16*k)],fill=(75,135,50),width=2)
        if i%5==0:
            c=r.choice([(236,80,110),(255,200,40),(250,250,250),(170,110,220)]); d.ellipse([x-7*k,y-24*k,x+7*k,y-10*k],fill=c)
def outdoor(im,r,time):
    d=ImageDraw.Draw(im); hills(d,330,55,(125,160,200),1); hills(d,390,35,(95,148,130),3); hills(d,440,16,(130,184,80),5); return d

def meadow(time,r):
    im=grad(*SKY[time]); d=outdoor(im,r,time)
    for x in (90,210,1120): tree(d,x,500,r.uniform(.9,1.3),r)
    flowers(d,r,480); return im
def village(time,r):
    im=meadow(time,r); d=ImageDraw.Draw(im)
    for x,s in ((340,1.0),(600,.75),(880,.9)):
        y=500; poly(d,[(x-90*s,y),(x-90*s,y-110*s),(x+90*s,y-110*s),(x+90*s,y)],(205,145,90))
        poly(d,[(x-118*s,y-108*s),(x,y-210*s),(x+118*s,y-108*s)],(215,168,60))
        d.rounded_rectangle([x-25*s,y-70*s,x+25*s,y],int(18*s),fill=(100,58,35))
    return im
def forest(time,r):
    im=grad(*SKY[time]); d=outdoor(im,r,time)
    for i in range(30): tree(d,r.uniform(0,W),r.uniform(430,500),r.uniform(.8,1.6),r,((28,88,50),(45,110,55),(62,128,58)))
    flowers(d,r,500,160); return im
def home(time,r):
    im=grad((150,92,55),(196,134,80)); d=ImageDraw.Draw(im)
    for x in range(0,W,80): d.line([(x,0),(x,500)],fill=(120,72,42),width=4)
    for wx in (280,1000):  # round windows showing the sky
        sky=grad(*SKY[time]); m=Image.new("L",(W,H)); ImageDraw.Draw(m).ellipse([wx-95,100,wx+95,290],fill=255)
        im.paste(sky,(0,0),m); d.ellipse([wx-95,100,wx+95,290],outline=(95,55,30),width=16)
        d.line([(wx,100),(wx,290)],fill=(95,55,30),width=8); d.line([(wx-95,195),(wx+95,195)],fill=(95,55,30),width=8)
        for s in (-1,1): poly(d,[(wx+s*130,80),(wx+s*75,85),(wx+s*105,200),(wx+s*95,310),(wx+s*140,310)],(190,60,80))
    d.rectangle([0,480,W,H],fill=(178,118,70))
    for y in range(500,H,38): d.line([(0,y),(W,y)],fill=(140,88,52),width=3)
    d.rectangle([0,470,W,492],fill=(105,64,38))
    d.rectangle([560,230,730,246],fill=(105,64,38))
    for x,c in ((590,(190,80,50)),(645,(70,140,160)),(700,(210,160,60))): d.ellipse([x-24,184,x+24,232],fill=c,outline=(55,35,30),width=3)
    glow(im,640,40,260,(255,225,150),.35); return im
def sky(time,r):
    im=grad(*SKY[time])
    if time in ("day","evening"): glow(im,1080,130,120,(255,240,190))
    else: glow(im,1080,130,60,(230,235,255))
    d=ImageDraw.Draw(im); hills(d,650,28,(110,150,170),2); hills(d,690,18,(80,130,95),4); return im
def lair(time,r):
    im=grad((18,6,30),(110,30,35)); glow(im,1000,150,90,(255,90,60),.8); d=ImageDraw.Draw(im)
    d.ellipse([950,100,1050,200],fill=(255,170,130))
    hills(d,400,70,(45,20,45),1)
    for x,s in ((110,1.7),(1190,1.5)):
        col=(25,12,22); poly(d,[(x-30*s,620),(x-14*s,300),(x+14*s,300),(x+36*s,620)],col,None)
        for i in range(7):
            bx=x+r.uniform(-150,150); by=r.uniform(90,330)
            d.line([(x,330+i*15),((x+bx)/2,(by+330)/2-30),(bx,by)],fill=col,width=10,joint="curve")
    poly(d,[(380,520),(410,330),(520,235),(690,230),(800,330),(840,520)],(58,36,55),(20,8,20),6)
    poly(d,[(500,520),(515,390),(580,330),(660,335),(710,400),(725,520)],(12,4,14),None)
    d.rectangle([0,515,W,H],fill=(52,26,34))
    for i in range(70):
        x=r.uniform(0,W); y=r.uniform(540,H); k=r.uniform(5,18); d.ellipse([x-k,y-k*.5,x+k,y+k*.5],fill=(75,42,50))
    glow(im,610,470,90,(255,80,40),.45); return im
PLACES={"home":home,"meadow":meadow,"village":village,"forest":forest,"sky":sky,"lair":lair}
def make(place,time="day",seed=1):
    return PLACES[place](time,random.Random(seed))
