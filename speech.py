"""Plays the spoken lines: scene timing, mouth movement from loudness, and the sound track."""
import array, math, os, subprocess, wave
import voice
RATE=24000; FPS=24; SPEAKING=("talk","explain","point","shrug","shout","laugh")
def pcm(file):
    raw=subprocess.run(["ffmpeg","-v","error","-i",file,"-f","s16le","-ac","1","-ar",str(RATE),"-"],capture_output=True,check=True).stdout
    return array.array("h",raw)
class Talk:
    def __init__(s,scene):
        s.lines=[]; end=0.0
        for l in sorted(scene.get("lines") or [],key=lambda l:l.get("at",0)):
            file=voice.path(l["who"],l["text"].strip())
            if not os.path.exists(file): raise SystemExit(f"No voice yet for {l['who']}: push the story, let 'Make voices' run, then git pull.")
            data=pcm(file); step=RATE//FPS
            loud=[math.sqrt(sum(v*v for v in data[i:i+step])/max(1,len(data[i:i+step]))) for i in range(0,len(data),step)]
            top=sorted(loud)[int(len(loud)*.9)] or 1
            start=s.lines[-1]["start"] if l.get("together") and s.lines else max(float(l.get("at",.3)),end+.25 if s.lines else .2)
            end=max(end,start+len(data)/RATE) if l.get("together") else start+len(data)/RATE
            s.lines.append(dict(who=l["who"],look=l.get("look"),action=l.get("action"),start=start,end=start+len(data)/RATE,data=data,
                                mouth=[round(min(1,v/top)*5)/5*.8 for v in loud]))
        if s.lines: scene["seconds"]=max(scene["seconds"],end+.4)
    def now(s,actor,action,t):
        """what this actor does at time t -> (actions joined with +, mouth opening)"""
        parts=action.split("+"); rest=[p for p in parts if p not in SPEAKING and p!="stand"]
        for l in s.lines:
            if l["who"]==actor["who"] and l["start"]<=t<l["end"]:
                gesture=l["action"] or next((p for p in parts if p in SPEAKING),"talk")
                return "+".join(rest+[gesture]),l["mouth"][min(len(l["mouth"])-1,int((t-l["start"])*FPS))]
        return "+".join(rest) or "stand",(None if any(p in ("peck","drink","cry","scared") for p in rest) else 0.0)
def add_sound(video,out,scenes,talks):
    import numpy as np, sound
    lengths=[int(sc["seconds"]*FPS)/FPS for sc in scenes]
    bg=sound.background(scenes,lengths); voice_=np.zeros_like(bg); busy=np.zeros_like(bg); at=0.0
    for sec,talk in zip(lengths,talks):
        for l in talk.lines:
            i=int((at+l["start"])*RATE); d=np.frombuffer(l["data"].tobytes(),np.int16)[:max(0,len(voice_)-i)]
            voice_[i:i+len(d)]+=d/32768; busy[max(0,i-RATE//5):i+len(d)+RATE//4]=1
        at+=sec
    k=RATE//4; c=np.concatenate(([0.0],np.cumsum(np.pad(busy,(k//2,k-k//2),mode="edge"))))
    duck=(c[k:k+len(busy)]-c[:len(busy)])/k          # music goes quieter while somebody speaks
    mix=np.clip(voice_*.95+bg*(1-.55*duck),-1,1)
    wav=out+".wav"
    with wave.open(wav,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((mix*32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg","-v","error","-y","-i",video,"-i",wav,"-c:v","copy","-af","loudnorm=I=-14:TP=-1.5","-ar","48000",
                    "-c:a","aac","-b:a","160k","-movflags","+faststart","-shortest",out],check=True)
    os.remove(wav); os.remove(video)
