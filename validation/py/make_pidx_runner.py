"""Builds standalone Node scripts from the PID Explorer HTML (its code is wrapped in a closure).
usage: make_pidx_runner.py <pid-explorer.html> <outdir>"""
import sys,os
s=open(sys.argv[1]).read();out=sys.argv[2]
a=s.find('/* ---------- seeded Gaussian');b=s.find("$('newNoise')")
c=s.find('/* ---------- simulation');e=s.find('const f=(x,d=2',c)
i=s.find('const DEFAULTS');j=s.find('const SELECTS')
k=s.find('const SCEN=');l=s.find('];',k)+2
assert min(a,b,c,e,i,j,k)>0,'PID Explorer layout changed; update make_pidx_runner.py'
base=s[a:b]+'\n'+s[i:j]+'\n'+s[c:e]+'\n'+s[k:l]+'''
function P(cfg){const p=Object.assign({},DEFAULTS,cfg);p.T=Math.max(p.T,1e-3);p.Tt=Math.max(p.Tt,1e-3);
 p.tr=0.05*p.tsim>1?1:0.05*p.tsim;p.td=p.dtp/100*p.tsim;p.kp=p.enP?p.Kp:0;p.ki=p.enI?p.Ki:0;p.kd=p.enD?p.Kd:0;return p}
'''
main='''
const cases=[['Default settings',{}]].concat(SCEN.map(x=>[x[0],x[1]])).concat([['Ultimate gain check (Kp = 8)',{ptype:'3',enI:false,enD:false,Kp:8,tsim:60,da:0}]]);
const out=cases.filter(c=>!(c[1].noise>0)).map(([n,cfg])=>{const p=P(cfg);const S=simulate(p);const m=metrics(S,p);
 return{name:n,p,m,y:Array.from(S.y),u:Array.from(S.u),dt:S.dt}});
console.log(JSON.stringify(out));
'''
extra='''
const cases=[
 ['noise_D_Tf0.1',{ptype:'3',Kp:3,Ki:1,Kd:2,Tf:0.1,noise:0.01}],
 ['noise_Tf0.6',{ptype:'3',Kp:3,Ki:1,Kd:2,Tf:0.6,noise:0.01}],
 ['delay_round',{ptype:'d',T:1,L:1,Kp:1,Ki:0.6,enD:false,tsim:7,da:0}],
 ['highP',{ptype:'3',enI:false,enD:false,Kp:6}],
 ['ultimate',{ptype:'3',enI:false,enD:false,Kp:8,tsim:60,da:0}]];
const out=cases.map(([n,cfg])=>{const p=P(cfg);const S=simulate(p);const m=metrics(S,p);
 return{name:n,p,m,y:Array.from(S.y),ym:Array.from(S.ym),u:Array.from(S.u),dt:S.dt,N}});
console.log(JSON.stringify(out));
'''
open(os.path.join(out,'t_pidx.js'),'w').write(base+main)
open(os.path.join(out,'t_pidx2.js'),'w').write(base+extra)
open(os.path.join(out,'t_pidx2_12k.js'),'w').write((base+extra).replace('const N=6000;','const N=12000;'))
