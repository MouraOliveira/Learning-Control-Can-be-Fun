"""General PID Explorer (conditioning technique) vs an independent reference.

The reference does not use the lab's u = Ks r + GFB ur - GFB2 y form. The controller is written in state space
(reference filter + PID with filter, both driven by the reference) and conditioned as in Hanus et al. (1987):
the states are updated with the realisable reference r_r = r + (ur - u)/D, where D is the direct gain from r to u.
Integration: classical RK4, step FINE times smaller than the laboratory's.
usage: ref_pidx.py [pidx.json] [pidx_cmp.json]"""
import json,sys
import numpy as np
FINE=10
def pmul(*a):
    r=np.array([1.])
    for x in a:r=np.polymul(r,x)
    return r
def ppow(p,n):return pmul(*([p]*n)) if n else np.array([1.])
def tf2ss(num,den):
    den=np.atleast_1d(np.array(den,float));num=np.atleast_1d(np.array(num,float))/den[0];den=den/den[0];n=len(den)-1
    num=np.r_[np.zeros(n+1-len(num)),num];D=num[0]
    A=np.zeros((n,n));B=np.zeros(n);C=num[1:]-D*den[1:]
    if n:A[0]=-den[1:];A[1:,:-1]=np.eye(n-1);B[0]=1
    return A,B,C,D
def controller(c):
    Kp,Ki,Kd,Tf,Tfr,af=[float(c[k]) for k in('Kp','Ki','Kd','Tf','Tfr','af')];n,nr=int(c['n']),int(c['nr'])
    GF=(ppow([af*Tf,1],n),ppow([Tf,1],n));GFR=(ppow([af*Tfr,1],nr),ppow([Tfr,1],nr))
    if Kd:C=(pmul([Kd,Kp,Ki],GF[0]),pmul([Tf,1],[1,0],GF[1])) if Ki else (pmul([Kd,Kp],GF[0]),pmul([Tf,1],GF[1]))
    elif Kp:C=(pmul([Kp,Ki],GF[0]),pmul([1,0],GF[1])) if Ki else (Kp*GF[0],GF[1])
    else:C=(Ki*pmul([af*Tf,1],GF[0]),pmul([1,0],GF[1]))
    return tf2ss(*GFR),tf2ss(*C)
def pick_fine(L,dt,fine):
    """Smallest refinement >= fine for which the delay is a whole number of reference steps."""
    for f in range(fine,60*fine):
        if abs(L*f/dt-round(L*f/dt))<1e-7:return f
    raise ValueError('no suitable step for this delay')
def simulate(cfg,N,dt,aw=True,fine=FINE,noise=None):
    fine=pick_fine(max(0.,cfg['proc']['delay']),dt,fine)
    pr=cfg['proc'];s=cfg['sig'];act=cfg['act'];h=dt/fine;M=(N-1)*fine
    Ap,Bp,Cp,Dp=tf2ss(pr['num'][::-1],pr['den'][::-1]);assert abs(Dp)<1e-12
    (Ar,Br,Cr,Dr),(Ac,Bc,Cc,Dc)=controller(cfg['ctl']);D=Dc*Dr
    np_,nr_,nc=len(Bp),len(Br),len(Bc);a,b=np_,np_+nr_;nx=b+nc
    lo,hi=(min(act['lo'],act['hi']),max(act['lo'],act['hi'])) if act['on'] else (-np.inf,np.inf)
    # u = Cu x + D r - Dc*noise ; linear part of dx/dt
    Cu=np.r_[-Dc*Cp,Dc*Cr,Cc];A=np.zeros((nx,nx));A[:a,:a]=Ap;A[a:b,a:b]=Ar;A[b:,:a]=-np.outer(Bc,Cp);A[b:,a:b]=np.outer(Bc,Cr);A[b:,b:]=Ac
    Bref=np.r_[np.zeros(a),Br,Bc*Dr];Bn=np.r_[np.zeros(b),-Bc];Bu=np.r_[Bp,np.zeros(nr_+nc)]
    r=float(s['r']);d=float(s['d']);td=float(s['td']);L=max(0.,pr['delay']);m=int(round(L/h))
    assert abs(m*h-L)<1e-9,'delay must be a multiple of the reference step'
    ktd=int(np.ceil(td/h-1e-6))
    uh=np.zeros(M+2);Y=np.empty(N);U=np.empty(N);UR=np.empty(N);x=np.zeros(nx);inv=1/D if aw else 0.
    def ctl(x,nv):
        u=Cu@x+D*r-Dc*nv;return u,min(hi,max(lo,u))
    def f(x,nv,up):
        u,ur=ctl(x,nv);return A@x+Bref*(r+(ur-u)*inv)+Bn*nv+Bu*(ur+up[1] if up[0] is None else up[0]+up[1])
    for k in range(M+1):
        nv=0. if noise is None else noise[min(k//fine,N-1)]
        u,ur=ctl(x,nv);uh[k]=ur
        if k%fine==0:i=k//fine;Y[i]=Cp@x[:a];U[i]=u;UR[i]=ur
        if k==M:break
        if m==0:dd=d if k>=ktd else 0.;q1=q2=q3=(None,dd)
        else:
            j=k-m;dd=d if j>=ktd else 0.
            if j<0:q1=q2=q3=(0.,0.)
            else:q1=(uh[j],dd);q3=(uh[j+1],dd);q2=(.5*(uh[j]+uh[j+1]),dd)
        k1=f(x,nv,q1);k2=f(x+h/2*k1,nv,q2);k3=f(x+h/2*k2,nv,q2);k4=f(x+h*k3,nv,q3);x=x+h/6*(k1+2*k2+2*k3+k4)
        if not np.all(np.abs(x)<1e9):Y[k//fine+1:]=np.nan;U[k//fine+1:]=np.nan;UR[k//fine+1:]=np.nan;break
    return Y,U,UR,D
def metrics(y,c,N,dt):
    """The laboratory's own index definitions (function metricsOf)."""
    R=c['sig']['r'];i=max(0,min(N,int(np.ceil((c['sig']['td']-1e-12)/dt))));o={}
    if R and i>2:
        z=y[:i]/R;p=int(np.argmax(z));o['os']=max(0.,z[p]-1)*100
        a,b=np.nonzero(z>=.1)[0],np.nonzero(z>=.9)[0];o['tr']=(b[0]-a[0])*dt if len(a) and len(b) else None
        w=np.nonzero(np.abs(z-1)>.02)[0];l=w[-1] if len(w) else -1;o['ts']=(l+1)*dt if l<i-1 else None
        o['iaeR']=float(np.abs(R-y[:i]).sum()*dt)
    if i<N-1:o['iaeD']=float(np.abs(R-y[i:]).sum()*dt);o['maxDev']=float(np.abs(R-y[i:]).max())
    o['ess']=float(R-y[-1]);return o
if __name__=='__main__':
    src=sys.argv[1] if len(sys.argv)>1 else 'pidx.json';out=sys.argv[2] if len(sys.argv)>2 else 'pidx_cmp.json';res=[]
    g=lambda x:'-' if x is None else f'{x:.4f}'
    for c in json.load(open(src)):
        N,dt=c['N'],c['dt'];yl,ul,url=(np.array(c[k],float) for k in('yt','u','ur'));noise=None
        noisy=c['cfg']['sig']['noise']>0
        if noisy:noise=np.array(c['y'])-yl
        Y,U,UR,D=simulate(c['cfg'],N,dt,noise=noise);Yq=Y if not noisy else simulate(c['cfg'],N,dt)[0];URq=simulate(c['cfg'],N,dt)[2] if noisy else UR
        r=dict(name=c['name'],dt=dt,N=N,Ks=c['Ks'],Ks_ref=D,max_dy=float(np.nanmax(np.abs(yl-Y))),max_du=float(np.nanmax(np.abs(ul-U))),max_dur=float(np.nanmax(np.abs(url-UR))),
            lab=c['m'],ref=metrics(Yq,c['cfg'],N,dt),umax_lab=float(np.abs(ul).max()),umax_ref=float(np.nanmax(np.abs(U))),urmax_lab=float(np.abs(url).max()),urmax_ref=float(np.nanmax(np.abs(UR))),banner=c['banner'],limited=c['limited'])
        if noisy:r['rms_lab']=float(np.sqrt(np.mean((url-np.array(c['clean']['ur']))**2)));r['rms_ref']=float(np.sqrt(np.mean((UR-URq)**2)))
        if c['naiveShown']:
            Yn,Un,_,_=simulate(c['cfg'],N,dt,aw=False);r['naive_dy']=float(np.abs(np.array(c['yn'])-Yn).max());r['naive_lab']=c['mn'];r['naive_ref']=metrics(Yn,c['cfg'],N,dt)
        res.append(r);a,b=r['lab'],r['ref']
        print(f"{r['name'][:34]:34s} dy {r['max_dy']:.1e} du {r['max_du']:.1e} | "+' '.join(f"{k} {g(a.get(k))}/{g(b.get(k))}" for k in('os','tr','ts','iaeR','iaeD'))+f" u {r['umax_lab']:.3f}/{r['umax_ref']:.3f}"+(f" rms {r['rms_lab']:.4f}/{r['rms_ref']:.4f}" if noisy else '')+(f" naive dy {r['naive_dy']:.1e} OS {r['naive_lab'].get('os',0):.2f}/{r['naive_ref'].get('os',0):.2f}" if 'naive_dy' in r else ''),flush=True)
    json.dump(res,open(out,'w'),indent=1)
