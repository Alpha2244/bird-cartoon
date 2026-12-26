"""Rotate / scale / move a part, working only on the pixels that are really drawn (much faster)."""
import math
from PIL import Image
def move(im,rot=0,pivot=(0,0),dx=0,dy=0,sx=1,sy=1,anchor=None):
    """rot in degrees, positive = clockwise, around pivot; then scale around anchor; then shift"""
    if not (rot or dx or dy or sx!=1 or sy!=1): return im
    box=im.getbbox()
    if not box: return im
    px,py=pivot; ax,ay=anchor or pivot; c,s=math.cos(math.radians(rot)),math.sin(math.radians(rot))
    a,b,d,e=sx*c,-sx*s,sy*s,sy*c   # forward: q = M p + (u,v)
    u=ax+sx*(px-c*px+s*py-ax)+dx; v=ay+sy*(py-s*px-c*py-ay)+dy
    xs,ys=zip(*[(a*x+b*y+u,d*x+e*y+v) for x in box[0::2] for y in box[1::2]])
    x0,y0=max(0,int(min(xs))-2),max(0,int(min(ys))-2); x1,y1=min(im.width,int(max(xs))+3),min(im.height,int(max(ys))+3)
    out=Image.new("RGBA",im.size)
    if x1<=x0 or y1<=y0: return out
    det=a*e-b*d; ia,ib,ic,id_=e/det,-b/det,-d/det,a/det
    tx,ty=x0-u,y0-v
    out.paste(im.transform((x1-x0,y1-y0),Image.AFFINE,(ia,ib,ia*tx+ib*ty,ic,id_,ic*tx+id_*ty),Image.BILINEAR),(x0,y0))
    return out
