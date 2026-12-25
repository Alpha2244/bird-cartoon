"""More places. Each one uses `seed`, so the same place looks a little different every scene."""
from PIL import Image, ImageDraw, ImageChops
import backgrounds as B
W,H=B.W,B.H
TINT={"evening":(240,185,170),"night":(90,105,170),"dark":(140,90,125),"rain":(160,175,195)}
def shade(im,time):
    if time not in TINT: return im
    return ImageChops.multiply(im.convert("RGB"),Image.new("RGB",im.size,TINT[time])).convert("RGBA")
def base(r,ground=(130,184,80),far=True):
    im=B.grad(*B.SKY["day"]); d=ImageDraw.Draw(im)
    for _ in range(4):
        x=r.uniform(60,1200); y=r.uniform(50,220); k=r.uniform(.6,1.2)
        for ox,oy,q in ((0,8,30),(38,-10,44),(82,8,30)): d.ellipse([x+(ox-q)*k,y+(oy-q)*k,x+(ox+q)*k,y+(oy+q)*k],fill=(255,255,255))
    if far: B.hills(d,340,55,(125,160,200),r.random()*6); B.hills(d,410,30,(95,148,130),r.random()*6)
    B.hills(d,460,12,ground,r.random()*6); return im,d
def box(d,b,c,o=(55,35,30)): d.rectangle(b,fill=c,outline=o,width=4)
def river(r):
    im,d=base(r)
    for x in (r.uniform(40,200),r.uniform(1080,1220)): B.tree(d,x,490,1.2,r)
    d.rectangle([0,488,W,565],fill=(72,158,214))
    for _ in range(40):
        x=r.uniform(0,W); y=r.uniform(498,555); d.line([(x,y),(x+r.uniform(20,60),y)],fill=(190,228,250),width=3)
    d.rectangle([0,562,W,H],fill=(140,190,84)); B.flowers(d,r,590,130); return im
def mountain(r):
    im,d=base(r,far=False)
    for x,h,w in ((240,330,330),(720,390,420),(1150,280,300)):
        x+=r.uniform(-60,60)
        B.poly(d,[(x-w,480),(x,480-h),(x+w,480)],(118,128,160),None)
        B.poly(d,[(x-w*.28,480-h*.72),(x,480-h),(x+w*.28,480-h*.72),(x+w*.1,480-h*.76),(x,480-h*.68),(x-w*.12,480-h*.77)],(245,248,255),None)
    B.hills(d,470,18,(128,176,84),2); B.flowers(d,r,520,100); return im
def farm(r):
    im,d=base(r)
    B.poly(d,[(850,480),(850,330),(940,270),(1030,330),(1030,480)],(190,70,55)); box(d,[905,390,975,480],(100,55,35))
    for i in range(8):
        y=480+i*i*4.5; d.polygon([(0,y),(W,y),(W,y+4+i*4),(0,y+4+i*4)],fill=(150,112,62))
    for x in range(20,520,70): box(d,[x,420,x+16,500],(168,112,66))
    d.line([(20,445),(496,445)],fill=(150,98,58),width=10); B.tree(d,r.uniform(1140,1220),500,1.3,r)
    for _ in range(90):
        x=r.uniform(0,W); y=r.uniform(560,700); d.line([(x,y),(x+r.uniform(-8,8),y-28)],fill=(225,185,60),width=4); d.ellipse([x-5,y-40,x+5,y-22],fill=(240,200,70))
    return im
def market(r):
    im,d=base(r,(196,166,122))
    for i,x in enumerate((60,370,680,990)):
        c=[(200,60,60),(50,130,190),(225,150,40),(80,150,80)][(i+r.randint(0,3))%4]
        for px in (x+10,x+220): box(d,[px,300,px+14,500],(130,84,50))
        for k in range(6): B.poly(d,[(x+k*40,250),(x+(k+1)*40,250),(x+(k+1)*40+8,320),(x+k*40-8,320)],c if k%2 else (245,240,225))
        box(d,[x,430,x+240,505],(168,112,66))
        fruit=r.choice([(220,40,50),(240,150,30),(130,180,50),(250,205,60)])
        for k in range(14): d.ellipse([x+14+(k%7)*30,398+(k//7)*14,x+44+(k%7)*30,428+(k//7)*14],fill=fruit,outline=(55,35,30),width=2)
    return im
def garden(r):
    im,d=base(r)
    for x in range(0,W,46): B.poly(d,[(x+6,505),(x+6,400),(x+22,380),(x+38,400),(x+38,505)],(240,232,214))
    d.line([(0,440),(W,440)],fill=(205,192,168),width=12)
    for x in (r.uniform(60,220),r.uniform(1060,1220)): B.tree(d,x,500,1.2,r)
    for _ in range(70):
        x=r.uniform(0,W); y=r.uniform(480,540); c=r.choice([(236,80,110),(255,200,40),(170,110,220),(250,120,40)])
        d.line([(x,y),(x,y+34)],fill=(60,130,50),width=4)
        for ox,oy in ((-8,0),(8,0),(0,-8),(0,8)): d.ellipse([x+ox-8,y+oy-8,x+ox+8,y+oy+8],fill=c)
        d.ellipse([x-5,y-5,x+5,y+5],fill=(255,230,120))
    B.flowers(d,r,590,120); return im
def school(r):
    im,d=base(r)
    box(d,[360,250,920,500],(230,176,106)); B.poly(d,[(325,255),(640,120),(955,255)],(192,80,60))
    box(d,[595,380,685,500],(100,58,35))
    for x in (400,490,720,810): box(d,[x,300,x+70,370],(143,208,238)); d.line([(x+35,300),(x+35,370)],fill=(55,35,30),width=4)
    d.line([(1010,200),(1010,500)],fill=(90,90,100),width=8); B.poly(d,[(1014,205),(1100,228),(1014,255)],(60,140,80))
    B.tree(d,r.uniform(100,230),505,1.4,r); B.flowers(d,r,550,120); return im
def desert(r):
    im,d=base(r,(232,189,112),far=False); B.glow(im,1090,120,90,(255,225,100)); d=ImageDraw.Draw(im)
    B.hills(d,400,60,(217,168,96),r.random()*6); B.hills(d,480,30,(232,189,112),r.random()*6); B.hills(d,560,12,(240,204,133),r.random()*6)
    for x in (r.uniform(60,300),r.uniform(950,1200)):
        for b in ([x-18,360,x+18,520],[x-60,400,x-30,460],[x-60,440,x,465],[x+30,380,x+60,440],[x,420,x+60,445]): d.rounded_rectangle(b,14,fill=(70,140,80))
    return im
def snow(r):
    im,d=base(r,(238,244,252),far=False); B.hills(d,380,55,(200,214,236),r.random()*6); B.hills(d,470,20,(238,244,252),r.random()*6)
    for x in (90,230,1060,1190):
        for k in range(3): B.poly(d,[(x-90+k*18,470-k*70),(x,340-k*70),(x+90-k*18,470-k*70)],(60,120,100),None)
    for _ in range(220):
        x=r.uniform(0,W); y=r.uniform(0,H); q=r.uniform(2,4); d.ellipse([x-q,y-q,x+q,y+q],fill=(255,255,255))
    return im
def waterfall(r):
    im,d=base(r)
    B.poly(d,[(420,500),(470,170),(600,140),(700,150),(820,190),(880,500)],(110,100,108),None)
    d.polygon([(590,150),(690,155),(730,500),(550,500)],fill=(140,200,240))
    for _ in range(60):
        x=r.uniform(565,715); y=r.uniform(170,470); d.line([(x,y),(x,y+r.uniform(20,50))],fill=(235,248,255),width=4)
    d.ellipse([440,465,840,560],fill=(84,172,215))
    for _ in range(30):
        x=r.uniform(530,750); y=r.uniform(470,505); d.ellipse([x-18,y-12,x+18,y+12],fill=(235,248,255))
    for x in (110,290,1000,1180): B.tree(d,x+r.uniform(-30,30),500,r.uniform(1,1.4),r)
    B.flowers(d,r,570,120); return im
def orchard(r):
    im,d=base(r)
    for x in (110,370,900,1170):
        x+=r.uniform(-30,30); B.tree(d,x,505,1.7,r)
        for _ in range(12):
            a=x+r.uniform(-90,90); b=505-r.uniform(180,290); d.ellipse([a-10,b-10,a+10,b+10],fill=(220,45,50),outline=(55,35,30),width=2)
    B.flowers(d,r,540,180); return im
def treetop(r):
    """birds stand on a big branch high up in a tree"""
    im=B.grad(*B.SKY["day"]); d=ImageDraw.Draw(im); B.hills(d,660,30,(120,165,190),r.random()*6); B.hills(d,695,18,(80,135,100),r.random()*6)
    B.poly(d,[(1130,H),(1160,0),(1280,0),(1280,H)],(130,84,50))
    B.poly(d,[(0,600),(1180,585),(1180,680),(600,672),(0,640)],(150,100,60))
    for x in range(60,1140,110): d.line([(x,625),(x+55,628)],fill=(105,68,40),width=5)
    for _ in range(170):
        x,y=r.choice([(1180,60),(60,40),(1190,360)]); x+=r.uniform(-150,150); y+=r.uniform(-90,90); k=r.uniform(20,36)
        d.ellipse([x-k,y-k*.6,x+k,y+k*.6],fill=r.choice([(52,128,52),(84,156,54),(120,178,60)]))
    return im
for f in (river,mountain,farm,market,garden,school,desert,snow,waterfall,orchard,treetop):
    B.PLACES[f.__name__]=lambda time,r,f=f:shade(f(r),time)
