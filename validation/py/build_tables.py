import json,math
def f(x,d=3):
    if x is None:return '—'
    if isinstance(x,str):return x
    if isinstance(x,float) and math.isinf(x):return '∞'
    return f'{x:.{d}f}'
def e(x):
    if x==0:return '0'
    m,ex=f'{x:.1e}'.split('e');return f'{m}×10^{int(ex)}'
T={}
# ---- Table 1 step
S=json.load(open('step_cmp.json'))
sel=[(0.2,1),(0.5,2),(0.7,1),(1,1),(2,1)]
c2={(r['z'],r['w']):r for r in S if r['tol']==0.02};c5={(r['z'],r['w']):r for r in S if r['tol']==0.05}
Q=[('Delay time Td (s)','Delay time Td',3),('Rise time 0–100 % (s)','Rise time Tr 0-100',3),('Rise time 10–90 % (s)','Rise time Tr 10-90',3),('Peak time Tp (s)','Peak time Tp',3),
   ('Overshoot Mp (%)','Overshoot Mp',2),('Settling time ±2 % (s)','Settling time Ts',3),('Settling time ±5 % (s)','TS5',3),('Decay ratio','Decay ratio',4),('Oscillation period (s)','Oscillation period',3),
   ('IAE over [0, T]','IAE',4),('ISE over [0, T]','ISE',4),('ITAE over [0, T]','ITAE',4),('ITSE over [0, T]','ITSE',4)]
rows=[];maxrel={k:0 for k in sel};maxrelq={}
for lbl,key,d in Q:
    row=[lbl]
    for k in sel:
        r=c2[k]
        if key=='TS5': L=c5[k]['lab'].get('Settling time Ts');R=c5[k]['ref'].get('Settling time Ts')
        else: L=r['lab'].get(key);R=r['ref'].get(key)
        if key=='Overshoot Mp' and k[0]>=1: L=L;R=0.0
        if R is None or L is None: row.append('— / —' if R is None else f'{f(L,d)} / {f(R,d)}');continue
        row.append(f'{f(L,d)} / {f(R,d)}')
        if abs(R)>1e-9:
            rel=abs(L-R)/abs(R);maxrel[k]=max(maxrel[k],rel);maxrelq[lbl]=max(maxrelq.get(lbl,0),rel)
    rows.append(row)
rows.append(['Largest relative error']+[f'{100*maxrel[k]:.2f} %' for k in sel])
T['step']=dict(head=['Quantity']+[f'ζ = {z}, ωn = {w} rad/s (T = {c2[(z,w)]["T"]:.2f} s)' for z,w in sel],rows=rows,widths=[2.6]+[2.88]*5,maxrelq=maxrelq,
   maxrel=max(maxrel.values()))
# ---- Table 2 DC motor
D=json.load(open('dc_cmp.json'));rows=[]
def pz(p):
    re,im=p;return f'{re:.4f}' if abs(im)<1e-12 else f'{re:.4f} ± j{abs(im):.4f}'
for r in D:
    ps=sorted(r['ref_poles'],key=lambda z:(z[0],-z[1]));uniq=[];
    for p in ps:
        if p[1]<-1e-12:continue
        uniq.append(pz([0.0 if abs(p[0])<1e-12 else p[0],p[1]]))
    rows.append([f'{r["K"]:g}','; '.join(uniq),e(r['pole_err']),f'{r["lab_status"]} / {r["ref_status"]}',f'{r["routh_s1"]:.2f}',e(r['ymax_err']),f'{r["lab_peak"]:.5f} / {r["ref_peak"]:.5f}'])
T['dc']=dict(head=['K','Closed-loop poles (reference)','Max. pole error','Stability (lab / ref.)','Routh s¹ entry (6 − K)/3','Max. |y_lab − y_ref|, 0–24 s','Peak of y (lab / ref.)'],rows=rows,widths=[0.9,4.4,1.8,2.6,1.9,2.2,2.6],
   maxerr=max(r['ymax_err'] for r in D),maxpole=max(r['pole_err'] for r in D))
# ---- Table 3 antenna
A=json.load(open('ant_cmp.json'));rows=[]
def thf(x):
    if x in (None,'inf','Infinity') or (isinstance(x,float) and math.isinf(x)):return '∞'
    return f'{float(x):.2f}'
for r in A:
    ctrl='P' if r['Ki']==0 else 'PI'
    cfg=f'k = {r["k"]}, {ctrl} (Kp = {r["Kp"]:g}' + (f', Ki = {r["Ki"]:g})' if r['Ki'] else ')')+f', type {r["type"]}'
    rows.append([cfg,f'{r["input"]} ({r["T"]} s)',thf(r['ref_theory']),thf(r['lab_theory']),f'{r["ref_eEnd"]:.4f}',f'{r["lab_eEnd"]:.4f}',e(r['max_err'])])
T['ant']=dict(head=['Configuration','Reference input (phase length)','Theoretical e_ss (°)','Theory shown by lab (°)','Reference e at end of phase (°)','Lab e at end of phase (°)','Max. |e_lab − e_ref| (°)'],rows=rows,widths=[3.9,2.3,1.7,1.7,2.3,2.2,2.3],maxerr=max(r['max_err'] for r in A))
# ---- Table 4 PID lab
P=json.load(open('pid_cmp.json'));rows=[]
pn={'lag':'Lag 1/(s+1)','osc':'Oscillatory 4/(s²+1.6s+4)','dead':'Lag + dead time e^(−0.5s)/(s+1)'}
for r in P:
    L,R=r['lab'],r['ref'];div=L['diverge'] or R['diverge']
    def pr(a,b,d=1,scale=1,unit=''):
        if div:return ('diverges' if L['diverge'] else '—')+' / '+('diverges' if R['diverge'] else '—')
        fa=lambda v:'never' if v is None else f'{v*scale+0.0:.{d}f}'.replace('-0.0','0.0') if abs(v*scale)<0.05 and d==1 else ('never' if v is None else f'{v*scale:.{d}f}')
        return f'{fa(a)} / {fa(b)}'
    g=r['gains'];gs=f'Kp={g[0]:g}, Ki={g[1]:g}, Kd={g[2]:g}'
    pre=r['preset']
    rows.append([pn[r['plant']],f'{pre} ({gs})','—' if div else f'{r["max_err_aligned"]:.4f}',pr(L['ov'],R['ov'],1),pr(L['ts'],R['ts'],2),pr(L['ss'],R['ss'],1,100),pr(L['dmax'],R['dmax'],1,100),pr(L['ssd'],R['ssd'],1,100)])
nd=[r for r in P if not(r['lab']['diverge'] or r['ref']['diverge'])]
T['pid']=dict(head=['Process','Preset (gains)','Max. |y_lab − y_ref|','Overshoot % (lab / ref.)','Settling ±2 %, s (lab / ref.)','Offset before load % (lab / ref.)','Worst load deviation % (lab / ref.)','Offset after load % (lab / ref.)'],rows=rows,widths=[2.5,3.1,1.5,1.8,1.9,1.9,1.9,1.8])
# ---- Table 5 explorer
X=json.load(open('pidx_cmp.json'));rows=[]
for r in X:
    L,R=r['lab'],r['ref'];un=bool(L.get('unstable'))
    fa=lambda v,d:'—' if v is None else f'{v:.{d}f}'
    pt={'1':'1st order','2':'2nd order','3':'3rd order','d':'FOPDT'}[r['ptype']]
    if un: rows.append([r['name'],pt,'unstable / unstable','—','—','—','—','—'])
    else: rows.append([r['name'],pt,'—' if False else f'{r["max_err"]:.4f}',f'{fa(L["os"],2)} / {fa(R["os"],2)}',f'{fa(L["tr"],3)} / {fa(R["tr"],3)}',f'{fa(L["ts"],3)} / {fa(R["ts"],3)}',f'{L["iae"]:.4f} / {R["iae"]:.4f}',f'{L["umax"]:.3f} / {R["umax"]:.3f}'])
T['pidx']=dict(head=['Guided experiment','Process','Max. |y_lab − y_ref|','Overshoot % (lab / ref.)','Rise 10–90 %, s (lab / ref.)','Settling ±2 %, s (lab / ref.)','IAE (lab / ref.)','max |u| (lab / ref.)'],rows=rows,widths=[3.4,1.4,1.5,1.9,1.9,1.9,2.0,1.9])
for r in rows:
    if r[2].startswith('unstable'): r[2]='—';r[3]='unstable / unstable'
# ---- Table 6 FF
F=json.load(open('ff_cmp.json'));rows=[]
for r in F:
    C=r['cmp'];cell=lambda k:f'{C[k]["lab_iae"]:.3f} / {C[k]["ref_iae"]:.3f}'
    rows.append([r['name'],cell('ol'),cell('ff'),cell('fb'),cell('fbff'),f'{max(v["max_err"] for v in C.values()):.4f}'])
T['ff']=dict(head=['Preset','IAE open loop (lab / ref.)','IAE FF only (lab / ref.)','IAE FB only (lab / ref.)','IAE FB + FF (lab / ref.)','Max. |y_lab − y_ref| (all four)'],rows=rows,widths=[3.6,2.7,2.7,2.7,2.7,2.6])
json.dump(T,open('tables.json','w'),indent=1,ensure_ascii=False)
for k,v in T.items(): print(k,len(v['rows']),{kk:vv for kk,vv in v.items() if kk not in('rows','head','widths')})
print(T['pidx']['rows']); print(T['step']['rows'][-1])
