import json,numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
def y(t,z,w):
    if z<.9999: k=np.sqrt(1-z*z);return 1-np.exp(-z*w*t)*(np.cos(w*k*t)+z/k*np.sin(w*k*t))
    if z<1.0001: return 1-(1+w*t)*np.exp(-w*t)
    s=w*np.sqrt(z*z-1);a=z*w-s;b=z*w+s;return 1-(b*np.exp(-a*t)-a*np.exp(-b*t))/(b-a)
def first_cross(z,w,lv,T):
    t=np.linspace(0,T,200001);v=y(t,z,w);i=np.argmax(v>=lv);return brentq(lambda x:y(x,z,w)-lv,t[i-1],t[i])
def settle(z,w,tol,T):
    t=np.linspace(0,T,400001);v=np.abs(1-y(t,z,w))>tol;idx=np.where(v)[0]
    if len(idx)==0:return 0.
    i=idx[-1]
    if i==len(t)-1: return None
    g=lambda x:abs(1-y(x,z,w))-tol;return brentq(g,t[i],t[i+1])
d=json.load(open('step.json'));res=[]
num=lambda s:None if s.strip().startswith('—') else float(s.replace('s','').replace('%','').strip())
for c in d:
    z,w,tol,T=c['z'],c['w'],c['tol'],c['Th'];lab={r[0].split('|')[0]+('' if 'Rise' not in r[0] else (' 10-90' if '10 →' in r[0] else ' 0-100')):num(r[2]) for r in c['rows']}
    lab.update({k:float(v) for k,v in c['it']})
    ref={}
    ref['Delay time Td']=first_cross(z,w,.5,T)
    ref['Rise time Tr 0-100']=first_cross(z,w,1,T) if z<1 else None
    ref['Rise time Tr 10-90']=first_cross(z,w,.9,T)-first_cross(z,w,.1,T)
    if z<1:
        k=np.sqrt(1-z*z);wd=w*k;Mp=np.exp(-np.pi*z/k)
        ref['Peak time Tp']=np.pi/wd;ref['Overshoot Mp']=100*Mp;ref['Decay ratio']=Mp**2;ref['Oscillation period']=2*np.pi/wd
    else: ref['Peak time Tp']=None;ref['Overshoot Mp']=0.;ref['Decay ratio']=None;ref['Oscillation period']=None
    ref['Settling time Ts']=settle(z,w,tol,T)
    ref['Steady-state error']=1-y(T,z,w)
    f={'IAE':lambda t:abs(1-y(t,z,w)),'ISE':lambda t:(1-y(t,z,w))**2,'ITAE':lambda t:t*abs(1-y(t,z,w)),'ITSE':lambda t:t*(1-y(t,z,w))**2}
    for kk,fn in f.items(): ref[kk]=quad(fn,0,T,limit=500,points=None)[0]
    # infinite-horizon ISE closed form: (1+4z^2)/(4 z w)
    ref['ISE_inf']=(1+4*z*z)/(4*z*w)
    res.append({'z':z,'w':w,'tol':tol,'T':T,'lab':lab,'ref':ref})
json.dump(res,open('step_cmp.json','w'),indent=1)
for r in res:
    print(r['z'],r['w'],r['tol'],'T=',round(r['T'],2))
    for k,v in r['ref'].items():
        L=r['lab'].get(k);print(f"   {k:22s} lab={L} ref={v if v is None else round(v,5)}")
