"""story.txt -> story.json using Gemini.   python planner.py story.txt story.json"""
import json, os, sys, time, urllib.request, urllib.error
import backgrounds, objects, rig
MODELS=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash"]
SIZE={"meena":300,"khaond":320,"zwe":190,"lor":190,"badmash":340}
TIMES=["day","evening","night","dark","rain"]
SHOTS=["push_in","pull_out","pan_left","pan_right","close_up","follow","still"]
PROMPT=f"""You direct a 2D bird cartoon for children. Turn the story into JSON only:
{{"title":str,"scenes":[{{"place":str,"time":str,"seconds":number,"camera":{{"shot":str,"who":str}},"shake":[[time,strength]],
"objects":[{{"name":str,"x":number,"y":number,"layer":"back"|"front"}}],
"actors":[{{"who":str,"action":str,"flip":bool,"path":[[time,x,y]],"from":number,"until":number,"air":bool}}]}}]}}
Picture is 1280x720. path x,y is where the FEET are; the ground is y 590-660. Times are seconds from the start of that scene.
Birds face right; use "flip":true to face left. To enter or leave, start or end x below -200 or above 1480.
Use "air":true and action "fly" for flying. Add "scroll":260 to a scene in the sky.
places: {list(backgrounds.PLACES)}   times: {TIMES}
birds (who): {list(SIZE)}  (meena = mother Meena Chidya, khaond = her husband, zwe = son, lor = daughter, badmash = Badmash Khan the villain)
actions: {list(rig.A)}
objects: {list(objects.OBJECTS)}  (food_mat x640 y690 front; a cage is cage_back (back) plus cage_front (front) at the same x,y)
camera shots: {SHOTS} ("who" only for close_up and follow). shake strength 0 to 1, only for surprises.
Scenes are 3 to 9 seconds. Use only the names listed above. Story:
"""
def ask(text):
    key=os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is missing")
    body=json.dumps({"contents":[{"parts":[{"text":PROMPT+text}]}],"generationConfig":{"responseMimeType":"application/json"}}).encode()
    for model in MODELS:
        for attempt in (1,2,3):
            req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",body,
                {"Content-Type":"application/json","x-goog-api-key":key})
            try:
                r=json.load(urllib.request.urlopen(req,timeout=180))
                out="".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"])
                print("planned with",model)
                return json.loads(out[out.index("{"):out.rindex("}")+1])
            except urllib.error.HTTPError as e:
                print(model,"error",e.code,e.read()[:300].decode(errors="replace"))
                if e.code not in (429,500,503): break
                time.sleep(20*attempt)
            except (KeyError,ValueError,OSError) as e:
                print(model,"bad answer:",e); time.sleep(5)
    sys.exit("Gemini did not give a plan. Read the errors above.")
def num(v,lo,hi,d):
    try: return max(lo,min(hi,float(v)))
    except (TypeError,ValueError): return d
def clean(story):
    """fix anything the model got wrong, so the video engine never crashes on it"""
    scenes=[]
    for s in story.get("scenes",[]):
        sec=num(s.get("seconds"),2,12,5)
        c={"place":s.get("place") if s.get("place") in backgrounds.PLACES else "meadow",
           "time":s.get("time") if s.get("time") in TIMES else "day","seconds":sec,"actors":[],"objects":[],"shake":[]}
        if s.get("scroll"): c["scroll"]=num(s["scroll"],50,500,260)
        for a in s.get("actors",[]):
            if a.get("who") not in SIZE: print("skipped unknown bird:",a.get("who")); continue
            path=[[num(p[0],0,sec,0),num(p[1],-400,1700,640),num(p[2],0,700,620)] for p in a.get("path",[]) if isinstance(p,list) and len(p)==3]
            act=a.get("action") if a.get("action") in rig.A else "stand"
            b={"who":a["who"],"size":SIZE[a["who"]],"action":act,"flip":bool(a.get("flip")),"air":bool(a.get("air")),
               "path":sorted(path) or [[0,640,620]]}
            for k in ("from","until"):
                if a.get(k) is not None: b[k]=num(a[k],0,sec,0 if k=="from" else sec)
            c["actors"].append(b)
        for o in s.get("objects",[]):
            if o.get("name") in objects.OBJECTS:
                c["objects"].append({"name":o["name"],"x":num(o.get("x"),0,1280,640),"y":num(o.get("y"),0,720,660),
                                     "layer":"front" if o.get("layer")=="front" else "back"})
        cam=s.get("camera") or {}
        shot=cam.get("shot") if cam.get("shot") in SHOTS else "push_in"
        c["camera"]={"shot":shot}
        if cam.get("who") in SIZE: c["camera"]["who"]=cam["who"]
        elif shot in ("close_up","follow"): c["camera"]["shot"]="push_in"
        for k in s.get("shake") or []:
            if isinstance(k,list) and len(k)==2: c["shake"].append([num(k[0],0,sec,0),num(k[1],0,1,.5)])
        scenes.append(c)
    if not scenes: sys.exit("The plan has no scenes.")
    return {"title":str(story.get("title","story")),"scenes":scenes}
if __name__=="__main__":
    plan=clean(ask(open(sys.argv[1],encoding="utf-8").read()))
    json.dump(plan,open(sys.argv[2],"w"),indent=1,ensure_ascii=False)
