"""Objects the script can ask for. Each returns a transparent picture; add new ones once, reuse forever."""
import math
from PIL import Image, ImageDraw
L=(55,35,30,255)
def _new(w,h):
    im=Image.new("RGBA",(w,h)); return im,ImageDraw.Draw(im)
def food_mat():
    im,d=_new(520,150)
    d.ellipse([5,40,515,145],fill=(170,45,60),outline=L,width=4); d.ellipse([35,55,485,132],outline=(245,195,80),width=6)
    for x,c in ((130,(245,230,200)),(260,(245,230,200)),(390,(245,230,200))):
        d.ellipse([x-55,62,x+55,108],fill=c,outline=L,width=3)
    d.ellipse([88,55,172,92],fill=(225,170,90),outline=L,width=3)
    for i in range(12): d.ellipse([230+i*5,66+(i%3)*8,244+i*5,80+(i%3)*8],fill=(250,205,60),outline=L)
    for i,c in enumerate([(220,40,50),(240,150,30),(120,180,50)]): d.ellipse([355+i*25,55,390+i*25,90],fill=c,outline=L,width=3)
    return im
def cage_back():
    im,d=_new(360,420)
    d.ellipse([30,340,330,400],fill=(70,62,70),outline=L,width=4)
    for x in range(70,300,45): d.line([(x,110),(x,370)],fill=(105,100,112),width=7)
    return im
def cage_front():
    im,d=_new(360,420)
    d.arc([30,30,330,250],180,360,fill=(190,185,200),width=12)
    for x in (30,90,150,210,270,330):
        top=140-int(110*math.sqrt(max(0,1-((x-180)/150)**2)))
        d.line([(x,top),(x,372)],fill=(190,185,200),width=10); d.line([(x+3,top),(x+3,372)],fill=(120,115,130),width=3)
    d.arc([30,340,330,400],0,180,fill=(190,185,200),width=16)
    d.line([(30,200),(330,200)],fill=(150,145,160),width=8)
    d.ellipse([160,5,200,45],outline=(190,185,200),width=9)
    return im
def lantern():
    im,d=_new(90,150)
    d.line([(45,0),(45,35)],fill=L,width=4); d.rounded_rectangle([15,35,75,125],16,fill=(255,200,80),outline=L,width=5)
    d.rectangle([20,28,70,42],fill=L); d.rectangle([20,120,70,134],fill=L); return im
OBJECTS={"food_mat":food_mat,"cage_back":cage_back,"cage_front":cage_front,"lantern":lantern}

from things import THINGS
OBJECTS.update(THINGS)

# ready-made cut-out pictures: assets/things/<name>.png
import glob, os
for _f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"assets","things","*.png"))):
    OBJECTS.setdefault(os.path.splitext(os.path.basename(_f))[0],lambda f=_f:Image.open(f).convert("RGBA"))
