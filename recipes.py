"""New places and objects are described as simple shapes in a JSON file, then drawn here.
Gemini writes these files. They are data only, never code."""
import glob, json, os, random, re
from PIL import Image, ImageDraw
import backgrounds, objects, places
HERE=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720
TINT={"day":None,"evening":(235,175,170),"night":(95,110,175),"dark":(140,95,130),"rain":(160,175,195)}
def colour(v,d=(150,150,150)):
    if isinstance(v,str) and re.fullmatch(r"#[0-9a-fA-F]{6}",v): return tuple(int(v[i:i+2],16) for i in (1,3,5))
    return d
def num(v,d=0,lo=-2000,hi=3000):
    try: return max(lo,min(hi,float(v)))
    except (TypeError,ValueError): return d
def shapes(im,items,r):
    d=ImageDraw.Draw(im)
    for s in (items or [])[:150]:
        if not isinstance(s,dict): continue
        t=s.get("type"); fill=colour(s.get("color")); line=colour(s.get("outline"),None)
        b=[num(v) for v in (s.get("box") or [])][:4]
        pts=[(num(p[0]),num(p[1])) for p in (s.get("points") or [])[:60] if isinstance(p,list) and len(p)==2]
        if len(b)==4: b=[min(b[0],b[2]),min(b[1],b[3]),max(b[0],b[2]),max(b[1],b[3])]
        if t in ("rect","ellipse") and len(b)==4:
            (d.rectangle if t=="rect" else d.ellipse)(b,fill=fill,outline=line,width=4)
        elif t=="polygon" and len(pts)>2: backgrounds.poly(d,pts,fill,line)
        elif t=="line" and len(pts)>1: d.line(pts,fill=fill,width=int(num(s.get("width"),5,1,60)),joint="curve")
        elif t=="tree": backgrounds.tree(d,num(s.get("x")),num(s.get("y")),num(s.get("size"),1,.2,3),r)
        elif t=="hill": backgrounds.hills(d,num(s.get("y"),450,100,700),num(s.get("height"),20,0,150),fill,num(s.get("phase"),1))
        elif t=="flowers": backgrounds.flowers(d,r,num(s.get("y"),520,300,700),120)
def make_place(spec,time,seed):
    top,bottom=(colour(c,(120,190,240)) for c in (list(spec.get("sky") or [])+["#5fafef","#d7f0ff"])[:2])
    im=backgrounds.grad(top,bottom)
    shapes(im,spec.get("shapes"),random.Random(seed))
    if TINT.get(time):
        from PIL import ImageChops
        a=ImageChops.multiply(im.convert("RGB"),Image.new("RGB",im.size,TINT[time])); im=a.convert("RGBA")
    return im
def make_object(spec):
    w=int(num(spec.get("width"),200,10,900)); h=int(num(spec.get("height"),200,10,700))
    im=Image.new("RGBA",(w,h)); shapes(im,spec.get("shapes"),random.Random(1)); return im
def slug(name): return re.sub(r"[^a-z0-9]+","_",str(name).lower()).strip("_")[:40]
def register():
    """add every recipe in assets/ to the lists the video engine uses"""
    for f in glob.glob(os.path.join(HERE,"assets","places","*.json")):
        spec=json.load(open(f)); n=os.path.basename(f)[:-5]
        backgrounds.PLACES.setdefault(n,lambda time,r,spec=spec:make_place(spec,time,r.randint(0,9999)))
    for f in glob.glob(os.path.join(HERE,"assets","objects","*.json")):
        spec=json.load(open(f)); n=os.path.basename(f)[:-5]
        objects.OBJECTS.setdefault(n,lambda spec=spec:make_object(spec))
def save(kind,items):
    """keep new recipes so later videos can use them again; never replaces an existing one"""
    known=backgrounds.PLACES if kind=="places" else objects.OBJECTS
    for spec in items or []:
        if not isinstance(spec,dict) or not spec.get("shapes"): continue
        n=slug(spec.get("name"))
        if n and n not in known:
            os.makedirs(os.path.join(HERE,"assets",kind),exist_ok=True)
            json.dump(spec,open(os.path.join(HERE,"assets",kind,n+".json"),"w"))
            print("new",kind[:-1],n)
    register()
register()
