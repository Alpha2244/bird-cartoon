"""Draws one picture of every character into characters/previews/"""
import os
from PIL import Image
import rig
os.makedirs("characters/previews",exist_ok=True)
sheet=Image.new("RGB",(2100,1500),(205,232,245))
for i,k in enumerate(rig.CHARS):
    im,_=rig.pose(rig.FAMILY[k](),"stand",0)
    im.crop(im.getbbox()).save(f"characters/previews/{k}.png")
    t=im.resize((300,300),Image.LANCZOS); sheet.paste(t,((i%7)*300,(i//7)*350),t)
    from PIL import ImageDraw
    ImageDraw.Draw(sheet).text(((i%7)*300+20,(i//7)*350+310),k,fill=(20,30,70))
sheet.save("characters/all.png")
