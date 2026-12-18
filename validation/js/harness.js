// Run a lab's inline scripts in Node with a stub DOM, then run a test snippet in the same scope.
const fs=require('fs'),vm=require('vm');
const [,,html,testFile]=process.argv;
const src=fs.readFileSync(html,'utf8');
const scripts=[...src.matchAll(/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
function stub(){const store={};const f=function(){return stub()};
 return new Proxy(f,{get(t,k){if(k in store)return store[k];if(k===Symbol.toPrimitive)return ()=>0;if(k==='length')return 0;
   if(k==='value'||k==='textContent'||k==='innerHTML')return '';if(k==='checked')return false;if(k==='dataset')return store[k]={};
   if(k==='classList'||k==='style')return store[k]=stub();
   if(k==='querySelectorAll'||k==='getElementsByTagName'||k==='getElementsByClassName')return ()=>[];
   if(k==='getContext')return ()=>stub();if(k==='getBoundingClientRect')return ()=>({left:0,top:0,width:800,height:400});
   if(k==='then')return undefined;
   return store[k]=stub()},set(t,k,v){store[k]=v;return true},apply(){return stub()}})}
const els={};
const document=new Proxy({},{get(t,k){if(k==='getElementById')return id=>els[id]||(els[id]=stub());
 if(k==='querySelector')return s=>els[s]||(els[s]=stub());if(k==='querySelectorAll')return ()=>[];
 if(k==='createElement'||k==='createElementNS')return ()=>stub();if(k==='documentElement'||k==='body')return stub();
 if(k==='addEventListener')return ()=>{};return stub()}});
const ctx={document,console,Math,JSON,Float64Array,Float32Array,Uint8Array,Array,Object,Number,String,isFinite,isNaN,parseFloat,parseInt,Symbol,Map,Set,Infinity,NaN,Date,
 window:null,getComputedStyle:()=>({getPropertyValue:()=>'#000'}),requestAnimationFrame:()=>0,cancelAnimationFrame:()=>0,setTimeout:()=>0,clearTimeout:()=>0,setInterval:()=>0,
 matchMedia:()=>({matches:false,addEventListener(){}}),addEventListener(){},devicePixelRatio:1,ResizeObserver:function(){return{observe(){}}},localStorage:{getItem:()=>null,setItem(){}},location:{hash:'',search:''},performance:{now:()=>0},navigator:{},els};
ctx.window=ctx;vm.createContext(ctx);
const all=scripts.join('\n;\n')+'\n;\n'+fs.readFileSync(testFile,'utf8');
vm.runInContext(all,ctx,{filename:html});
