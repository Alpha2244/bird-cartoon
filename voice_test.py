"""A short Gemini voice sample with emotion (runs on GitHub with GEMINI_API_KEY)."""
import base64, json, os, sys, time, urllib.request, urllib.error
from say import say
ACCENT=("Pakistani Pashto as spoken in Bajaur, Khyber Pakhtunkhwa (northern Yusufzai accent). Not an Afghan or Kandahari accent. "
        "Simple village speech, clear for small children. ")
def kpk(t):   # spell the sounds the way people in Bajaur say them, only for the voice
    return t.translate(str.maketrans({"ښ":"خ","ږ":"ګ","څ":"س","ځ":"ز"}))
BASE=[("narrator","Sulafat","a warm storyteller telling children a story","یو ځل په یو کلي کې یوه غریبه مرغۍ اوسېده. ښه زړه ور مرغۍ وه."),
 ("daughter","Leda","a little hungry girl, crying","مورې! زه ډېره وږې یم. څه راکړه کنه!"),
 ("meena","Aoede","a loving mother, worried but gentle","مه ژاړه زما بچۍ. زه ځم، څه به درله راوړم.")]
LINES=[(f"A{i+1}_{n}",v,st,t) for i,(n,v,st,t) in enumerate(BASE)]+[(f"B{i+1}_{n}",v,st,kpk(t)) for i,(n,v,st,t) in enumerate(BASE)]
def audio(voice,style,text):
    body={"model":"gemini-3.8-flash-tts","input":[{"type":"user_input","content":[{"type":"text","text":text,
          "annotations":[{"type":"speech_metadata","style":ACCENT+style}]}]}],
          "response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":voice}]}}
    q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"].strip()})
    r=json.load(urllib.request.urlopen(q,timeout=180))
    return [c["data"] for s in r.get("steps",[]) if s.get("type")=="model_output" for c in s.get("content",[]) if c.get("type")=="audio"][-1]
os.makedirs("voices/test22",exist_ok=True)
bad=0
for name,voice,style,text in LINES:
    out=f"voices/test22/{name}.wav"
    if os.path.exists(out): continue
    for attempt in range(4):
        try: open(out,"wb").write(base64.b64decode(audio(voice,style,say(text)))); print("made",name); break
        except urllib.error.HTTPError as e: print(name,e.code,e.read()[:400].decode(errors="replace")); time.sleep(40)
        except Exception as e: print(name,"error",repr(e)); time.sleep(20)
    else: bad+=1
    time.sleep(25)
sys.exit(1 if bad else 0)
