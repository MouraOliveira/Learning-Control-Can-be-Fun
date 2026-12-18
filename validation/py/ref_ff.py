import json,math,sys
d=json.load(open('ff.json'))
def dist(t,p):
    A=p['A'];ty=p['dtype']
    if ty=='step':return A if t>=5-1e-9 else 0.0
    if ty=='pulse':return A if (t>=5-1e-9 and t<25-1e-9) else 0.0
    if ty=='ramp':return 0.0 if t<5 else min(A,A*(t-5)/20)
    if ty=='sine':return 0.0 if t<5 else A*math.sin(2*math.pi*(t-5)/p['Pd'])
    raise ValueError
def sim(p,ff,fb,h=0.002):
    mx=max
    Kpm=mx(p['Kp']*(1+p['eKp']/100),.05);Tpm=mx(p['tp']*(1+p['eTp']/100),.05);Thpm=mx(p['thp']+p['eThp'],0)
    Kdm=mx(p['Kd']*(1+p['eKd']/100),.05);Tdm=mx(p['td']*(1+p['eTd']/100),.05);Thdm=mx(p['thd']+p['eThd'],0)
    thff=mx(Thdm-Thpm,0);dyn=p['fft']=='dyn';rr=Tpm/Tdm;T=p['T'];n=int(round(T/h))
    Kp,tp,thp,Kd,td,thd=p['Kp'],p['tp'],p['thp'],p['Kd'],p['td'],p['thd']
    uh=[0.0]*(n+2);oh=[0.0]*(n+2)
    def hist(H,k,tt,delay,cur):
        if delay<=0:return cur
        q=(tt-delay)/h
        if q<0:return 0.0
        i=int(q+1e-9);fr=q-i
        if i>=k: return H[k]
        return H[i]*(1-fr)+H[i+1]*fr
    def sig(x,t,k):
        xp,xd,w,I=x
        m=Kdm/Kpm*dist(t-p['mD'],p) if t-p['mD']>=0 else 0.0
        opre=rr*m+(1-rr)*w if dyn else m
        o=hist(oh,k,t,thff,opre) if dyn else m
        uff=-o*(1+p['gE']/100) if ff else 0.0
        y=xp+xd;e=-y;ufb=p['Kc']*e+I if fb else 0.0
        un=uff+ufb;u=max(-p['um'],min(p['um'],un))
        return m,opre,u,un,e
    def f(x,t,k):
        xp,xd,w,I=x;m,opre,u,un,e=sig(x,t,k)
        ud=hist(uh,k,t,thp,u)
        dtot=lambda tt:(dist(tt,p)+(p['Au'] if tt>=T/2-1e-9 else 0.0)) if tt>=0 else 0.0
        dd=dtot(t-thd)
        dI=(p['Kc']/p['Ti']*e+(u-un)/(p['Ti']*.5)) if fb else 0.0
        return (( Kp*ud-xp)/tp,(Kd*dd-xd)/td,(m-w)/Tdm if dyn else 0.0,dI)
    x=(0.0,0.0,0.0,0.0);iae=0.0;pk=0.0;Y=[]
    sub=int(round(0.05/h))
    for k in range(n+1):
        t=k*h;m,opre,u,un,e=sig(x,t,k);uh[k]=u;oh[k]=opre
        y=x[0]+x[1]
        if k%sub==0:Y.append(y)
        if k==n:break
        k1=f(x,t,k);x2=tuple(a+h/2*b for a,b in zip(x,k1));k2=f(x2,t+h/2,k)
        x3=tuple(a+h/2*b for a,b in zip(x,k2));k3=f(x3,t+h/2,k);x4=tuple(a+h*b for a,b in zip(x,k3));k4=f(x4,t+h,k)
        xn=tuple(a+h/6*(b+2*c+2*dd_+e_) for a,b,c,dd_,e_ in zip(x,k1,k2,k3,k4))
        yn=xn[0]+xn[1]
        iae+=h*(abs(y)+abs(yn))/2;pk=max(pk,abs(yn));x=xn
    return dict(iae=iae,pk=pk,Y=Y)
if __name__=='__main__':
    combos=[('ol',0,0),('ff',1,0),('fb',0,1),('fbff',1,1)];res=[]
    for c in d:
        row={'name':c['name'],'p':c['p'],'cmp':{}}
        for nme,a,b in combos:
            r=sim(c['p'],a,b);L=c['r'][nme]
            Yl=L['Y'];Yr=r['Y'];m=min(len(Yl),len(Yr)-1)
            e_al=max(abs(Yl[k]-Yr[k+1]) for k in range(m))
            row['cmp'][nme]=dict(lab_iae=L['iae'],ref_iae=r['iae'],lab_pk=L['pk'],ref_pk=r['pk'],max_err=e_al)
        res.append(row);print(row['name'],{k:(round(v['lab_iae'],3),round(v['ref_iae'],3),round(v['lab_pk'],3),round(v['ref_pk'],3),'%.1e'%v['max_err']) for k,v in row['cmp'].items()},flush=True)
    json.dump(res,open('ff_cmp.json','w'),indent=1)
