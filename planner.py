"""story.txt -> story.json using Gemini.   python planner.py story.txt story.json"""
import json, os, sys, time, urllib.request, urllib.error
import backgrounds, objects, rig, places, pictures, recipes, creatures
MODELS=["gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash"]
SIZE={**{k:v["size"] for k,v in rig.CHARS.items()},**creatures.SIZE}
TIMES=["day","evening","night","dark","rain"]
SHOTS=["push_in","pull_out","pan_left","pan_right","close_up","follow","still"]
def prompt():
    who="\n".join(f"  {k} = {v['name']}, {v['role']}" for k,v in rig.CHARS.items())
    return f"""You write and direct a 2D bird cartoon for children. The input is an idea or a full script.
If it is only an idea, first write a short kind story with a beginning, problem and ending. Never change the meaning of a full script.
Reply with JSON only:
{{"title":str,"script":str,
"new_places":[{{"name":str,"sky":[hex,hex],"shapes":[shape]}}],"new_objects":[{{"name":str,"width":n,"height":n,"shapes":[shape]}}],
"scenes":[{{"place":str,"time":str,"seconds":number,"camera":{{"shot":str,"who":str}},"shake":[[time,strength]],"lines":[{{"who":str,"text":str (Pashto),"at":number,"action":"talk"|"explain"|"point"|"shrug","look":str (who the camera shows instead, if the line is about them)}}],
"objects":[{{"name":str,"x":number,"y":number,"layer":"back"|"front","from":number,"until":number,"wobble":bool,"hold":str (who carries it)}}],
"actors":[{{"who":str,"action":str,"flip":bool,"path":[[time,x,y]],"from":number,"until":number,"air":bool}}]}}]}}
Picture is 1280x720. path x,y is where the FEET are; the ground is y 590-660. Times are seconds from the start of that scene.
Birds face right; "flip":true faces left. To enter or leave, start or end x below -200 or above 1480.
Use "air":true and action "fly" for flying. Add "scroll":260 to a scene in the sky.
Make 7 to 9 scenes, about 40 seconds in total. Change the place (or at least the time or camera) between scenes and use
at least 4 different places when the story allows. Use only the birds the story needs, at most 4 on the ground in one scene,
and keep their x positions at least 320 apart. Important objects must be big (at least 150 wide and tall) and stand where no bird covers them.
birds (who):
{who}
animals and people (also used as "who"): {list(creatures.KINDS)}; they walk, talk, eat (peck), sleep, hop, scared, explain, point
places: {list(backgrounds.PLACES)}   times: {TIMES}
(places starting with art_ are painted pictures in a softer style; do not mix too many styles in one story)
actions: {list(rig.A)}
(for speaking use talk, explain = telling something with wing gestures, point = showing something ahead, shrug = not knowing; listeners stand)
objects: {list(objects.OBJECTS)}  (food_mat x640 y690 front; a cage is cage_back (back) plus cage_front (front) at the same x,y; object x,y is its bottom centre)
Only if the story needs a place or object that is NOT in the lists, add it to new_places or new_objects and use that name.
shape is one of: {{"type":"rect"|"ellipse","box":[x1,y1,x2,y2],"color":hex,"outline":hex}}, {{"type":"polygon","points":[[x,y]],"color":hex,"outline":hex}},
{{"type":"line","points":[[x,y]],"color":hex,"width":n}}; places may also use {{"type":"tree","x":n,"y":n,"size":1}}, {{"type":"hill","y":n,"height":n,"color":hex}}, {{"type":"flowers","y":n}}.
In a place, leave the ground (y 560-720) open for the birds. Object shapes use coordinates inside its own width and height.
Eggs: to crack and hatch in one scene put nest_eggs (until 1.5), then nest_cracked_egg with "wobble" (from 1.5 until 3), then nest_hatching (from 3),
all at the same x,y. A single egg: egg, egg_cracked, egg_hatching the same way.
One actor can do several actions at once: "action":"fly+talk", "walk+peck", "hop+explain". Use this often. Blinking is automatic.
The camera stays wide to show everyone while anyone moves, and goes a little closer to the speaker only when all are still. Do not use close_up unless one bird is alone.
camera shots: {SHOTS} ("who" only for close_up and follow). shake strength 0 to 1, only for surprises.
Scenes are 4 to 7 seconds. Input:
"""
def ask(text):
    key=os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY is missing")
    body=json.dumps({"contents":[{"parts":[{"text":prompt()+text}]}],"generationConfig":{"responseMimeType":"application/json"}}).encode()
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
    recipes.save("places",story.get("new_places")); recipes.save("objects",story.get("new_objects"))
    scenes=[]
    for s in story.get("scenes",[]):
        sec=num(s.get("seconds"),2,12,5)
        c={"place":s.get("place") if s.get("place") in backgrounds.PLACES else "meadow",
           "time":s.get("time") if s.get("time") in TIMES else "day","seconds":sec,"actors":[],"objects":[],"shake":[]}
        if s.get("snow"): c["snow"]=True
        if s.get("rain"): c["rain"]=True
        if s.get("mood") in ("happy","sad","tense","intro","none"): c["mood"]=s["mood"]
        if s.get("overlay") in ("title","like"):
            c["overlay"]=s["overlay"]; c["text"]=str(s.get("text",""))[:40]
        if s.get("scroll"): c["scroll"]=num(s["scroll"],50,500,260)
        for a in s.get("actors",[]):
            if a.get("who") not in SIZE: print("skipped unknown bird:",a.get("who")); continue
            path=[[num(p[0],0,sec,0),num(p[1],-400,1700,640),num(p[2],0,700,620)] for p in a.get("path",[]) if isinstance(p,list) and len(p)==3]
            act="+".join(p for p in str(a.get("action")).split("+") if p in rig.A) or "stand"
            b={"who":a["who"],"size":SIZE[a["who"]],"action":act,"flip":bool(a.get("flip")),"air":bool(a.get("air")),
               "path":sorted(path) or [[0,640,620]]}
            for k in ("from","until"):
                if a.get(k) is not None: b[k]=num(a[k],0,sec,0 if k=="from" else sec)
            c["actors"].append(b)
        for o in s.get("objects",[]):
            if o.get("name") in objects.OBJECTS:
                c["objects"].append({"name":o["name"],"x":num(o.get("x"),0,1280,640),"y":num(o.get("y"),0,720,660),
                                     "layer":"front" if o.get("layer")=="front" else "back"})
                if o.get("hold") in SIZE: c["objects"][-1].update(hold=o["hold"],layer="held")
                if o.get("wobble"): c["objects"][-1]["wobble"]=True
                for k in ("from","until"):
                    if o.get(k) is not None: c["objects"][-1][k]=num(o[k],0,sec,0 if k=="from" else sec)
        cam=s.get("camera") or {}
        shot=cam.get("shot") if cam.get("shot") in SHOTS else "push_in"
        c["camera"]={"shot":shot}
        if cam.get("who") in SIZE: c["camera"]["who"]=cam["who"]
        elif shot in ("close_up","follow"): c["camera"]["shot"]="push_in"
        for k in s.get("shake") or []:
            if isinstance(k,list) and len(k)==2: c["shake"].append([num(k[0],0,sec,0),num(k[1],0,1,.5)])
        c["lines"]=[{k:l[k] for k in ("who","text","at","action","look","together") if k in l} for l in s.get("lines") or []
                    if isinstance(l,dict) and (l.get("who") in SIZE or l.get("who")=="narrator") and str(l.get("text","")).strip()]
        scenes.append(c)
    if not scenes: sys.exit("The plan has no scenes.")
    return {"title":str(story.get("title","story")),"script":str(story.get("script","")),"scenes":scenes}
if __name__=="__main__":
    idea=os.environ.get("IDEA","").strip()
    if not idea and sys.argv[1].endswith(".json"):   # scenes already written (by Claude): no Gemini needed
        plan=clean(json.load(open(sys.argv[1],encoding="utf-8")))
    else: plan=clean(ask(idea or open(sys.argv[1],encoding="utf-8").read()))
    json.dump(plan,open(sys.argv[2],"w"),indent=1,ensure_ascii=False)
