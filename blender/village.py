"""3D cartoon village, rendered once to a still picture.  python village.py out.png [samples] [seed]"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, noise
OUT=sys.argv[1]; SAMPLES=int(sys.argv[2]); r=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 3)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def lin(c): return tuple((v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in c)+(1,)
MATS={}
def mat(c,rough=.75,var=.0,scale=3.0,emit=0.0):
    k=(c,rough,var,scale,emit)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new("m"); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=lin(c); b.inputs["Roughness"].default_value=rough
    if emit: b.inputs["Emission Color"].default_value=lin(c); b.inputs["Emission Strength"].default_value=emit
    if var:
        co=nt.nodes.new("ShaderNodeNewGeometry"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale
        ramp=nt.nodes.new("ShaderNodeValToRGB"); e=ramp.color_ramp.elements
        e[0].position=.35; e[0].color=lin(tuple(max(0,int(v*(1-var))) for v in c)); e[1].position=.68; e[1].color=lin(tuple(min(255,int(v*(1+var))) for v in c))
        nt.links.new(co.outputs["Position"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"],b.inputs["Base Color"])
    MATS[k]=m; return m
def obj(mesh,m=None,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),bevel=0.0,smooth=False):
    o=bpy.data.objects.new("o",mesh); C.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=scale
    if m and not mesh.materials: mesh.materials.append(m)
    if bevel:
        md=o.modifiers.new("b","BEVEL"); md.width=bevel; md.segments=3
    if smooth:
        for p in mesh.polygons: p.use_smooth=True
    return o
def mesh(v,f):
    me=bpy.data.meshes.new("me"); me.from_pydata(v,[],f); me.update(); return me
def box(c,size,m,bevel=.04,rot=(0,0,0)):
    x,y,z=(s/2 for s in size)
    v=[(a*x,b*y,d*z) for a in (-1,1) for b in (-1,1) for d in (-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return obj(mesh(v,f),m,c,rot,bevel=bevel)
def ball_mesh(sub=2,rad=1.0,wob=0.0,seed=0):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=rad)
    if wob:
        for v in bm.verts: v.co*=1+wob*noise.noise(v.co*2.3+Vector((seed,0,0)))
    me=bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return me
def cyl(c,rad,h,m,n=20,top=None,rot=(0,0,0),bevel=.02):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=rad,radius2=rad if top is None else top,depth=h)
    me=bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); return obj(me,m,c,rot,bevel=bevel)

# ---------- ground and path ----------
def ground_z(x,y): return 0 if y<9 else (y-9)*.035+.35*noise.noise(Vector((x*.08,y*.08,0)))*min(1,(y-9)/8)
def grid(x0,x1,y0,y1,nx,ny,z,m,smooth=True):
    v=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,z(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny)) for j in range(ny+1) for i in range(nx+1)]
    f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    return obj(mesh(v,f),m,smooth=smooth)
grid(-90,90,-20,90,120,90,ground_z,mat((112,178,52),.95,.22,.5))
def path_x(y): return 1.1*math.sin(y*.28)+.3
ys=[-14+i*.5 for i in range(56)]
v=[]; 
for y in ys:
    w=1.9-.035*(y+14); v+= [(path_x(y)-w,y,ground_z(0,y)+.015),(path_x(y)+w,y,ground_z(0,y)+.015)]
obj(mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)]),mat((214,171,112),.95,.2,1.6))
pebble=ball_mesh(1); pebble.materials.append(mat((190,160,125),.9))
for _ in range(260):
    y=r.uniform(-9,11); w=1.9-.035*(y+14); o=obj(pebble,loc=(path_x(y)+r.choice((-1,1))*w*r.uniform(.8,1.1),y,.02))
    k=r.uniform(.03,.11); o.scale=(k,k*r.uniform(.7,1.4),k*.55)

# ---------- houses ----------
WOOD=mat((132,80,40),.7,.25,5); DARK=mat((70,42,24),.7); GLASS=mat((120,196,232),.12); FRAME=mat((245,236,214),.6)
def window(x,y,z,w=.62,h=.72,shut=(46,128,150)):
    box((x,y,z),(w+.16,.1,h+.16),FRAME,.03); box((x,y-.05,z),(w,.06,h),GLASS,.01)
    box((x,y-.09,z),(.05,.03,h),FRAME,.008); box((x,y-.09,z),(w,.03,.05),FRAME,.008)
    for s in (-1,1):
        box((x+s*(w/2+.27),y-.03,z),(.32,.07,h+.08),mat(shut,.6),.02)
        for k in range(5): box((x+s*(w/2+.27),y-.08,z-h/2+.1+k*h/5.2),(.26,.02,.045),mat(tuple(int(c*.75) for c in shut),.6),.006)
    box((x,y-.12,z-h/2-.14),(w+.3,.24,.09),WOOD,.02)
    for k in range(7):   # flower box
        fx=x-w/2+.04+k*w/6.2
        obj(ball_mesh(1,.075),mat((70,140,45),.8),(fx,y-.22,z-h/2-.08))
        obj(ball_mesh(1,.05),mat(r.choice([(236,70,100),(255,196,30),(250,250,250),(190,100,220)]),.6),(fx+r.uniform(-.03,.03),y-.27,z-h/2+r.uniform(-.03,.05)))
def door(x,y,h=1.55,w=.82):
    box((x,y,h/2),(w+.2,.12,h+.1),DARK,.04)
    for k in range(5): box((x-w/2+w/10+k*w/5,y-.08,h/2-.03),(w/5-.015,.05,h-.08),WOOD,.012)
    cyl((x,y-.02,h),w/2+.08,.12,DARK,28,rot=(math.pi/2,0,0))
    cyl((x,y-.09,h),w/2-.04,.06,WOOD,28,rot=(math.pi/2,0,0))
    obj(ball_mesh(2,.055),mat((240,190,60),.25),(x+w*.3,y-.15,h*.5))
    box((x,y-.28,.07),(w+.5,.45,.14),mat((170,160,150),.9,.15,4),.04)
def stones(cx,y,width,z0=.13,rows=2):
    for row in range(rows):
        x=cx-width/2+(.2 if row%2 else 0)
        while x<cx+width/2-.1:
            w=r.uniform(.26,.46); w=min(w,cx+width/2-x)
            box((x+w/2,y,z0+row*.22),(w-.03,.14,.2),mat(r.choice([(178,166,150),(158,146,132),(196,182,160)]),.9),.06); x+=w
def tile_roof(cx,cy,z,width,depth,rise,col):
    hw=width/2+.3; hd=depth/2+.35
    shade=[col,tuple(int(c*.86) for c in col),tuple(min(255,int(c*1.1)) for c in col)]
    for side in (-1,1):
        ang=math.atan2(rise,hd); length=math.hypot(rise,hd); rows=9; cols=int(2*hw/.26)
        obj(mesh([(cx-hw,cy+side*hd,z),(cx+hw,cy+side*hd,z),(cx+hw,cy,z+rise),(cx-hw,cy,z+rise)],[(0,1,2,3)]),mat(shade[1],.7))
        for j in range(rows):
            t=(j+.5)/rows; yy=cy+side*hd*(1-t); zz=z+rise*t+.06
            for i in range(cols):
                xx=cx-hw+(i+.5+(.5 if j%2 else 0))*2*hw/cols
                if xx>cx+hw: continue
                cyl((xx,yy,zz),.135,length/rows*1.25,mat(r.choice(shade),.55),10,.12,rot=(math.pi/2-(ang if side<0 else -ang)*1,0,0),bevel=0).scale=(1,.45,1)
    cyl((cx,cy,z+rise+.1),.13,2*hw+.1,mat(shade[1],.6),14,rot=(0,math.pi/2,0))
    for s in (-1,1):   # gable ends
        x=cx+s*(width/2-.02)
        obj(mesh([(x,cy-depth/2,z),(x,cy+depth/2,z),(x,cy,z+rise*.86)],[(0,1,2)]),mat((232,205,160),.9,.1,2))
def chimney(x,y,z):
    box((x,y,z),(.42,.42,.9),mat((176,92,68),.9,.2,7),.04); box((x,y,z+.5),(.55,.55,.12),mat((120,70,55),.8),.03)
    for k in range(5): obj(ball_mesh(3,.17+k*.07,.25,k),mat((245,245,248),1,0,1,.12),(x+k*.2+r.uniform(-.05,.05),y,z+.85+k*.36))
def house(cx,cy,width,height,depth,wall,roof=None,door_dx=0.0,floors=1):
    wm=mat(wall,.92,.1,1.8); front=cy-depth/2
    box((cx,cy,height/2),(width,depth,height),wm,.1)
    stones(cx,front-.04,width)
    door(cx+door_dx,front-.04)
    for wx in (-width/2+.78,width/2-.78):
        if abs(wx-door_dx)>1.0: window(cx+wx,front-.04,1.28)
    if floors==2:
        box((cx,front-.04,2.18),(width+.12,.16,.14),WOOD,.03)
        for wx in (-width/2+.8,0,width/2-.8): window(cx+wx,front-.04,2.95,shut=(188,82,60))
    if roof: tile_roof(cx,cy,height,width,depth,depth*.42,roof); chimney(cx+width*.27,cy+.2,height+depth*.33)
    else:       # flat mud roof with wooden beam ends
        box((cx,cy,height+.14),(width+.3,depth+.3,.28),mat(tuple(int(c*.82) for c in wall),.95,.15,3),.1)
        k=int(width/.42)
        for i in range(k): cyl((cx-width/2+(i+.5)*width/k,front-.2,height-.12),.075,.45,WOOD,12,rot=(math.pi/2,0,0))
        for i in range(int(width/.7)): box((cx-width/2+.35+i*.7,front,height+.45),(.42,.3,.36),wm,.08)

house(-6.4,6.0,4.3,2.5,3.2,(233,183,118),(196,74,54),door_dx=.4)
house(5.9,5.2,4.6,3.8,3.0,(244,214,164),None,door_dx=-1.1,floors=2)
house(-1.6,13.5,3.8,2.3,3.0,(214,150,100),None,door_dx=.6)
house(3.4,16.5,4.0,2.5,3.0,(238,206,150),(58,128,150),door_dx=-.5)
house(-10.5,14,4.2,2.6,3.0,(226,170,120),(180,66,52))
house(11.5,12,4.0,2.4,3.0,(230,190,130),(64,140,100))

# ---------- trees, bushes, grass, flowers ----------
def leaf_mesh(col):
    v=[(0,0,0),(.55,.45,.08),(1.15,0,0),(.55,-.45,.08)]; me=mesh(v,[(0,1,2,3)]); me.materials.append(mat(col,.55)); return me
LEAVES=[leaf_mesh(c) for c in ((58,140,40),(92,168,44),(130,190,50),(44,116,48))]
def foliage(c,rx,ry,rz,n,size):
    obj(ball_mesh(3,1,.3,r.random()*9),mat((48,112,36),.95,.2,4),c,scale=(rx*.75,ry*.75,rz*.75))
    for _ in range(n):
        d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*r.uniform(.78,1.08)
        o=obj(r.choice(LEAVES),loc=(c[0]+d.x*rx,c[1]+d.y*ry,c[2]+d.z*rz),rot=(r.uniform(-.9,.9),r.uniform(-.9,.9),r.uniform(0,6.3)))
        k=size*r.uniform(.7,1.3); o.scale=(k,k,k)
def tree(x,y,s,fruit=None):
    z=ground_z(x,y); bark=mat((124,82,48),.95,.3,6)
    cyl((x,y,z+1.1*s),.3*s,2.2*s,bark,14,.17*s)
    for a,l in ((.6,1.3),(-.7,1.1),(.1,1.2)):
        cyl((x+math.sin(a)*.45*s,y,z+2.2*s),.11*s,l*s,bark,10,.06*s,rot=(0,a,0))
    for dx,dz,k in ((0,3.3,1.35),(-1.0,2.7,.95),(1.05,2.8,1.0),(.3,4.1,.85),(-.6,3.8,.8)):
        foliage((x+dx*s,y+r.uniform(-.3,.3),z+dz*s),k*s,k*s*.85,k*s*.8,int(420*k*k),.17*s)
        if fruit:
            for _ in range(9):
                a=r.uniform(-1,1); b=r.uniform(-.7,.8)
                obj(ball_mesh(2,.11*s),mat(fruit,.3),(x+dx*s+a*k*s*.9,y-k*s*.85*math.sqrt(max(0,1-a*a*.8-b*b*.5)),z+dz*s+b*k*s*.7))
tree(-10.3,3.5,1.25); tree(10.4,3.2,1.2,(232,50,46)); tree(1.3,20,1.1); tree(-5.8,19,1.0,(255,150,30)); tree(8.8,19,1.15)
for _ in range(34): tree(r.uniform(-45,45),r.uniform(26,40),r.uniform(.7,1.2))
for x,y in ((-8.6,4.0),(-4.0,4.3),(3.3,3.5),(8.5,3.4),(-9.8,.5),(10,.2),(2.2,11.5),(-4.6,11.6)):
    foliage((x,y,.3),.65,.55,.45,150,.13)
    for _ in range(12):
        a=r.uniform(-.55,.55); obj(ball_mesh(1,.065),mat(r.choice([(236,70,100),(255,196,30),(250,250,250),(190,100,220)]),.5),(x+a,y-.52*math.sqrt(max(0,1-(a/.65)**2)),.3+r.uniform(-.1,.35)))
def blades(col):
    v=[]; f=[]
    for k in range(7):
        a=r.uniform(0,6.3); dx,dy=math.cos(a)*.09,math.sin(a)*.09; i=len(v)
        v+=[(dx-.022,dy,0),(dx+.022,dy,0),(dx*2.6,dy*2.6,r.uniform(.14,.3))]; f.append((i,i+1,i+2))
    me=mesh(v,f); me.materials.append(mat(col,.8)); return me
TUFT=[blades(c) for c in ((88,156,40),(128,188,52),(160,204,66))]
def off_path(x,y): return abs(x-path_x(y))>2.0-.035*(y+14)
for _ in range(5200):
    y=r.uniform(-10,13); x=r.uniform(-17,17)
    if off_path(x,y): k=r.uniform(.6,1.15); obj(r.choice(TUFT),loc=(x,y,ground_z(x,y)),rot=(0,0,r.uniform(0,6.3)),scale=(k,k,k))
petal=ball_mesh(1,.05)
heads=[]
for c in ((236,70,100),(255,200,30),(250,250,250),(180,100,225),(255,125,40)):
    me=petal.copy(); me.materials.clear(); me.materials.append(mat(c,.5)); heads.append(me)
yellow=petal.copy(); yellow.materials.clear(); yellow.materials.append(mat((255,220,60),.5))
for _ in range(420):
    y=r.uniform(-10,10); x=r.uniform(-15,15)
    if not off_path(x,y): continue
    z=r.uniform(.12,.24); h=r.choice(heads)
    for k in range(5): obj(h,loc=(x+.06*math.cos(k*1.257),y+.06*math.sin(k*1.257),z),scale=(1,1,.5))
    obj(yellow,loc=(x,y,z+.02),scale=(.7,.7,.6))

# ---------- fence, well, pots, cart wheel ----------
for x0,x1,y in ((-11,-3.4,2.9),(3.6,11,2.3)):
    x=x0
    while x<=x1:
        box((x,y,.42),(.14,.09,.84),WOOD,.03,rot=(0,r.uniform(-.05,.05),0)); cyl((x,y,.9),.085,.14,WOOD,4,0,rot=(0,0,math.pi/4)); x+=.36
    for z in (.3,.66): box(((x0+x1)/2,y+.08,z),(x1-x0,.07,.09),DARK,.02)
wx,wy=-3.6,7.6
for row in range(4):
    for i in range(14):
        a=(i+row*.5)/14*6.283
        box((wx+.8*math.cos(a),wy+.8*math.sin(a),.13+row*.22),(.22,.34,.2),mat(r.choice([(172,160,146),(150,140,128),(192,178,158)]),.9),.06,rot=(0,0,a))
cyl((wx,wy,.55),.66,.1,mat((60,140,200),.08),24)
for s in (-1,1): box((wx+s*.82,wy,1.35),(.13,.13,1.9),WOOD,.02)
tile_roof(wx,wy,2.25,1.5,1.0,.55,(196,74,54))
cyl((wx,wy,1.95),.05,1.7,DARK,10,rot=(0,math.pi/2,0)); cyl((wx,wy,1.5),.015,.9,DARK,8); cyl((wx,wy,1.02),.14,.26,WOOD,14,.17)
def pot(x,y,s,c=(190,104,62)):
    obj(ball_mesh(3,.34*s),mat(c,.55,.12,6),(x,y,.32*s),scale=(1,1,1.05))
    cyl((x,y,.66*s),.15*s,.18*s,mat(c,.55),20); cyl((x,y,.76*s),.2*s,.06*s,mat(tuple(int(v*.8) for v in c),.5),20)
    cyl((x,y,.42*s),.343*s,.05*s,mat((245,220,160),.6),28)
for x,y,s in ((-3.9,4.0,1),(-3.45,4.25,.7),(3.55,4.1,1.1),(8.2,3.0,.85),(-9.0,2.4,.9)): pot(x,y,s)

# ---------- hills, mountains, sky ----------
def mountain(x,y,rad,h,col,snow=True):
    n,m=48,22; v=[]; f=[]
    for j in range(m+1):
        t=j/m
        for i in range(n):
            a=i/n*6.283; k=1+.32*noise.noise(Vector((math.cos(a)*2+x,math.sin(a)*2+y,t*4)))
            v.append((x+math.cos(a)*rad*(1-t)*k,y+math.sin(a)*rad*.5*(1-t)*k,h*t**1.15+h*.05*noise.noise(Vector((i*.7,j*.7,x)))*(1-t)))
    for j in range(m):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=mesh(v,f); me.materials.append(mat(col,.95,.14,.25)); me.materials.append(mat((246,249,255),.7))
    if snow:
        for p in me.polygons:
            c=p.center
            if c.z>h*(.68+.07*noise.noise(c*.5)): p.material_index=1
    obj(me)
for x,y,rad,h,c in ((-38,78,26,24,(108,128,172)),(-8,86,30,29,(120,140,182)),(26,76,24,21,(104,124,168)),(52,84,28,25,(122,142,184))): mountain(x,y,rad,h,c)
for x,y,rad,h in ((-30,48,20,7),(2,54,24,6),(32,46,19,7.5),(-55,55,22,9)): mountain(x,y,rad,h,(84,146,70),False)
cloudmat=mat((255,255,255),1,0,1,.45)
for x,y,z,s in ((-26,70,27,2.6),(12,68,30,2.1),(36,72,22,2.4),(-5,66,19,1.3)):
    for dx,dz,k in ((0,0,1.5),(1.7,-.2,1.1),(-1.8,-.3,1.0),(.6,.8,1.0),(-.8,.6,.9),(3.0,-.5,.7),(-3.0,-.55,.65)):
        obj(ball_mesh(3,k*s,.1,x),cloudmat,(x+dx*s,y,z+dz*s),scale=(1,.6,.75))
W=bpy.data.worlds.new("w"); S.world=W; W.use_nodes=True; nt=W.node_tree
bg=nt.nodes["Background"]; tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ")
ramp=nt.nodes.new("ShaderNodeValToRGB"); e=ramp.color_ramp.elements
e[0].position=0; e[0].color=lin((206,236,252)); e[1].position=.45; e[1].color=lin((52,138,226))
mid=ramp.color_ramp.elements.new(.14); mid.color=lin((140,204,248))
nt.links.new(tc.outputs["Generated"],sep.inputs[0]); nt.links.new(sep.outputs["Z"],ramp.inputs[0]); nt.links.new(ramp.outputs[0],bg.inputs["Color"])
bg.inputs["Strength"].default_value=.95
sun=bpy.data.lights.new("s","SUN"); sun.energy=3.6; sun.color=(1,.9,.72); sun.angle=math.radians(4)
so=bpy.data.objects.new("s",sun); C.objects.link(so); so.rotation_euler=(math.radians(52),math.radians(8),math.radians(34))

cam=bpy.data.cameras.new("c"); cam.lens=31; cam.shift_y=.045; cam.dof.use_dof=False
co=bpy.data.objects.new("c",cam); C.objects.link(co); co.location=(0,-13.5,3.1); co.rotation_euler=(math.radians(89),0,0); S.camera=co
S.render.engine="CYCLES"; S.cycles.samples=SAMPLES; S.cycles.use_denoising=True; S.cycles.max_bounces=5
S.render.resolution_x=1280; S.render.resolution_y=720; S.view_settings.view_transform="Standard"
S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
