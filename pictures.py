"""Ready-made picture backgrounds.
assets/packs/<pack>/<scene>/1.png,2.png...  layers, stacked in number order
assets/packs/<pack>/<scene>/*.webp|*.jpg    one place per picture
assets/images/*.jpg|png|webp                your own pictures: just upload, the file name is the place name"""
import glob, os, re
from PIL import Image
import backgrounds as B, places
HERE=os.path.dirname(os.path.abspath(__file__))
def fit(im):
    k=max(B.W/im.width,B.H/im.height); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    x,y=(im.width-B.W)//2,(im.height-B.H)//2; return im.crop((x,y,x+B.W,y+B.H))
def make(files,time,own_time):
    im=fit(Image.open(files[0]).convert("RGBA"))
    for f in files[1:]: im.alpha_composite(fit(Image.open(f).convert("RGBA")))
    return im if own_time else places.shade(im,time)   # don't darken a picture that is already night
def add(name,files):
    name=re.sub(r"[^a-z0-9]+","_",name.lower()).strip("_")
    own=any(w in name for w in ("night","dusk","alien"))
    B.PLACES.setdefault(name,lambda time,r,files=files,own=own:make(files,time,own))
EXT=(".png",".jpg",".jpeg",".webp")
for folder in sorted(glob.glob(os.path.join(HERE,"assets","packs","*","*",""))):
    found=sorted(f for f in glob.glob(folder+"*") if f.lower().endswith(EXT))
    layers=[f for f in found if os.path.splitext(os.path.basename(f))[0].isdigit()]
    if layers: add("art_"+os.path.basename(folder[:-1]),layers)
    for f in found:
        if f not in layers: add("art_"+os.path.splitext(os.path.basename(f))[0],[f])
for f in sorted(glob.glob(os.path.join(HERE,"assets","images","*"))):
    if f.lower().endswith(EXT): add(os.path.splitext(os.path.basename(f))[0],[f])
