"""Spell text the way it is spoken in Bajaur (northern Yusufzai), only for the voice.
The written text stays normal. Add single words the voice gets wrong to say.json."""
import json, os
HERE=os.path.dirname(os.path.abspath(__file__))
LETTERS=str.maketrans({"ښ":"خ","ږ":"ګ","ځ":"ز","څ":"س","ژ":"ز"})
def say(text):
    try: words=json.load(open(os.path.join(HERE,"say.json"),encoding="utf-8"))
    except OSError: words={}
    for a,b in words.items(): text=text.replace(a,b)
    return text.translate(LETTERS)
