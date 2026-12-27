"""Music, background sounds and small effects, all made by code (no downloads, no copyright problems)."""
import numpy as np
R=24000
def t_(sec): return np.arange(int(sec*R))/R
def note(f,sec,decay=3.0):
    t=t_(sec); w=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t)
    return w*np.exp(-decay*t)*np.minimum(1,t/.012)
def add(track,snd,at,vol):
    i=int(at*R)
    if 0<=i<len(track): n=min(len(snd),len(track)-i); track[i:i+n]+=snd[:n]*vol
SCALE=[261.6,293.7,329.6,392.0,440.0,523.3,587.3,659.3]
TUNES={"happy":([0,2,3,4,3,2,1,2, 3,5,4,3,2,3,1,0],.32),"sad":([4,3,2,1,2,1,0,0, 3,2,1,0,1,2,1,0],.62),
       "tense":([0,0,1,0,0,0,2,1],.42),"intro":([0,3,5,3,4,5,7,5, 6,5,3,4,5,3,2,3],.22)}
def music(mood,sec,rng):
    notes,beat=TUNES.get(mood,TUNES["happy"]); out=np.zeros(int(sec*R))
    low=.5 if mood in ("sad","tense") else 1
    for i in range(int(sec/beat)+1):
        add(out,note(SCALE[notes[i%len(notes)]]*low,beat*2.2,2.6),i*beat,.5)
        if i%4==0: add(out,note(SCALE[(0,3,4,3)[(i//4)%4]]*low/2,beat*4,1.2),i*beat,.55)
    return out
def noise(n,smooth,rng):
    x=rng.standard_normal(n+smooth); c=np.cumsum(x); return (c[smooth:]-c[:-smooth])/np.sqrt(smooth)
def wind(sec,rng):
    n=int(sec*R); t=np.arange(n)/R
    return noise(n,60,rng)*(.55+.45*np.sin(2*np.pi*t/5.3))
def rain(sec,rng):
    n=int(sec*R); out=noise(n,3,rng)*.6
    for at in np.arange(1.5,sec,6.5):   # thunder
        th=noise(int(2.2*R),180,rng)*np.exp(-1.8*t_(2.2))*np.minimum(1,t_(2.2)/.05); add(out,th,at,4.0)
    return out
def chirps(sec,rng):
    out=np.zeros(int(sec*R)); at=.5
    while at<sec:
        f=rng.uniform(2200,3600)
        for k in range(int(rng.integers(2,5))):
            t=t_(.09); add(out,np.sin(2*np.pi*(f*t+4000*t*t))*np.sin(np.pi*t/.09),at+k*.13,1.0)
        at+=rng.uniform(1.8,4.5)
    return out
def sparkle():
    out=np.zeros(int(1.2*R))
    for i,f in enumerate((1046,1318,1568,2093,2637)): add(out,note(f,.7,5),i*.09,.5)
    return out
def pop(): 
    t=t_(.16); return np.sin(2*np.pi*(300*t+1500*t*t))*np.sin(np.pi*t/.16)
def background(scenes,lengths):
    """one long track for the whole video; lengths = seconds of each scene"""
    rng=np.random.default_rng(3); total=sum(lengths); out=np.zeros(int(total*R)+R)
    # music runs on across scenes that share a mood
    at=0; i=0
    while i<len(scenes):
        mood=scenes[i].get("mood","happy"); j=i; sec=0
        while j<len(scenes) and scenes[j].get("mood","happy")==mood: sec+=lengths[j]; j+=1
        if mood!="none":
            m=music(mood,sec,rng); f=min(len(m)//2,R); m[:f]*=np.linspace(0,1,f); m[-f:]*=np.linspace(1,0,f)
            add(out,m,at,.13)
        at+=sec; i=j
    at=0; seen=set()
    for sc,sec in zip(scenes,lengths):
        if sc.get("rain"): add(out,rain(sec,rng),at,.07)
        elif sc.get("snow"): add(out,wind(sec,rng),at,.06)
        elif sc.get("place") not in ("home",) and sc.get("time","day")!="night": add(out,chirps(sec,rng),at,.05)
        for o in sc.get("objects",[]):
            if o["name"]=="necklace" and not o.get("hold") and sc["place"] in ("forest","river") and "neck" not in seen:
                seen.add("neck"); add(out,sparkle(),at+1.2,.3)
        for a in sc.get("actors",[]):
            if "hop" in a.get("action",""):
                for k in range(4): add(out,pop(),at+.2+k*.55,.15)
        if sc.get("overlay"): add(out,sparkle(),at+.3,.3)
        at+=sec
    return out
