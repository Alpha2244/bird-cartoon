"""Virtual camera. In a story scene write:
  "camera": {"shot":"push_in"}                       slow zoom in (default)
  "camera": {"shot":"pull_out"}                      starts close, shows the whole place
  "camera": {"shot":"pan_right"}  or "pan_left"      slides across the scene
  "camera": {"shot":"close_up","who":"meena"}        near one bird
  "camera": {"shot":"follow","who":"badmash"}        camera follows a moving bird
  "camera": {"shot":"still"}
  "camera": {"keys":[[0,640,360,1.0],[2,930,520,1.7]]}   your own [time, x, y, zoom]
and add  "shake":[[time,strength]]  (strength 0..1) for a hit, shout or surprise."""
import math, random
from PIL import Image
W,H=1280,720
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def noise(t,seed):
    """smooth random number -1..1"""
    i=math.floor(t); u=ease(t-i)
    a,b=(random.Random(seed*100003+k).uniform(-1,1) for k in (i,i+1))
    return a+(b-a)*u
class Camera:
    def __init__(self,scene,where):
        self.c=scene.get("camera",{"shot":"push_in"}); self.scene=scene; self.where=where
        self.seconds=scene["seconds"]; self.pos=None
    def target(self,who,t):
        for a in self.scene.get("actors",[]):
            if a["who"]==who and a.get("from",0)<=t<=a.get("until",1e9):
                x,y,_=self.where(a["path"],t); return x,y-a["size"]*.5
        return self.pos[:2] if self.pos else (W/2,H/2)
    def wanted(self,t):
        c=self.c; u=ease(t/self.seconds)
        if "keys" in c:
            k=c["keys"]
            if t<=k[0][0]: return tuple(k[0][1:])
            for a,b in zip(k,k[1:]):
                if a[0]<=t<=b[0]:
                    e=ease((t-a[0])/(b[0]-a[0])); return tuple(a[i]+(b[i]-a[i])*e for i in (1,2,3))
            return tuple(k[-1][1:])
        s=c.get("shot","push_in")
        if s=="still": return W/2,H/2,1.0
        if s=="push_in": return W/2,H*.57,1+.14*u
        if s=="pull_out": x,y=self.target(c["who"],t) if "who" in c else (W/2,H*.62); return x+(W/2-x)*u,y+(H/2-y)*u,1.6-.6*u
        if s in ("pan_right","pan_left"):
            v=u if s=="pan_right" else 1-u; return W*.43+W*.14*v,H*.58,1.18
        if s=="close_up": x,y=self.target(c["who"],t); return x,y,c.get("zoom",1.3)+.08*u
        if s=="follow": x,y=self.target(c["who"],t); return x,y,c.get("zoom",1.4)
        raise ValueError("unknown camera shot "+s)
    def apply(self,img,t,dt):
        x,y,z=self.wanted(t); z=max(1.0,min(1.8,z))
        if self.c.get("shot")=="follow" and self.pos:   # lag a little behind, like a real camera
            k=1-math.exp(-5*dt); x=self.pos[0]+(x-self.pos[0])*k; y=self.pos[1]+(y-self.pos[1])*k
        self.pos=(x,y,z)
        trauma=0
        for st,power in self.scene.get("shake",[]):
            if t>=st: trauma=max(trauma,power-(t-st)*1.4)
        s=max(0,trauma)**2
        if s:
            z=max(z,1+.09*s)   # zoom a bit so no empty edge shows
            x+=38*s*noise(t*18,1); y+=28*s*noise(t*18,2)
        cw,ch=W/z,H/z
        x=max(cw/2,min(W-cw/2,x)); y=max(ch/2,min(H-ch/2,y))   # never leave the picture
        out=img.resize((W,H),Image.BICUBIC,box=(x-cw/2,y-ch/2,x+cw/2,y+ch/2))
        roll=2.2*s*noise(t*14,3)
        if abs(roll)>.05:
            big=out.resize((int(W*1.06),int(H*1.06)),Image.BICUBIC).rotate(roll,resample=Image.BICUBIC)
            l,u2=(big.width-W)//2,(big.height-H)//2; out=big.crop((l,u2,l+W,u2+H))
        return out
