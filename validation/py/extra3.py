"""General PID Explorer: growth rate near the stability limit, delay rounding and noise statistics."""
import json
import numpy as np
A={c['name']:c for c in json.load(open('pidx2.json'))};R={r['name']:r for r in json.load(open('pidx2_cmp.json'))}
B={c['name']:c for c in json.load(open('pidx.json'))};out={}
def growth(c,off,t0):
    y=np.array(c['yt'],float)-off;dt=c['dt'];i=np.arange(1,len(y)-1);a=abs(y)
    pk=i[(a[1:-1]>=a[:-2])&(a[1:-1]>a[2:])];pk=pk[pk*dt>t0];return float(np.polyfit(pk*dt,np.log(a[pk]),1)[0])
out['growth']=[dict(Kp=K,dt=A[f'ult_{K:g}']['dt'],lab=growth(A[f'ult_{K:g}'],K/(1+K),15),theory=-1+.5*K**(1/3)) for K in(7.5,8.,8.5)]
c=A['delay_nonmult'];r=R['delay_nonmult'];t=lambda m:m['iaeR']+m['iaeD']
out['delay']=dict(L=c['cfg']['proc']['delay'],L_eff=c['Ld']*c['dt'],max_dy=r['max_dy'],iae_lab=t(r['lab']),iae_ref=t(r['ref']))
c=B['Noise amplification by the D-term'];nz=(np.array(c['y'])-np.array(c['yt']))/c['cfg']['sig']['noise'];z=nz[::2]
out['gen']=dict(mean=float(z.mean()),std=float(z.std()),rho1=float(np.corrcoef(z[:-1],z[1:])[0,1]),n=len(z))
res=json.load(open('extra_pid.json'));res['pidx_extra']=out;json.dump(res,open('extra_pid.json','w'),indent=1);print(json.dumps(out,indent=1))
