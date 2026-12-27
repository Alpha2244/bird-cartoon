"""story.json -> video.   python engine.py story.json out.mp4"""
import json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageChops
import backgrounds, objects, rig, places, pictures, recipes, layout, creatures, speech, overlays
from camera import Camera
W,H,FPS=1280,720,24
birds={}; sized={}
ALIAS={"idle":"stand","eat":"peck","shout":"talk","laugh":"talk"}
def bird(who):
    if who not in birds: birds[who]=rig.FAMILY[who]()
    return birds[who]
def picture(who,act,time,size,flip,mouth=None,blink=False):
    animal=who in creatures.KINDS
    if animal:
        n=round(time*24); im=creatures.frame(who,act,n,mouth); floor=creatures.FLOOR; key=(who,act,n,mouth,int(size),flip)
    else:
        b=bird(who); im,floor=rig.frame(b,act,time,mouth,blink); key=(who,id(im),int(size),flip)
    if len(sized)>150: sized.clear()
    if key not in sized:
        if animal: k=size/(creatures.FLOOR-creatures.top(who))
        else:
            hy,hry=b["head"][1],b["head"][3]; ty,ry=b["torso"][1],b["torso"][3]
            k=size/((ty+ry+b["legl"])-(hy-hry))
        out=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        sized[key]=(out.transpose(Image.FLIP_LEFT_RIGHT) if flip else out, floor*k)
    return sized[key]
def bird_width(who,size):
    box=picture(who,"stand",0,size,False)[0].getbbox()
    return (box[2]-box[0])*.95
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def where(keys,t):
    """keys: [[time,x,y], ...]  x,y = feet"""
    if t<=keys[0][0]: return keys[0][1],keys[0][2],False
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            u=ease((t-a[0])/(b[0]-a[0])); return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u,(a[1],a[2])!=(b[1],b[2])
    return keys[-1][1],keys[-1][2],False
def draw_actor(fr,a,t,n,talk=None):
    if t<a.get("from",0) or t>a.get("until",1e9): return
    x,y,moving=where(a["path"],t); name=a.get("action","stand"); h=a["size"]; mouth=None
    if talk is not None: name,mouth=talk.now(a,name,t)
    parts=[ALIAS.get(p,p) for p in name.split("+")]
    travels=len({(k[1],k[2]) for k in a["path"]})>1
    near=any((where(a["path"],t+d)[0],where(a["path"],t+d)[1])!=(x,y) for d in (-.12,.12))
    if not near: parts=[p for p in parts if not (p=="walk" or (p=="hop" and travels))] or ["stand"]
    act="+".join(parts)
    time=t-a.get("from",0)+(n*.13 if all(rig.A[p]["loop"] for p in parts) or a["who"] in creatures.KINDS else 0)
    if talk is not None and talk.progress is not None and len(parts)==1 and a["who"] not in creatures.KINDS:
        time=talk.progress*rig.A[act]["seconds"]
    if not travels and "hop" in parts and t>1.2: act="+".join(p for p in parts if p!="hop") or "stand"; parts=act.split("+")
    blink=a["who"] not in creatures.KINDS and rig.blinks(act,time,a["who"])
    im,floor=picture(a["who"],act,time,h,a.get("flip",False),mouth,blink)
    if name=="laugh": y-=abs(math.sin(t*11))*18
    if "fly" not in parts and not a.get("air"):
        sh=Image.new("RGBA",fr.size); ImageDraw.Draw(sh).ellipse([x-h*.32,y-h*.05,x+h*.32,y+h*.05],fill=(0,0,0,55)); fr.alpha_composite(sh)
    fr.alpha_composite(im,(int(x-im.width/2),int(y-floor)))
def snowy(bg):
    """white ground and trees, colder sky"""
    rgb=bg.convert("RGB"); r,g,b=rgb.split()
    green=ImageChops.subtract(g,ImageChops.lighter(r,b)).point(lambda v:min(235,v*9))
    gray=rgb.convert("L").point(lambda v:min(255,int(150+v*.6)))
    white=Image.merge("RGB",(gray,gray,gray.point(lambda v:min(255,v+12))))
    rgb=Image.composite(white,rgb,green)
    rgb=Image.blend(rgb,ImageChops.multiply(rgb,Image.new("RGB",rgb.size,(195,210,240))),.45)
    return rgb.convert("RGBA")
def render(story,out):
    talks=[speech.Talk(sc) for sc in story["scenes"]]   # also makes scenes long enough for the lines
    final,out=out,out+".silent.mp4"
    ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for si,sc in enumerate(story["scenes"]):
        sc=layout.arrange(sc,bird_width); talk=talks[si] if talks[si].lines else None
        bg=backgrounds.make(sc["place"],sc.get("time","day"),sc.get("seed",si+1))
        props=[(objects.OBJECTS[o["name"]](),o) for o in sc.get("objects",[])]
        if sc.get("snow"): bg=snowy(bg)
        frames=int(sc["seconds"]*FPS)
        cam=Camera(sc,where,talk)
        for f in range(frames):
            t=f/FPS
            if sc.get("scroll"):  # moving background for flying
                tile=Image.new("RGBA",(W*2,H)); tile.paste(bg,(0,0)); tile.paste(bg.transpose(Image.FLIP_LEFT_RIGHT),(W,0))
                off=int(t*sc["scroll"])%(W*2); fr=Image.new("RGBA",(W,H))
                fr.paste(tile,(-off,0)); fr.paste(tile,(W*2-off,0))
                d=ImageDraw.Draw(fr,"RGBA"); r=random.Random(9)
                for i in range(9):
                    cx=(r.uniform(0,1700)-t*sc["scroll"]*r.uniform(1.2,2.6))%1700-200; cy=r.uniform(30,520); k=r.uniform(.5,1.2)
                    for ox,oy,q in ((0,10,32),(38,-8,46),(84,10,32)):
                        d.ellipse([cx+(ox-q)*k,cy+(oy-q)*k,cx+(ox+q)*k,cy+(oy+q)*k],fill=(255,255,255,215))
            else: fr=bg.copy()
            actors=sc.get("actors",[])
            def put(layer):
                for im,o in props:
                    if o.get("hold"):
                        a=next((a for a in actors if a["who"]==o["hold"] and a.get("from",0)<=t<=a.get("until",1e9)),None)
                        if not a: continue
                        hx,hy,_=where(a["path"],t); side=-1 if a.get("flip") else 1
                        o=dict(o,x=hx+side*a["size"]*.3,y=hy-a["size"]*.05)
                        im=im.resize((int(a["size"]*.4),int(a["size"]*.4*im.height/im.width)),Image.LANCZOS)
                    if o.get("layer","back")!=layer or not o.get("from",0)<=t<o.get("until",1e9): continue
                    if o.get("wobble"):   # shaking egg
                        w=Image.new("RGBA",(im.width+80,im.height+40)); w.paste(im,(40,40))
                        w=w.rotate(9*math.sin(t*22)*(1 if int(t*2.5)%2==0 else .15),resample=Image.BICUBIC,center=(w.width/2,w.height))
                        fr.alpha_composite(w,(int(o["x"]-w.width/2),int(o["y"]-w.height)))
                    else: fr.alpha_composite(im,(int(o["x"]-im.width/2),int(o["y"]-im.height)))
            put("back")
            for n,a in enumerate(actors):
                if not a.get("front"): draw_actor(fr,a,t,n,talk)
            put("front")
            for n,a in enumerate(actors):
                if a.get("front"): draw_actor(fr,a,t,n,talk)
            put("held")
            img=fr.convert("RGB")
            if sc.get("rain"): img=overlays.rain(img,t)
            if sc.get("overlay"): img=overlays.draw(img,sc,t)
            if sc.get("snow"):
                d=ImageDraw.Draw(img,"RGBA"); r=random.Random(5)
                for i in range(170):
                    k=r.uniform(.4,1.0); px=(r.uniform(0,W)+math.sin(t*1.3+i)*25*k)%W; py=(r.uniform(0,H)+t*90*k)%H
                    d.ellipse([px-4*k,py-4*k,px+4*k,py+4*k],fill=(255,255,255,int(210*k)))
            dk=sc.get("darken_at")
            if dk is not None and t>dk:
                k=ease((t-dk)/1.0)
                img=Image.blend(img,ImageChops.multiply(img,Image.new("RGB",img.size,(120,95,170))),k)
                # keep characters bright above the dark
                top=Image.new("RGBA",(W,H))
                for n,a in enumerate(actors): draw_actor(top,a,t,n,talk)
                img.paste(top,(0,0),top.getchannel("A").point(lambda v:int(v*.75)))
            img=cam.apply(img,t,1/FPS)
            fade=min(1,t/.3,(sc["seconds"]-t)/.3)
            if fade<1: img=ImageEnhance.Brightness(img).enhance(max(0,fade))
            ff.stdin.write(img.tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit("ffmpeg failed")
    speech.add_sound(out,final,story["scenes"],talks)
if __name__=="__main__":
    render(json.load(open(sys.argv[1])),sys.argv[2])
