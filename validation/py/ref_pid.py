import json,numpy as np,math,os
SHIFT=int(os.environ.get('PID_SHIFT','0'))
d=json.load(open('pid.json'))
T,T_SP,T_D,TAU=20.0,1.0,12.0,0.03
def ref(c,h=1e-4):
    kp,ki,kd=c['g'];pl=c['pl'];sat=c['sat'];aw=c['aw'];dist=-0.5
    n=int(round(T/h));nd=int(round(0.5/h))
    # states: y, v, I, z (z: lowpass of y, D = (y-z)/TAU = s/(TAU s+1) y)
    x=np.zeros(4);uh=np.zeros(n+2)
    def ctrl(x,t):
        sp=1.0 if t>=T_SP-1e-12 else 0.0
        y,v,I,z=x;e=sp-y;D=(y-z)/TAU
        un=kp*e+I-kd*D;u=max(-3,min(3,un)) if sat else un
        s=sat and un!=u
        dI=0.0 if (aw and s and np.sign(e)==np.sign(un)) else ki*e
        return u,dI,D
    def f(x,t,ud):
        y,v,I,z=x;u,dI,D=ctrl(x,t);d=dist if t>=T_D-1e-12 else 0.0
        uf=ud if pl=='dead' else u
        if pl=='osc': dy=v;dv=4*(uf+d-y)-1.6*v
        else: dy=(uf+d-y);dv=0.0
        return np.array([dy,dv,dI,(y-z)/TAU])
    ys=[];ts=[]
    for k in range(n+1):
        t=k*h
        if k%50==0: ts.append(t);ys.append(x[0])
        uh[k]=ctrl(x,t)[0]
        if k==n:break
        def udel(tt):
            q=(tt)/h-nd
            if q<0:return 0.0
            i=int(q);fr=q-i
            return uh[i]*(1-fr)+uh[min(i+1,k)]*fr if i<k else uh[k]
        k1=f(x,t,udel(t));k2=f(x+h/2*k1,t+h/2,udel(t+h/2));k3=f(x+h/2*k2,t+h/2,udel(t+h/2));k4=f(x+h*k3,t+h,udel(t+h))
        x=x+h/6*(k1+2*k2+2*k3+k4)
        x[0]=max(-1e3,min(1e3,x[0]))
    return np.array(ts),np.array(ys)
def metrics(t,y):
    DT=0.005;s=round(T_SP/(DT*10));e=round(T_D/(DT*10));n=len(t)
    t10=t90=None;peak=0
    for k in range(s,e):
        if t10 is None and y[k]>=.1:t10=t[k]
        if t90 is None and y[k]>=.9:t90=t[k]
        peak=max(peak,y[k])
    ov=max(0,(peak-1)*100);ts=None
    for k in range(e-1,s-1,-1):
        if abs(y[k]-1)>.02: ts=t[min(k+1,e-1)]-T_SP;break
    if ts is None: ts=0
    settled=abs(y[e-1]-1)<=.02
    ss=1-np.mean(y[e-20:e]);dmax=max(abs(y[k]-y[e-1]) for k in range(e,n));ssd=1-np.mean(y[n-20:])
    div=bool(np.any(np.abs(y)>8))
    return dict(rise=(t90-t10) if (t10 is not None and t90 is not None) else None,ov=ov,ts=ts if settled else None,ss=ss,dmax=dmax,ssd=ssd,diverge=div)
res=[]
for c in d:
    tr5,yr5=ref(c);yl=np.array(c['y']);idx=np.arange(len(yl))*10
    tr,yr=tr5[idx],yr5[idx]                           # lab sample instants (every 50 ms)
    ya=yr5[np.minimum(idx+SHIFT,len(yr5)-1)]          # SHIFT=1 only for the old Euler version, which stored y(t_k + 5 ms) at t_k
    mask=(np.abs(yl)<8)&(np.abs(yr)<8);err=float(np.max(np.abs(yl[mask]-yr[mask])))
    mask=(np.abs(yl)<8)&(np.abs(ya)<8);err_al=float(np.max(np.abs(yl[mask]-ya[mask])))
    mr=metrics(tr,yr)
    res.append(dict(plant=c['pl'],preset=c['n'],gains=c['g'],sat=c['sat'],aw=c['aw'],max_err=err,max_err_aligned=err_al,lab=c['m'],ref=mr))
    print(c['pl'],c['n'],'maxerr=%.2e aligned=%.2e'%(err,err_al),'\n  lab',{k:(round(v,4) if isinstance(v,float) else v) for k,v in c['m'].items() if k!='rough'},'\n  ref',{k:(round(v,4) if isinstance(v,float) else v) for k,v in mr.items()},flush=True)
json.dump(res,open('pid_cmp.json','w'),indent=1)
