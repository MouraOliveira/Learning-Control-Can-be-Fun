const p={...def,Kc:3,Kp:4,thp:8,thd:8,tp:5};const s=sim(p,0,1);const Y=Array.from(s.Y);console.log(JSON.stringify({max:Math.max(...Y.map(Math.abs)),last:Y.slice(-5),iae:s.iae}));
