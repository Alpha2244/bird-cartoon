"""How each bird is drawn, one layer per body part."""
import math
from PIL import Image, ImageDraw, ImageFont
import math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageChops
random.seed(4)
W,H,FPS,N=1280,720,24,240; S=2
OUT=(60,35,30,255)
def bez(a,b,c,e,m=24):
    return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*e[i] for i in (0,1)) for t in [k/m for k in range(m+1)]]
def shape(*s):
    p=[]
    for q in s: p+=bez(*q)
    return p
def sc(p): return [(x*S,y*S) for x,y in p]
def layer(w=W,h=H): return Image.new("RGBA",(w*S,h*S))
def fill(im,pts,col,dark=None,light=None,line=3,out=OUT):
    pts=sc(pts); m=Image.new("L",im.size); ImageDraw.Draw(m).polygon(pts,fill=255)
    bx=m.getbbox()
    if not bx: return
    mc=m.crop(bx); w,h=mc.size
    f=Image.new("RGBA",(w,h),col+(255,))
    for c2,dx,dy in ((dark,0.16,-0.2),(light,-0.22,0.24)):
        if not c2: continue
        sh=Image.new("L",(w,h)); sh.paste(mc,(int(w*dx),int(h*dy)))
        if c2 is dark: a=ImageChops.subtract(mc,sh).filter(ImageFilter.GaussianBlur(min(w,h)*.04+1))
        else: a=ImageChops.subtract(mc,sh).filter(ImageFilter.GaussianBlur(min(w,h)*.09+1)).point(lambda v:int(v*.8))
        f.paste(Image.new("RGBA",(w,h),c2+(255,)),(0,0),a)
    f.putalpha(mc); im.alpha_composite(f,bx[:2])
    if line: ImageDraw.Draw(im).line(pts+[pts[0]],fill=out,width=line*S,joint="curve")
def circ(cx,cy,rx,ry,n=60): return [(cx+rx*math.cos(2*math.pi*i/n),cy+ry*math.sin(2*math.pi*i/n)) for i in range(n)]
def leaf(cx,cy,r,a):
    c,s=math.cos(a),math.sin(a); R=lambda x,y:(cx+x*c-y*s,cy+x*s+y*c)
    return shape((R(-r,0),R(-r*.3,-r*.7),R(r*.5,-r*.5),R(r,0)),(R(r,0),R(r*.5,r*.5),R(-r*.3,r*.7),R(-r,0)))


S=3; N=500
def B(body,dk,lt,belly,wing,tail,beak="small",beakc=(250,165,35),bk=(1.0,1.0),head=(285,170,92,88),torso=(225,305,100,78),
      tailk="fan",crest=None,cc=(255,190,40),acc=(),iris=(95,55,30),lash=False,brow="soft",legc=(230,130,45),legl=45,neck=False,vc=(40,60,120),vd=(20,30,75),mc=(70,45,35)):
    LAYERS={}; im=None; D=None
    def use(n):
        nonlocal im,D
        if n not in LAYERS: LAYERS[n]=layer(N,N)
        im=LAYERS[n]; D=ImageDraw.Draw(im)
    hx,hy,hr,hry=head; tx,ty,rx,ry=torso
    foot=ty+ry+legl
    def line(p,w,c=OUT): D.line(sc(p),fill=c,width=int(w*S),joint="curve")
    def F(p,c,d=None,l=None,w=3.5): fill(im,p,c,d,l,int(round(w)))
    for x in (tx-28,tx+22):
        use("leg_far" if x<tx else "leg_near")
        for seg in ([(x,ty+ry-12),(x,foot)],[(x,foot),(x+28,foot+6)],[(x,foot),(x+18,foot+14)],[(x,foot),(x-20,foot+10)]):
            line(seg,9,legc+(255,))
    use("tail")
    ax,ay=tx-rx+22,ty+5
    if tailk=="fan":
        for a in (-24,0,24): F(shape(((ax,ay-12),(ax-50,ay-30+a),(ax-90,ay-22+a*1.8),(ax-108,ay-8+a*2)),((ax-108,ay-8+a*2),(ax-90,ay+18+a*1.6),(ax-40,ay+28+a),(ax+8,ay+16))),tail,None,lt)
    elif tailk=="long":
        for i,c in enumerate((tail,wing,cc)): F(shape(((ax+10,ay-15),(ax-60,ay-5+i*18),(ax-100,ay+50+i*20),(ax-125+i*22,ay+125+i*8)),((ax-125+i*22,ay+125+i*8),(ax-60,ay+90),(ax-10,ay+50),(ax+25,ay+15))),c,None,lt)
    elif tailk=="peacock":
        cx0,cy0=tx-35,ty-25
        for i in range(11):
            a=math.radians(158+i*(224/10)); L=200 if i%2==0 else 172
            ex,ey=cx0+L*math.cos(a),cy0+L*math.sin(a); nx,ny=-math.sin(a)*34,math.cos(a)*34
            F(shape(((cx0,cy0),(cx0+nx,cy0+ny),(ex+nx*1.3,ey+ny*1.3),(ex,ey)),((ex,ey),(ex-nx*1.3,ey-ny*1.3),(cx0-nx,cy0-ny),(cx0,cy0))),tail,(20,110,80),(120,220,150),2.5)
            px,py=cx0+(L-30)*math.cos(a),cy0+(L-30)*math.sin(a)
            for r,c in ((17,(235,190,50)),(12,(30,160,190)),(6,(35,40,120))): F(circ(px,py,r,r,24),c,w=0)
    elif tailk=="stub": F(shape(((ax,ay-20),(ax-40,ay-55),(ax-55,ay-30),(ax-45,ay-5)),((ax-45,ay-5),(ax-40,ay+15),(ax-15,ay+20),(ax+10,ay+15))),tail,dk,lt)
    use("body")
    if neck: F(shape(((hx-45,hy+30),(hx-55,ty-40),(tx,ty-50),(tx+10,ty-20)),((tx+10,ty-20),(tx+70,ty-20),(hx+45,ty-30),(hx+40,hy+40))),body,dk,lt)
    F(circ(tx,ty,rx,ry),body,dk,lt)
    F(circ(tx+rx*.2,ty+ry*.3,rx*.6,ry*.56),belly,w=0)
    use("crest")
    top=hy-hry
    if crest=="tuft":
        for x,a in ((-28,-.6),(0,0),(28,.6)): F(leaf(hx+x,top-8+abs(a)*14,30,a-1.57),cc,(215,125,20),None,3)
    elif crest=="curl":
        F(shape(((hx-20,top+10),(hx-45,top-55),(hx+35,top-70),(hx+40,top-35)),((hx+40,top-35),(hx+15,top-55),(hx-5,top-35),(hx+15,top+5))),cc,dk,lt)
    elif crest=="fan":
        for i in range(5):
            x=hx-50+i*25; y=top-50+abs(i-2)*10
            line([(hx+(i-2)*8,top+10),(x,y)],4); F(circ(x,y,11,11),cc,w=3)
    elif crest=="spikes":
        for i in range(5):
            x=hx-55+i*24; F(shape(((x,top+28),(x-30,top-20),(x-20,top-40-(i%2)*14),(x-12,top-48)),((x-12,top-48),(x+5,top-20),(x+25,top),(x+30,top+18))),cc,dk,lt,3)
    elif crest=="ears":
        for s in (-1,1): F(shape(((hx+s*20,top+12),(hx+s*55,top-10),(hx+s*78,top-35),(hx+s*88,top-30)),((hx+s*88,top-30),(hx+s*88,top+15),(hx+s*75,top+35),(hx+s*65,top+45))),body,dk,lt)
    use("head")
    F(circ(hx,hy,hr,hry),body,dk,lt)
    if "face" in acc:
        for dx in (-12,48): F(circ(hx+dx,hy-8,42,46),belly,w=0)
    if "whitehead" in acc: F(circ(hx+3,hy-3,hr-5,hry-5),(248,248,242),(205,212,225),None,0)
    if "blush" not in acc: F(circ(hx-8,hy+38,19,12),(245,125,140),w=0)
    use("vest")
    if "vest" in acc:
        for s,a,b in ((-1,-.78,-.12),(1,.28,.86)):
            F(shape(((tx+rx*a,ty-ry*.62),(tx+rx*(a+b)/2,ty-ry*.35),(tx+rx*b,ty-ry*.55),(tx+rx*b,ty-ry*.5)),((tx+rx*b,ty-ry*.5),(tx+rx*(b+.04),ty),(tx+rx*b,ty+ry*.5),(tx+rx*b*.9,ty+ry*.78)),((tx+rx*b*.9,ty+ry*.78),(tx+rx*(a+b)/2,ty+ry*.92),(tx+rx*a*.9,ty+ry*.72),(tx+rx*a,ty+ry*.5)),((tx+rx*a,ty+ry*.5),(tx+rx*(a-.05),ty),(tx+rx*a,ty-ry*.4),(tx+rx*a,ty-ry*.62))),vc,vd,None)
        for k in range(3): F(circ(tx+rx*.36,ty-ry*.1+k*ry*.27,6,6,14),(255,205,60),(190,130,20),None,2)
    # beak
    bx,by=hx+28,hy+26; u,v=bk
    P=lambda x,y:(bx+x*u,by+y*v)
    if beak=="small":
        use("beak_lower")
        F(shape((P(0,12),P(16,34),P(36,34),P(44,18)),(P(44,18),P(25,20),P(10,16),P(0,12))),(225,120,30))
        use("beak_upper")
        F(shape((P(-4,4),P(12,-18),P(46,-8),P(72,12)),(P(72,12),P(45,22),P(18,20),P(-4,4))),beakc,(215,115,25),(255,228,120))
    elif beak=="hook":
        use("beak_lower")
        F(shape((P(0,20),P(8,48),P(32,46),P(42,26)),(P(42,26),P(24,24),P(12,22),P(0,20))),(75,55,60))
        use("beak_upper")
        F(shape((P(-8,-6),P(30,-34),P(82,-10),P(62,46)),(P(62,46),P(56,14),P(30,18),P(-8,18))),beakc,(200,100,25),(255,235,140))
    elif beak=="duck":
        use("beak_lower")
        F(shape((P(-8,8),P(15,36),P(65,34),P(84,16)),(P(84,16),P(50,18),P(15,16),P(-8,8))),(230,115,25))
        use("beak_upper")
        F(shape((P(-10,0),P(15,-24),P(60,-4),P(92,8)),(P(92,8),P(82,24),P(30,20),P(-10,0))),beakc,(225,125,20),(255,225,110))
        for x in (44,56): F(circ(*P(x,2),3,3,10),(150,80,20),w=0)
    elif beak=="long":
        use("beak_lower")
        F(shape((P(-2,10),P(30,26),P(60,26),P(78,24)),(P(78,24),P(45,20),P(22,14),P(-2,10))),(75,55,60))
        use("beak_upper")
        F(shape((P(-4,-6),P(45,-10),P(90,10),P(125,42)),(P(125,42),P(75,24),P(35,20),P(-4,16))),beakc,(120,80,40),(245,200,120))
    elif beak=="owl":
        use("beak_lower")
        F(shape((P(-8,8),P(-4,34),P(12,36),P(14,10)),(P(14,10),P(6,8),P(0,8),P(-8,8))),(130,80,45))
        use("beak_upper")
        F(shape((P(-16,-14),P(10,-22),P(22,-6),P(2,34)),(P(2,34),P(-10,14),P(-18,0),P(-16,-14))),beakc,(200,110,20),(255,230,130))
    use("acc")
    if "turban" in acc:
        F(shape(((hx-88,top+42),(hx-95,top-45),(hx+85,top-60),(hx+90,top+36)),((hx+90,top+36),(hx+30,top+12),(hx-30,top+16),(hx-88,top+42))),(248,246,238),(196,200,215),None)
        for k in (0,1,2): line(bez((hx-80,top+30-k*13),(hx-30,top+4-k*15),(hx+30,top-k*15),(hx+80,top+24-k*13)),3,(170,170,190,255))
        F(shape(((hx-82,top+30),(hx-130,top+60),(hx-120,top+120),(hx-132,top+160)),((hx-132,top+160),(hx-95,top+125),(hx-90,top+80),(hx-62,top+42))),(248,246,238),(196,200,215))
    if "cap" in acc:
        F(shape(((hx-62,top+26),(hx-60,top-38),(hx+62,top-42),(hx+66,top+22)),((hx+66,top+22),(hx+20,top+8),(hx-20,top+10),(hx-62,top+26))),(245,240,225),(195,185,165))
        for x in range(-44,56,20): F(circ(hx+x,top-2,5,5,12),(190,60,50),w=0)
    if "scarf" in acc:
        F(shape(((hx+10,top-8),(hx-100,top-25),(hx-125,hy+60),(hx-105,hy+140)),((hx-105,hy+140),(hx-60,hy+100),(hx-35,hy+95),(hx-45,hy+45)),((hx-45,hy+45),(hx-80,hy-30),(hx-40,top+20),(hx+10,top-8))),cc,(130,30,90),(255,150,190))
        F(shape(((hx-70,top+15),(hx-35,top-30),(hx+55,top-30),(hx+82,top+30)),((hx+82,top+30),(hx+35,top-2),(hx-20,top-2),(hx-70,top+15))),cc,(130,30,90),(255,150,190))
    if "flower" in acc:
        for a in range(5): F(circ(hx-55+19*math.cos(a*1.257),top+18+19*math.sin(a*1.257),15,15),(255,105,150),(200,50,100),None,2.5)
        F(circ(hx-55,top+18,10,10),(255,205,50),w=2)
    if "glasses" in acc:
        for ex,ey,r in ((hx-10,hy-8,38),(hx+48,hy-10,32)):
            q=sc(circ(ex,ey,r,r)); D.line(q+[q[0]],fill=(120,75,35,255),width=6*S,joint="curve")
        line([(hx+24,hy-14),(hx+18,hy-14)],6,(120,75,35,255))
    if "necklace" in acc:
        for i in range(9):
            a=math.radians(30+i*15); F(circ(hx-8+78*math.cos(a),hy+14+82*math.sin(a),8,8,16),(255,205,55),(190,130,20),None,2)
    if "bow" in acc:
        for s in (-1,1): F(shape(((hx-15,hy+82),(hx-15+s*50,hy+50),(hx-15+s*58,hy+115),(hx-15,hy+90))),(215,40,55),(140,15,40),(255,120,120))
        F(circ(hx-15,hy+85,11,11),(215,40,55),(140,15,40))
    if "pakol" in acc:
        F(shape(((hx-70,top+30),(hx-80,top-18),(hx+78,top-24),(hx+74,top+24)),((hx+74,top+24),(hx+20,top+8),(hx-20,top+12),(hx-70,top+30))),(196,166,122),(140,112,76),(232,208,165))
        F(shape(((hx-82,top+30),(hx-90,top+8),(hx+88,top),(hx+86,top+22)),((hx+86,top+22),(hx+25,top+14),(hx-20,top+18),(hx-82,top+30))),(170,140,100),(120,95,62),(214,190,148))
    if "dupatta" in acc:
        F(shape(((hx+5,top-6),(hx-95,top-18),(hx-118,hy+55),(hx-108,hy+128)),((hx-108,hy+128),(hx-70,hy+100),(hx-48,hy+92),(hx-52,hy+45)),((hx-52,hy+45),(hx-78,hy-35),(hx-38,top+18),(hx+5,top-6))),(30,175,165),(15,110,120),(130,235,215))
        F(shape(((hx-68,top+18),(hx-30,top-24),(hx+50,top-24),(hx+80,top+28)),((hx+80,top+28),(hx+35,top),(hx-20,top),(hx-68,top+18))),(30,175,165),(15,110,120),(130,235,215))
        for px,py in ((-92,hy-hy+10),(-92,50),(-80,90),(-30,-92),(20,-94)):
            F(circ(hx+px,hy+py,6,6,14),(255,215,80),w=0)
    if "mustache" in acc:
        for s in (-1,1): F(shape(((bx+14,by+8),(bx+14+s*20,by-8),(bx+14+s*42,by+16),(bx+14+s*52,by-2)),((bx+14+s*52,by-2),(bx+14+s*50,by+30),(bx+14+s*18,by+28),(bx+14,by+8))),mc,w=2.5)
    use("wing_near")
    wx,wy=tx+2,ty-25; k=rx/100
    ang=globals().get('WA',0.0); px,py=wx+5*k,wy+5*k
    W_=lambda x,y:(px+(x-5)*k*math.cos(ang)-(y-5)*k*math.sin(ang),py+(x-5)*k*math.sin(ang)+(y-5)*k*math.cos(ang))
    F(shape((W_(20,-5),W_(-30,-30),W_(-100,-10),W_(-125,45)),(W_(-125,45),W_(-95,44),W_(-100,58),W_(-74,60)),(W_(-74,60),W_(-76,74),W_(-52,72),W_(-42,78)),(W_(-42,78),W_(15,86),W_(55,35),W_(20,-5))),wing,dk,lt)
    for q in (((0,8),(-35,10),(-70,25),(-100,42)),((8,30),(-20,38),(-45,48),(-66,58))):
        line(bez(*[W_(*p) for p in q]),3.5,dk+(255,))
    use("body_top")
    for row in range(3):
        for i in range(4-row%2):
            x=tx+rx*.08+i*rx*.19+(row%2)*rx*.09; y=ty+ry*.12+row*ry*.2
            line(bez((x-9,y),(x-5,y+11),(x+5,y+11),(x+9,y)),2.6,dk+(170,))
    use("wing_near")
    for i in range(5):
        a=W_(-22-i*17,8+i*9); b=W_(-42-i*17,30+i*8)
        line([a,((a[0]+b[0])/2-4,(a[1]+b[1])/2+2),b],3.2,lt+(230,))
    return {n:i.resize((N,N),Image.LANCZOS) for n,i in LAYERS.items()}

