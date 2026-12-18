const o={};const p7={...def,...PR[6][1]},p9={...def,...PR[8][1]};
o.p7={p:p7,ff:sim(p7,1,0),fbff:sim(p7,1,1)};o.p9={p:p9,ff:sim(p9,1,0),fb:sim(p9,0,1),fbff:sim(p9,1,1)};
for(const k of ['ff','fbff'])o.p7[k]={iae:o.p7[k].iae,Y:Array.from(o.p7[k].Y),dt:o.p7[k].dt};
for(const k of ['ff','fb','fbff'])o.p9[k]={iae:o.p9[k].iae,Y:Array.from(o.p9[k].Y),U:Array.from(o.p9[k].U),dt:o.p9[k].dt};
const N=o.p9.ff.Y.length,a=rng(11),b=rng(23);o.g1=[];o.g2=[];for(let k=0;k<N;k++){o.g1.push(gauss(a));o.g2.push(gauss(b))}
console.log(JSON.stringify(o));
