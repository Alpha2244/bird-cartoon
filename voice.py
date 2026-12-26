"""Makes Pashto speech for every line in stories/*.json (edge-tts). Runs on GitHub: it needs internet."""
import asyncio, glob, hashlib, json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
F="ps-AF-LatifaNeural"; M="ps-AF-GulNawazNeural"
CAST=json.load(open(os.path.join(HERE,"characters","voices.json")))
def setting(who):
    g,pitch,rate=CAST.get(who,["m",0,0]); return (F if g=="f" else M),f"{pitch:+d}Hz",f"{rate:+d}%"
def path(who,text):
    key="|".join(setting(who)+(text,))
    return os.path.join(HERE,"voices",hashlib.sha1(key.encode()).hexdigest()[:16]+".mp3")
def lines():
    for f in sorted(glob.glob(os.path.join(HERE,"stories","*.json"))):
        for s in json.load(open(f,encoding="utf-8")).get("scenes",[]):
            for l in s.get("lines",[]):
                if l.get("who") and str(l.get("text","")).strip(): yield l["who"],str(l["text"]).strip()
async def main():
    import edge_tts
    bad=0
    for who,text in lines():
        out=path(who,text)
        if os.path.exists(out): continue
        v,p,r=setting(who)
        for attempt in (1,2,3):
            try:
                await edge_tts.Communicate(text,v,pitch=p,rate=r).save(out+".part"); os.replace(out+".part",out); print("made",who,out); break
            except Exception as e:
                print(who,"error:",e); await asyncio.sleep(5*attempt)
        else: bad+=1
        if os.path.exists(out+".part"): os.remove(out+".part")
    if bad: sys.exit(f"{bad} line(s) failed")
if __name__=="__main__": asyncio.run(main())
