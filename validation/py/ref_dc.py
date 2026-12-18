"""DC-motor lab: poles, stability status and step response vs exact results (dc.json, dc2.json)."""
import json,numpy as np
from scipy import signal
def cmp(fn):
    d=json.load(open(fn));res=[]
    for K,v in d.items():
        K=float(K);lab=[complex(a,b) for a,b in v['roots']];ref=np.roots([1,3,2,K])
        pe=float(max(min(abs(p-q) for q in lab) for p in ref))
        a=np.array(v['step']);t=a[:,0];yl=a[:,1];_,yr=signal.step(signal.lti([K],[1,3,2,K]),T=t)
        refst='stable' if K<6-1e-9 else ('critical' if abs(K-6)<1e-9 else 'unstable')
        res.append(dict(K=K,ref_poles=[[float(z.real),float(z.imag)] for z in ref],lab_poles=v['roots'],pole_err=pe,
            lab_status=['stable','critical','unstable'][v['status']],ref_status=refst,ymax_err=float(np.max(np.abs(yl-yr))),
            lab_peak=float(yl.max()),ref_peak=float(yr.max()),routh_s1=(6-K)/3))
    return res
r=cmp('dc.json');json.dump(r,open('dc_cmp.json','w'),indent=1)
r2=cmp('dc2.json');json.dump(r2,open('dc2_cmp.json','w'),indent=1)
for x in r+r2: print('K=%.4f pole err %.1e  y err %.1e  %s/%s'%(x['K'],x['pole_err'],x['ymax_err'],x['lab_status'],x['ref_status']))
