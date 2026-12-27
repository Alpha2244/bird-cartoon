"""A short Gemini voice sample with emotion (runs on GitHub with GEMINI_API_KEY)."""
import base64, json, os, sys, time, urllib.request, urllib.error
from say import say
ACCENT=("Speak Pashto like an ordinary village person from Bajaur, northern Yusufzai accent. Read every word exactly as it is spelled: "
        "say 'ma la' as 'ma la' (never 'ma ta') and 'zar' with a z sound. ")
LINES=[("1_narrator","Sulafat","a warm storyteller telling children a story, slow and clear","یو کلي کې یوه غریبه مرغۍ اوسېده. د هغې نوم مینا وو."),
 ("2_daughter","Leda","a little hungry girl, crying, weak and sad","مورې! زه ډېره وږې یم. ما له څه راکړه کنه!"),
 ("3_meena","Aoede","a loving mother, worried but gentle","مه ژاړه زما بچۍ. زه اوس ځم، څه به درله راوړم."),
 ("4_meena","Aoede","very surprised and excited","دا خو د سرو زرو امېل دی! دا به د چا وي؟"),
 ("5_badmash","Algenib","a loud rude bully, angry and greedy","هله! دا زما دی. زر یې ما له واپس راکړه!"),
 ("6_meena","Aoede","calm, honest and brave","دا چې د چا دی، هغه ته به یې بېرته واپس ورکړو.")]
def audio(voice,style,text):
    body={"model":"gemini-3.8-flash-tts","input":[{"type":"user_input","content":[{"type":"text","text":text,
          "annotations":[{"type":"speech_metadata","style":ACCENT+style}]}]}],
          "response_format":{"type":"audio"},"generation_config":{"speech_config":[{"voice":voice}]}}
    q=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"].strip()})
    r=json.load(urllib.request.urlopen(q,timeout=180))
    return [c["data"] for s in r.get("steps",[]) if s.get("type")=="model_output" for c in s.get("content",[]) if c.get("type")=="audio"][-1]
os.makedirs("voices/test2",exist_ok=True)
bad=0
for name,voice,style,text in LINES:
    out=f"voices/test2/{name}.wav"
    if os.path.exists(out): continue
    for attempt in range(4):
        try: open(out,"wb").write(base64.b64decode(audio(voice,style,say(text)))); print("made",name); break
        except urllib.error.HTTPError as e: print(name,e.code,e.read()[:400].decode(errors="replace")); time.sleep(40)
        except Exception as e: print(name,"error",repr(e)); time.sleep(20)
    else: bad+=1
    time.sleep(25)
sys.exit(1 if bad else 0)
