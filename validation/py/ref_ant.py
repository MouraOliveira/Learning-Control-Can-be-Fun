"""Antenna lab: tracking errors vs error-constant theory and a DOP853 reference (ant.json)."""
import json,numpy as np
from scipy.integrate import solve_ivp
d=json.load(open('ant.json'));A,V,Q=45,8,1.5;res=[]
for c in d:
    k,Kp,Ki=c['k'],c['Kp'],c['Ki']
    if k==1: th=[A/(1+Kp),np.inf,np.inf] if Ki==0 else [0,V/Ki,np.inf]
    else: th=[0,V/(Kp/2),np.inf] if Ki==0 else [0,0,Q/(Ki/2)]
    for m,p in enumerate(c['ph']):
        rf=[lambda t:A,lambda t:V*t,lambda t:Q*t*t/2][m]
        f=lambda t,s:[s[1],Kp*(rf(t)-s[0])+Ki*s[2]-k*s[0]-2*s[1],rf(t)-s[0]]
        t=np.array(p['t']);sol=solve_ivp(f,[0,p['T']],[0,0,0],t_eval=t,rtol=1e-12,atol=1e-12,method='DOP853')
        e_ref=np.array([rf(x) for x in t])-sol.y[0]
        res.append(dict(k=k,Kp=Kp,Ki=Ki,type=c['type'],input=p['n'],T=p['T'],lab_theory=c['theory'][m] if c['theory'] else None,
            ref_theory=th[m],lab_eEnd=p['eEnd'],ref_eEnd=float(e_ref[-1]),max_err=float(np.max(np.abs(np.array(p['e'])-e_ref)))))
        print(res[-1]['k'],res[-1]['Kp'],res[-1]['Ki'],res[-1]['input'],'%.1e'%res[-1]['max_err'])
json.dump(res,open('ant_cmp.json','w'),indent=1,default=str)
