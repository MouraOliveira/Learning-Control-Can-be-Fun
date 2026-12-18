import json,numpy as np,math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'extra.py')).read().split('res={}')[0])
res=json.load(open('extra_pid.json'))
h=1.25e-4;Yr,_=ref_pidlab([3,1.5,0.8],'dead',False,True,None,0.00125,h)
tr=np.arange(len(Yr))*0.00125
conv=[]
for dt in ['0.005','0.0025','0.00125']:
    c=json.load(open(f'pid2_{dt}.json'))[5];y=np.array(c['y']);t=np.array(c['t']);DT=float(dt)
    yr=Yr[np.minimum(np.round((t+SHIFT*DT)/0.00125).astype(int),len(Yr)-1)]
    s5=t<=5;e5=float(np.max(np.abs(y[s5]-yr[s5])))
    s=(t>=10)&(t<12);conv.append(dict(DT=DT,err5=e5,p2p=float(y[s].max()-y[s].min())))
s=(tr>=10)&(tr<12);res['pid_conv']=dict(rows=conv,p2p_ref=float(Yr[s].max()-Yr[s].min()))
print(res['pid_conv'])
# ---------------- FF ----------------
import ref_ff as R
def ff_ref_noise(p,ff,fb,g1,g2,dtl=0.05,h=0.002):
    # same as R.sim but with ZOH noise sequences on dm and on y measurement
    import types
    mx=max;Kpm=mx(p['Kp']*(1+p['eKp']/100),.05);Tpm=mx(p['tp']*(1+p['eTp']/100),.05);Thpm=mx(p['thp']+p['eThp'],0)
    Kdm=mx(p['Kd']*(1+p['eKd']/100),.05);Tdm=mx(p['td']*(1+p['eTd']/100),.05);Thdm=mx(p['thd']+p['eThd'],0)
    thff=mx(Thdm-Thpm,0);dyn=p['fft']=='dyn';rr=Tpm/Tdm;T=p['T'];n=int(round(T/h));sub=int(round(dtl/h))
    Kp,tp,thp,Kd,td,thd=p['Kp'],p['tp'],p['thp'],p['Kd'],p['td'],p['thd']
    uh=[0.0]*(n+2);oh=[0.0]*(n+2);NN=len(g1)
    def hist(H,k,tt,delay,cur):
        if delay<=0:return cur
        q=(tt-delay)/h
        if q<0:return 0.0
        i=int(q+1e-9);fr=q-i
        return H[k] if i>=k else H[i]*(1-fr)+H[i+1]*fr
    def dfun(tt):return R.dist(tt,p) if tt>=0 else 0.0
    def sig(x,t,k,j):
        xp,xd,w,I=x
        # lab: measured value = delayed d sample + noise sample j (held)
        m=Kdm/Kpm*(dfun(j*dtl-p['mD'])+p['nFF']*g1[min(j,NN-1)])
        opre=rr*m+(1-rr)*w if dyn else m
        o=hist(oh,k,t,thff,opre) if dyn else m
        uff=-o*(1+p['gE']/100) if ff else 0.0
        y=xp+xd;e=-(y+p['nFB']*g2[min(j,NN-1)]);ufb=p['Kc']*e+I if fb else 0.0
        un=uff+ufb;u=max(-p['um'],min(p['um'],un));return m,opre,u,un,e
    def f(x,t,k,j):
        xp,xd,w,I=x;m,opre,u,un,e=sig(x,t,k,j);ud=hist(uh,k,t,thp,u)
        dd=(dfun(t-thd)+(p['Au'] if t-thd>=T/2-1e-9 else 0.0)) if t-thd>=0 else 0.0
        dI=(p['Kc']/p['Ti']*e+(u-un)/(p['Ti']*.5)) if fb else 0.0
        return ((Kp*ud-xp)/tp,(Kd*dd-xd)/td,(m-w)/Tdm if dyn else 0.0,dI)
    x=(0.0,)*4;Y=[];U=[]
    for k in range(n+1):
        t=k*h;j=k//sub;m,opre,u,un,e=sig(x,t,k,j);uh[k]=u;oh[k]=opre
        if k%sub==0:Y.append(x[0]+x[1]);U.append(u)
        if k==n:break
        k1=f(x,t,k,j);x2=tuple(a+h/2*b for a,b in zip(x,k1));k2=f(x2,t+h/2,k,j);x3=tuple(a+h/2*b for a,b in zip(x,k2));k3=f(x3,t+h/2,k,j)
        x4=tuple(a+h*b for a,b in zip(x,k3));k4=f(x4,t+h,k,j);x=tuple(a+h/6*(b+2*c+2*d_+e_) for a,b,c,d_,e_ in zip(x,k1,k2,k3,k4))
    return np.array(Y),np.array(U)
F={dt:json.load(open(f'ff2_{dt}.json')) for dt in ['.05','.025','.0125']}
# convergence preset 7 (no noise): IAE vs reference
p7=F['.05']['p7']['p'];r7=R.sim(p7,1,0,0.001);r7b=R.sim(p7,1,1,0.001)
res['ff_conv']=dict(ref_ff=r7['iae'],ref_fbff=r7b['iae'],rows=[dict(dt=float(dt),ff=F[dt]['p7']['ff']['iae'],fbff=F[dt]['p7']['fbff']['iae']) for dt in F])
print(res['ff_conv'])
# noise preset 9
D=F['.05'];p9=D['p9']['p'];g1=D['g1'];g2=D['g2'];rows=[]
for k,(a,b) in {'ff':(1,0),'fb':(0,1),'fbff':(1,1)}.items():
    Yr,Ur=ff_ref_noise(p9,a,b,g1,g2);Yl=np.array(D['p9'][k]['Y']);Ul=np.array(D['p9'][k]['U'])
    m=min(len(Yl),len(Yr)-1);err=float(np.max(np.abs(Yl[:m]-Yr[1:m+1])))
    iae_r=float(np.sum(np.abs(Yr[1:m+1]))*0.05)
    rows.append(dict(cfg=k,err=err,iae_lab=D['p9'][k]['iae'],iae_ref=iae_r,ustd_lab=float(np.std(Ul)),ustd_ref=float(np.std(Ur[:m]))))
    print('ff noise',rows[-1],flush=True)
g=np.array(g1);res['ff_noise']=dict(rows=rows,gen=dict(mean=float(g.mean()),std=float(g.std()),rho1=float(np.corrcoef(g[:-1],g[1:])[0,1]),n=len(g)))
json.dump(res,open('extra_pid.json','w'),indent=1)
