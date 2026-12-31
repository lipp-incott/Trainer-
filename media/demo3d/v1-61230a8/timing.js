/* Trainer Log timing-only profiles. Loaded only for reviewed timing variants.
   Keep the pinned player and its source geometry unchanged. */
(()=>{'use strict';
 function build(source,fps,p){
  if(!p||!Number.isFinite(fps)||fps<=0||!source.length||Array.from(source).some((x,i)=>!Number.isFinite(x)||x<0||x>1||(i&&x<source[i-1])))throw Error('Invalid timing source');
  const frames=s=>Math.round(s*fps),valid=x=>Number.isFinite(x)&&x>=0&&x<=1;
  if(p.kind==='hold'||p.kind==='pause'){
   if(!valid(p.at)||!Number.isFinite(p.seconds)||p.seconds<=0||p.seconds>10)throw Error('Invalid hold');
   const n=frames(p.seconds);if(p.kind==='hold')return new Float32Array(n).fill(p.at);
   let i=0;while(i<source.length&&source[i]<p.at)i++;
   const out=new Float32Array(source.length+n);out.set(source.slice(0,i));out.fill(p.at,i,i+n);out.set(source.slice(i),i+n);return out;
  }
  if(p.kind!=='tempo'||!Array.isArray(p.segments)||p.segments.length!==6)throw Error('Invalid tempo');
  const out=[];let from=0,elapsed=0;
  for(const [end,ticks] of p.segments){
   if(!valid(end)||end<=from||!Number.isInteger(ticks)||ticks<=0)throw Error('Invalid tempo segment');
   const n=frames((elapsed+ticks)/30)-frames(elapsed/30);if(n<=0)throw Error('Invalid frame rate');
   for(let i=0;i<n;i++)out.push(from+(end-from)*i/n);from=end;elapsed+=ticks;
  }
  if(from!==1||elapsed!==120)throw Error('Incomplete tempo cycle');return Float32Array.from(out);
 }
 function apply(demo,profile){
  const player=demo.inner,skin=player.loaded?.skin;if(!skin||skin.clip.header.steps?.length!==1||skin.clip.header.steps[0][0]!==0)throw Error('Timing needs a single-repetition motion');
  const depth=build(skin.depth,player.fps,profile);player.pause();skin.depth=depth;skin.frames=depth.length;skin.timings=new Map();
  // Timing variants are correct-form-only until an independently reviewed error path exists.
  Object.defineProperty(demo,'forms',{value:[],configurable:true});const form=demo.form.bind(demo);demo.form=()=>form(null,false);player.seek(0);
 }
 window.TLDemoTiming=Object.freeze({build,apply});
})();
