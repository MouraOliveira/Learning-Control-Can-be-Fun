const out=[];const combos=[['ol',0,0],['ff',1,0],['fb',0,1],['fbff',1,1]];
PR.forEach((pr,i)=>{const p={...def,...pr[1]};if(i===8){p.nFF=0;p.nFB=0}
 const r={};for(const [n,a,b] of combos){const s=sim(p,a,b);r[n]={iae:s.iae,pk:s.pk,Y:Array.from(s.Y),U:Array.from(s.U)}}
 out.push({name:pr[0],p,r})});
console.log(JSON.stringify(out));
