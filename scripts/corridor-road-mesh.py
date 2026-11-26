"""Terrain-following solid road approximations with no lane or crossing inventions."""
import math

def route_stations(points, max_step=17):
    result=[]
    for a,b in zip(points,points[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        n=math.ceil(math.hypot(dx,dy)/max_step)
        for i in range(n):
            result.append((a[0]+dx*i/n,a[1]+dy*i/n))
    if points:result.append(tuple(points[-1]))
    return [p for i,p in enumerate(result) if not i or math.dist(p,result[i-1])>.001]

def road_shell(points,width,height,classification):
    stations=route_stations(points)
    if len(stations)<2:return [],[]
    if classification=='surface':
        refined=[stations[0]]
        def split(a,b,depth):
            ln=math.dist(a,b)
            nx,ny=-(b[1]-a[1])*width*.5/ln,(b[0]-a[0])*width*.5/ln
            mids=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in (.25,.5,.75)]
            error=0.
            for k in (-1,0,1):
                ha,hb=height(a[0]+k*nx,a[1]+k*ny),height(b[0]+k*nx,b[1]+k*ny)
                error=max(error,*(abs(height(x+k*nx,y+k*ny)-(ha*(1-t)+hb*t)) for (x,y),t in zip(mids,(.25,.5,.75))))
            if error>.085 and depth<6 and ln>.12:
                split(a,mids[1],depth+1);split(mids[1],b,depth+1)
            else:
                refined.append(b)
        for a,b in zip(stations,stations[1:]):split(a,b,0)
        stations=refined
    total=[0.]
    for a,b in zip(stations,stations[1:]):total.append(total[-1]+math.dist(a,b))
    vertices=[];faces=[]
    deck=classification=='bridge'
    # The same sample at each shared OSM endpoint gives the same deck/road level.
    left=height(*stations[0])+.33; right=height(*stations[-1])+.33
    thickness=.78 if deck else .60
    for i,(x,y) in enumerate(stations):
        incoming=(stations[max(0,i-1)],stations[i]) if i else (stations[0],stations[1])
        outgoing=(stations[i],stations[min(i+1,len(stations)-1)]) if i+1<len(stations) else incoming
        def normal(edge):
            a,b=edge; length=math.dist(a,b)
            return (-(b[1]-a[1])/length,(b[0]-a[0])/length)
        a,b=normal(incoming),normal(outgoing)
        norm=math.hypot(a[0]+b[0],a[1]+b[1])
        nx,ny=((a[0]+b[0])/norm,(a[1]+b[1])/norm) if norm>1e-6 else b
        skew=min(1.28,1./max(.78,nx*b[0]+ny*b[1]))
        flat=left+(right-left)*total[i]/total[-1]
        section=[]
        for side in (1,-1):
            px,py=x+side*nx*width*.5*skew,y+side*ny*width*.5*skew
            z=flat if deck else height(px,py)+.33
            section.append((px,py,z))
        vertices.extend([*section,*( (px,py,z-thickness) for px,py,z in reversed(section) )])
        if i:
            j=i*4
            for k in range(4):faces.append((j-4+k,j-4+(k+1)%4,j+(k+1)%4,j+k))
    j=len(vertices)-4
    faces.extend([(3,2,1,0),(j,j+1,j+2,j+3)])
    return vertices,faces
