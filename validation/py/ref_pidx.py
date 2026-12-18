import json,math
d=json.load(open('pidx.json'))
def sim(p,fine=10):
    N=6000;H=p['tsim']/N;h=H/fine;n=N*fine
    nl=1 if p['ptype']=='d' else int(p['ptype']);K,T,L=p['K'],p['T'],(p['L'] if p['ptype']=='d' else 0.0)
    Tf=p['Tf'];kp,ki,kd=p['kp'],p['ki'],p['kd']
    # states: x[0..nl-1], rf, yf, I
    def ref(t):return p['ra'] if t>=p['tr']-1e-12 else 0.0
    def dist(t):return p['da'] if (t>=p['td']-1e-12 and p['da']!=0) else 0.0
    uh=[0.0]*(n+2)
    def ctrl(x,t):
        y=K*x[nl-1];r=ref(t)
        if Tf>0: rf,yf=x[nl],x[nl+1];drf=(r-rf)/Tf;dyf=(y-yf)/Tf
        else: rf,yf=r,y;drf=0.0;dyf=None
        e=rf-yf;P=kp*e
        if dyf is None: # Tf=0: exact derivative of y from process states
            dy=K*((x[nl-2] if nl>1 else 0)-x[nl-1])/T if nl>1 else None
            dyf=dy if dy is not None else 0.0
        D=kd*((drf-dyf) if p['dmode']=='err' else -dyf)
        I=x[nl+2] if ki!=0 else 0.0
        v=P+I+D;u=v;sat=0
        if p['lim']:
            if v>p['umax']:u=p['umax'];sat=1
            elif v<p['umin']:u=p['umin'];sat=1
        if ki!=0:
            if p['lim'] and p['aw']=='clamp': dI=0.0 if (sat and ((v>p['umax'] and e>0) or (v<p['umin'] and e<0))) else ki*e
            elif p['lim'] and p['aw']=='bc': dI=ki*e+(u-v)/p['Tt']
            else: dI=ki*e
        else: dI=0.0
        return u,v,y,r,dI,drf if Tf>0 else 0.0,dyf if Tf>0 else 0.0
    def hist(k,tt,cur):
        if L<=0:return cur
        q=(tt-L)/h
        if q<0:return 0.0
        i=int(q+1e-9);fr=q-i
        if i>=k:return uh[k]
        return uh[i]*(1-fr)+uh[i+1]*fr
    def f(x,t,k):
        u,v,y,r,dI,drf,dyf=ctrl(x,t)
        up=hist(k,t,u+dist(t)) 
        dx=[0.0]*(nl+3);inp=up
        for i in range(nl): dx[i]=(inp-x[i])/T;inp=x[i]
        if Tf>0: dx[nl]=drf;dx[nl+1]=dyf
        dx[nl+2]=dI;return dx
    x=[0.0]*(nl+3)
    if Tf>0: x[nl]=ref(0);x[nl+1]=0.0
    Y=[];U=[]
    for k in range(n+1):
        t=k*h;u,v,y,r,dI,_,__=ctrl(x,t);uh[k]=u+dist(t)
        if k%fine==0:Y.append(y);U.append(u)
        if k==n:break
        if abs(y)>1e6:Y+= [y]*(N+1-len(Y));U+=[u]*(N+1-len(U));break
        k1=f(x,t,k);x2=[a+h/2*b for a,b in zip(x,k1)];k2=f(x2,t+h/2,k);x3=[a+h/2*b for a,b in zip(x,k2)];k3=f(x3,t+h/2,k)
        x4=[a+h*b for a,b in zip(x,k3)];k4=f(x4,t+h,k);x=[a+h/6*(b+2*c+2*dd+e) for a,b,c,dd,e in zip(x,k1,k2,k3,k4)]
    return Y,U,H
def metrics(Y,U,p,dt):
    N=6000;ra=p['ra'];t=[k*dt for k in range(N+1)];r=[ra if tt>=p['tr'] else 0 for tt in t]
    i0=math.ceil(p['tr']/dt);i1=min(N,math.floor(p['td']/dt)) if (p['da']!=0 and p['td']>p['tr']) else N
    seg=Y[i0:i1+1];ymax=max(seg);ymin=min(seg)
    os_=max(0,((ymax-ra) if ra>0 else (ra-ymin))/abs(ra)*100)
    t10=t90=None
    for k in range(i0,i1+1):
        fr=Y[k]/ra
        if t10 is None and fr>=0.1:t10=t[k]
        if t90 is None and fr>=0.9:t90=t[k];break
    tr=(t90-t10) if (t10 is not None and t90 is not None) else None
    last=-1;band=0.02*abs(ra)
    for k in range(i0,i1+1):
        if abs(Y[k]-ra)>band:last=k
    ts=None if last==i1 else (0 if last<0 else t[last+1]-p['tr'])
    iae=sum(abs(r[k]-Y[k])*dt for k in range(N+1));umax=max(abs(x) for x in U)
    return dict(os=os_,tr=tr,ts=ts,iae=iae,umax=umax)
res=[]
for c in d:
    Y,U,H=sim(c['p']);yl=c['y']
    mask=[k for k in range(len(yl)) if abs(yl[k])<8 and abs(Y[k])<8]
    err=max(abs(yl[k]-Y[k]) for k in mask)
    m=metrics(Y,U,c['p'],H)
    res.append(dict(name=c['name'],ptype=c['p']['ptype'],max_err=err,lab=c['m'],ref=m))
    print(c['name'],'err %.2e'%err,'\n lab',{k:c['m'][k] for k in ['os','tr','ts','iae','umax']},'\n ref',m,flush=True)
json.dump(res,open('pidx_cmp.json','w'),indent=1)
