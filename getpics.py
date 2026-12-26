"""Download the pictures listed in wanted.txt from Vecteezy (needs VECTEEZY_ACCOUNT_ID and VECTEEZY_API_KEY)."""
import io, json, os, re, sys, urllib.parse, urllib.request, urllib.error, zipfile
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__))
def wanted(text):
    for line in text.splitlines():
        m=re.match(r"\s*(bg|obj)\s+([a-z0-9_]+)\s*=\s*(.+?)(?:\s+#(\d+))?\s*$",line)
        if m: yield m[1],m[2],m[3],int(m[4] or 1)
def target(kind,name):
    return os.path.join(HERE,"assets","images",name+".jpg") if kind=="bg" else os.path.join(HERE,"assets","things",name+".png")
def request(url,auth=True):
    h={"User-Agent":"bird-cartoon"}
    if auth: h["Authorization"]="Bearer "+os.environ["VECTEEZY_API_KEY"].strip()
    return urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=180).read()
def api(path,**q):
    base="https://api.vecteezy.com/v2/"+os.environ["VECTEEZY_ACCOUNT_ID"].strip()
    return json.loads(request(base+path+("?"+urllib.parse.urlencode(q) if q else "")))
def picture(data):
    if data[:2]==b"PK":   # a zip: take the biggest picture inside
        z=zipfile.ZipFile(io.BytesIO(data))
        names=[i for i in z.infolist() if i.filename.lower().endswith((".png",".jpg",".jpeg"))]
        data=z.read(max(names,key=lambda i:i.file_size))
    return Image.open(io.BytesIO(data))
def get(kind,name,term,pick):
    q=dict(term=term,content_type="photo" if kind=="bg" else "png",license_type="commercial",family_friendly="true",per_page=20)
    if kind=="bg": q["orientation"]="horizontal"
    found=api("/resources",**q).get("resources") or []
    if len(found)<pick: raise ValueError(f"only {len(found)} results for '{term}'")
    r=found[pick-1]
    types=[t["extension"] for t in (r.get("file_metadata") or {}).get("available_file_types",[])]
    best=[t for t in (("jpg","jpeg","png") if kind=="bg" else ("png",)) if t in types]
    d=api(f"/resources/{r['id']}/download",**({"file_type":best[0]} if best else {}))
    im=picture(request(d["url"],auth=False))
    if kind=="bg":
        im=im.convert("RGB"); k=max(1280/im.width,720/im.height)
        if k<.8: im=im.resize((round(im.width*k*1.25),round(im.height*k*1.25)),Image.LANCZOS)
        im.save(target(kind,name),quality=92)
    else:
        im=im.convert("RGBA"); im=im.crop(im.getchannel("A").getbbox()); im.thumbnail((500,500),Image.LANCZOS)
        im.save(target(kind,name))
    credit=f"{name}: {r.get('title','')} - Vecteezy.com"
    if d.get("required_attribution_url"): credit+=" "+d["required_attribution_url"]
    with open(os.path.join(HERE,"assets","CREDITS_vecteezy.txt"),"a",encoding="utf-8") as f: f.write(credit+"\n")
def main():
    todo=[w for w in wanted(open(os.path.join(HERE,"wanted.txt"),encoding="utf-8").read())
          if not os.path.exists(target(w[0],w[1]))]   # already have it: saves downloads
    if not todo: return print("nothing new to download")
    if not os.environ.get("VECTEEZY_API_KEY","").strip() or not os.environ.get("VECTEEZY_ACCOUNT_ID","").strip():
        sys.exit("Add the secrets VECTEEZY_ACCOUNT_ID and VECTEEZY_API_KEY in GitHub first.")
    bad=0
    for kind,name,term,pick in todo:
        try: get(kind,name,term,pick); print("got",name)
        except urllib.error.HTTPError as e: bad+=1; print(name,"error",e.code,e.read()[:300].decode(errors="replace"))
        except Exception as e: bad+=1; print(name,"error:",e)
    if bad: sys.exit(f"{bad} picture(s) failed")
if __name__=="__main__": main()
