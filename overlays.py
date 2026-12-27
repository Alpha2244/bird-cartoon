"""Rain, and the title / like-and-subscribe cards."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageChops
def rain(img,t):
    img=ImageChops.multiply(img,Image.new("RGB",img.size,(150,160,185))); d=ImageDraw.Draw(img,"RGBA"); r=random.Random(9)
    for i in range(380):
        x=(r.uniform(0,1400)-t*260)%1400-60; y=(r.uniform(0,780)+t*900*r.uniform(.8,1.2))%780-40
        d.line([(x,y),(x-9,y+30)],fill=(215,230,255,120),width=2)
    if (t%6.5) in () or 1.45<(t%6.5)<1.55: img=Image.blend(img,Image.new("RGB",img.size,(255,255,255)),.55)
    return img
def font(size):
    try: return ImageFont.truetype("DejaVuSans-Bold.ttf",size)
    except OSError: return ImageFont.load_default(size=size)
def draw(img,sc,t):
    d=ImageDraw.Draw(img,"RGBA"); W,H=img.size
    pop=min(1,t/.6); pulse=1+.04*math.sin(t*5)
    if sc.get("text"):
        d.text((W/2,120),sc["text"],font=font(int(110*pop)+1),anchor="mm",fill=(255,220,60),stroke_width=8,stroke_fill=(90,30,20))
    if sc["overlay"]=="like" or t>1.2:
        w,h=330*pulse,86*pulse; x,y=W/2+40,H-85
        d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],22,fill=(220,30,35),outline=(255,255,255),width=4)
        d.text((x,y),"SUBSCRIBE",font=font(int(42*pulse)),anchor="mm",fill=(255,255,255))
        bx=x-w/2-70; a=math.sin(t*14)*8 if (t%2)<.8 else 0   # ringing bell
        d.pieslice([bx-30+a,y-40,bx+30+a,y+25],180,360,fill=(255,205,40))
        d.rectangle([bx-30+a,y-8,bx+30+a,y+20],fill=(255,205,40)); d.rounded_rectangle([bx-40+a,y+16,bx+40+a,y+28],6,fill=(255,205,40))
        d.ellipse([bx-9-a,y+28,bx+9-a,y+44],fill=(255,205,40))
    if sc["overlay"]=="like":   # thumb up
        x,y=W/2-360,H-85; k=pulse
        d.ellipse([x-55*k,y-55*k,x+55*k,y+55*k],fill=(40,120,230),outline=(255,255,255),width=4)
        d.rounded_rectangle([x-30*k,y-5*k,x-14*k,y+30*k],4,fill=(255,255,255))
        d.polygon([(x-9*k,y-4*k),(x+6*k,y-34*k),(x+17*k,y-30*k),(x+13*k,y-6*k),(x+34*k,y-5*k),(x+26*k,y+30*k),(x-9*k,y+30*k)],fill=(255,255,255))
    return img
