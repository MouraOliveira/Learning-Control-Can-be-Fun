import json,math,os,numpy as np
SHIFT=int(os.environ.get('PID_SHIFT','0'))
out={}
# ---------------- PID lab reference with optional ZOH noise ----------------
def ref_pidlab(g,pl,sat,aw,noise=None,DT=0.005,h=1e-4):
    kp,ki,kd=g;T,T_SP,T_D,TAU=20.0,1.0,12.0,0.03;dist=-0.5
    n=int(round(T/h));nd=int(round(0.5/h));sub=int(round(DT/h))
    x=[0.0]*4;uh=[0.0]*(n+2)
    def ctrl(x,t,j):
        sp=1.0 if t>=T_SP-1e-12 else 0.0;y,v,I,z=x
        meas=y+(noise[j] if noise is not None else 0.0)
        e=sp-meas;D=(meas-z)/TAU;un=kp*e+I-kd*D;u=max(-3,min(3,un)) if sat else un
        s=sat and un!=u;dI=0.0 if (aw and s and np.sign(e)==np.sign(un)) else ki*e
        return u,dI,meas
    def f(x,t,ud,j):
        y,v,I,z=x;u,dI,meas=ctrl(x,t,j);d=dist if t>=T_D-1e-12 else 0.0;uf=ud if pl=='dead' else u
        if pl=='osc':dy=v;dv=4*(uf+d-y)-1.6*v
        else:dy=uf+d-y;dv=0.0
        return [dy,dv,dI,(meas-z)/TAU]
    Y=[];U=[]
    for k in range(n+1):
        t=k*h;j=min(k//sub,int(T/DT));u,_,_=ctrl(x,t,j);uh[k]=u
        if k%sub==0:Y.append(x[0]);U.append(u)
        if k==n:break
        def ud(tt):
            q=tt/h-nd
            if q<0:return 0.0
            i=int(q+1e-9);fr=q-i
            return uh[i]*(1-fr)+uh[min(i+1,k)]*fr if i<k else uh[k]
        k1=f(x,t,ud(t),j);x2=[a+h/2*b for a,b in zip(x,k1)];k2=f(x2,t+h/2,ud(t+h/2),j)
        x3=[a+h/2*b for a,b in zip(x,k2)];k3=f(x3,t+h/2,ud(t+h/2),j);x4=[a+h*b for a,b in zip(x,k3)];k4=f(x4,t+h,ud(t+h),j)
        x=[a+h/6*(b+2*c+2*d_+e) for a,b,c,d_,e in zip(x,k1,k2,k3,k4)];x[0]=max(-1e3,min(1e3,x[0]))
    return np.array(Y),np.array(U)
def seedseq(N):
    s=7;o=[]
    for _ in range(N):s=(s*16807)%2147483647;o.append((s/2147483647-.5)*.06)
    return o
res={}
labs={dt:json.load(open(f'pid2_{dt}.json')) for dt in ['0.005','0.0025','0.00125']}
L=labs['0.005']
# noise generator stats PID lab
nz=np.array(seedseq(4001));res['pid_noise_stats']=dict(mean=float(nz.mean()),std=float(nz.std()),rho1=float(np.corrcoef(nz[:-1],nz[1:])[0,1]),theory_std=0.06/math.sqrt(12))
def cmp_pid(c,DT,noise=None):
    Yr,Ur=ref_pidlab(c['g'],c['pl'],c['sat'],c['aw'],noise,DT)
    yl=np.array(c['y']);idx=np.arange(len(yl))*10;ya=Yr[np.minimum(idx+SHIFT,len(Yr)-1)]
    msk=(np.abs(yl)<8)&(np.abs(ya)<8)
    return float(np.max(np.abs(yl[msk]-ya[msk]))),Yr,Ur
# windup
res['pid_windup']=[]
for c in L[:4]:
    err,Yr,Ur=cmp_pid(c,0.005)
    idx=np.arange(len(c['y']))*10;yr=Yr[idx];peak=max(yr[20:240]);ovr=max(0,(peak-1)*100)
    res['pid_windup'].append(dict(pl=c['pl'],aw=c['aw'],err=err,ov_lab=c['m']['ov'],ov_ref=ovr,ts_lab=c['m']['ts']))
    print('windup',c['pl'],c['aw'],err,c['m']['ov'],ovr,flush=True)
# noise run (lag PID)
c=L[4];nzs=seedseq(int(20/0.005)+1)
err,Yr,Ur=cmp_pid(c,0.005,nzs)
ul=np.array(c['u']);ur=Ur[np.arange(len(ul))*10]
sel=slice(int(4/0.05),int(12/0.05))
res['pid_noise']=dict(err=err,ustd_lab=float(np.std(ul[sel])),ustd_ref=float(np.std(ur[sel])))
print('pid noise',res['pid_noise'],flush=True)
# step-size convergence dead PID
res['pid_conv']=[]
for dt,LL in labs.items():
    c=LL[5];err,_,_=cmp_pid(c,float(dt));res['pid_conv'].append(dict(DT=float(dt),err=err,ss=c['m']['ss'],dmax=c['m']['dmax']))
    print('conv',dt,err,c['m']['ss'],c['m']['dmax'],flush=True)
# unstable: time first |y|>8
def tcross(t,y,th=8):
    i=np.argmax(np.abs(y)>th);return float(t[i]) if np.abs(y[i])>th else None
res['pid_unstable']=[]
for c in L[6:8]:
    Yr,_=ref_pidlab(c['g'],c['pl'],c['sat'],c['aw'],None,0.005);tl=np.array(c['t']);tr=np.arange(len(Yr))*0.005
    res['pid_unstable'].append(dict(g=c['g'],t8_lab=tcross(tl,np.array(c['y'])),t8_ref=tcross(tr,Yr),div_lab=c['m']['diverge']))
    print('unst',res['pid_unstable'][-1],flush=True)
json.dump(res,open('extra_pid.json','w'),indent=1)
