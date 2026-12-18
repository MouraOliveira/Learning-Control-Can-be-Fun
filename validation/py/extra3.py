import json,math,numpy as np
def sim(p,N,noise=None,fine=10):
    H=p['tsim']/N;h=H/fine;n=N*fine
    nl=1 if p['ptype']=='d' else int(p['ptype']);K,T,L=p['K'],p['T'],(p['L'] if p['ptype']=='d' else 0.0)
    Tf=p['Tf'];kp,ki,kd=p['kp'],p['ki'],p['kd']
    ref=lambda t:p['ra'] if t>=p['tr']-1e-12 else 0.0
    dist=lambda t:p['da'] if (t>=p['td']-1e-12 and p['da']!=0) else 0.0
    uh=[0.0]*(n+2)
    def ctrl(x,t,j):
        y=K*x[nl-1];ym=y+(p['noise']*noise[min(j,N)] if noise is not None else 0.0);r=ref(t)
        rf,yf=x[nl],x[nl+1];drf=(r-rf)/Tf;dyf=(ym-yf)/Tf
        e=rf-yf;P=kp*e;D=kd*((drf-dyf) if p['dmode']=='err' else -dyf)
        I=x[nl+2] if ki!=0 else 0.0;v=P+I+D;u=v;sat=0
        if p['lim']:
            if v>p['umax']:u=p['umax'];sat=1
            elif v<p['umin']:u=p['umin'];sat=1
        if ki!=0:
            if p['lim'] and p['aw']=='clamp':dI=0.0 if (sat and ((v>p['umax'] and e>0) or (v<p['umin'] and e<0))) else ki*e
            elif p['lim'] and p['aw']=='bc':dI=ki*e+(u-v)/p['Tt']
            else:dI=ki*e
        else:dI=0.0
        return u,y,dI,drf,dyf
    def hist(k,tt,cur):
        if L<=0:return cur
        q=(tt-L)/h
        if q<0:return 0.0
        i=int(q+1e-9);fr=q-i
        return uh[k] if i>=k else uh[i]*(1-fr)+uh[i+1]*fr
    def f(x,t,k,j):
        u,y,dI,drf,dyf=ctrl(x,t,j);up=hist(k,t,u+dist(t));dx=[0.0]*(nl+3);inp=up
        for i in range(nl):dx[i]=(inp-x[i])/T;inp=x[i]
        dx[nl]=drf;dx[nl+1]=dyf;dx[nl+2]=dI;return dx
    x=[0.0]*(nl+3);x[nl]=ref(0);x[nl+1]=(p['noise']*noise[0] if noise is not None else 0.0)
    Y=[];U=[]
    for k in range(n+1):
        t=k*h;j=k//fine;u,y,*_=ctrl(x,t,j);uh[k]=u+dist(t)
        if k%fine==0:Y.append(y);U.append(u)
        if k==n:break
        if abs(y)>1e6:Y+=[y]*(N+1-len(Y));U+=[u]*(N+1-len(U));break
        k1=f(x,t,k,j);x2=[a+h/2*b for a,b in zip(x,k1)];k2=f(x2,t+h/2,k,j);x3=[a+h/2*b for a,b in zip(x,k2)];k3=f(x3,t+h/2,k,j)
        x4=[a+h*b for a,b in zip(x,k3)];k4=f(x4,t+h,k,j);x=[a+h/6*(b+2*c+2*d_+e) for a,b,c,d_,e in zip(x,k1,k2,k3,k4)]
    return np.array(Y),np.array(U)
res=json.load(open('extra_pid.json'))
A=json.load(open('pidx2_6k.json'));B=json.load(open('pidx2_12k.json'))
out={}
# noise generator stats
nz=(np.array(A[0]['ym'])-np.array(A[0]['y']))/A[0]['p']['noise']
out['gen']=dict(mean=float(nz.mean()),std=float(nz.std()),rho1=float(np.corrcoef(nz[:-1],nz[1:])[0,1]),n=len(nz))
out['noise']=[]
for c in A[:2]:
    nzc=(np.array(c['ym'])-np.array(c['y']))/c['p']['noise'];Yr,Ur=sim(c['p'],6000,nzc)
    yl=np.array(c['y']);ul=np.array(c['u']);s=slice(int(0.2*6000),int(0.5*6000))
    out['noise'].append(dict(name=c['name'],Tf=c['p']['Tf'],err=float(np.max(np.abs(yl-Yr))),ustd_lab=float(np.std(ul[s])),ustd_ref=float(np.std(Ur[s])),iae_lab=c['m']['iae'],
       iae_ref=float(np.sum(np.abs(np.where(np.arange(6001)*c['dt']>=c['p']['tr'],c['p']['ra'],0)-Yr))*c['dt'])))
    print(out['noise'][-1],flush=True)
# delay rounding
c=A[2];Yr,_=sim(c['p'],6000);dt=c['dt'];nd=round(c['p']['L']/dt)
out['delay']=dict(dt=dt,L=c['p']['L'],L_eff=nd*dt,err=float(np.max(np.abs(np.array(c['y'])-Yr))),iae_lab=c['m']['iae'])
t=np.arange(6001)*dt;out['delay']['iae_ref']=float(np.sum(np.abs(np.where(t>=c['p']['tr'],1,0)-Yr))*dt);print(out['delay'])
# convergence highP (no noise) N=6000 vs 12000 against fine reference
Yr,_=sim(A[3]['p'],12000,None,fine=10)
out['conv']=[]
for C,N in [(A[3],6000),(B[3],12000)]:
    yl=np.array(C['y']);yr=Yr[::12000//N];out['conv'].append(dict(N=N,dt=C['dt'],err=float(np.max(np.abs(yl-yr))),iae=C['m']['iae'],os=C['m']['os']))
t=np.arange(12001)*A[3]['p']['tsim']/12000;out['conv_ref_iae']=float(np.sum(np.abs(np.where(t>=1,1,0)-Yr))*A[3]['p']['tsim']/12000)
print(out['conv'],out['conv_ref_iae'])
# ultimate gain: growth rate of the oscillation and time at which |y-r| exceeds 2 and 5
from scipy.signal import find_peaks
c=A[4];Yr,_=sim(c['p'],6000);yl=np.array(c['y']);t=np.arange(6001)*c['dt']
def first(y,th):
    i=np.argmax(np.abs(y-1)>th);return float(t[i]) if abs(y[i]-1)>th else None
def rate(y):
    pk,_=find_peaks(y-1);tt=t[pk];a=(y-1)[pk];s=tt>20;return float(np.polyfit(tt[s],np.log(a[s]),1)[0])
r=np.roots(np.polymul([c['p']['Tf'],1],[1,3,3,1])+np.array([0,0,0,0,c['p']['Kp']]))
out['ult']=dict(t2_lab=first(yl,2),t2_ref=first(Yr,2),t5_lab=first(yl,5),t5_ref=first(Yr,5),rate_lab=rate(yl),rate_ref=rate(Yr),rate_theory=float(max(r.real)))
print(out['ult'])
res['pidx_extra']=out;json.dump(res,open('extra_pid.json','w'),indent=1)
