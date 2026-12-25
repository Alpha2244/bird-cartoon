"""Stops birds standing on top of each other: spaces out everyone who is on the ground."""
LEFT,RIGHT=30,1250
def _at(path,t):
    if t<=path[0][0]: return path[0][1],path[0][2]
    for a,b in zip(path,path[1:]):
        if a[0]<=t<=b[0]:
            u=(t-a[0])/((b[0]-a[0]) or 1); return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u
    return path[-1][1],path[-1][2]
def spread(items):
    """items: [[wanted_x, width]] -> new x for each, same left-to-right order, not covering each other"""
    order=sorted(range(len(items)),key=lambda i:items[i][0]); x=[w for w,_ in items]
    lo=LEFT
    for i in order: x[i]=max(x[i],lo+items[i][1]/2); lo=x[i]+items[i][1]/2
    hi=RIGHT
    for i in reversed(order): x[i]=min(x[i],hi-items[i][1]/2); hi=x[i]-items[i][1]/2
    return x
def arrange(scene,width):
    """width(who,size) -> how many pixels wide that bird is. Returns a changed copy of the scene."""
    actors=[dict(a,path=[list(p) for p in a["path"]]) for a in scene.get("actors",[])]
    ground=[a for a in actors if not a.get("air")]
    if len(ground)<2: return dict(scene,actors=actors)
    widths=[width(a["who"],a["size"]) for a in ground]
    k=min(1.0,(RIGHT-LEFT)/sum(widths))       # too many birds: make them all a bit smaller
    for a in actors: a["size"]=a["size"]*k
    step=0.25; n=int(scene["seconds"]/step)+1
    times=[min(scene["seconds"],i*step) for i in range(n+1)]
    new=[[] for _ in ground]
    for t in times:
        here=[]; pos=[_at(a["path"],t) for a in ground]
        for i,a in enumerate(ground):
            x,y=pos[i]
            if a.get("from",0)<=t<=a.get("until",1e9) and y>=520 and 0<x<1280: here.append(i)
        xs=dict(zip(here,spread([[pos[i][0],widths[i]*k] for i in here])))
        for i in range(len(ground)): new[i].append([t,xs.get(i,pos[i][0]),pos[i][1]])
    for a,p in zip(ground,new): a["path"]=p
    return dict(scene,actors=actors)
