// SlimeArt：史萊姆程式繪製 renderer（綠色配色定版）。
// 來源：封存 skill_show_20261218_backup/index.html 內嵌 SlimeArt IIFE 原樣抽取（2026-12-25 納入），
// 未改配色、未改繪製邏輯。無 sprite 圖集，遊戲／展示以 canvas 程式繪製。
// API：SlimeArt.drawBody(ctx,x,groundY,r,opts)／drawTongue(...)／mouthOffset(r,sx,sy,dir)／TONGUE_DUR。
var SlimeArt=(function(){
var TONGUE_DUR=2.5; // 3.0s / 1.2 speed-up
function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
function lerp(a,b,t){return a+(b-a)*t;}
function drawBody(ctx,x,groundY,r,o){
 o=o||{};
 var sx=o.sx||1,sy=o.sy||1,tilt=o.tilt||0,dir=o.dir||1,king=o.king,weak=o.weak;
 var foot=o.foot||1;
 var w=r*2.05*sx,h=r*1.72*sy,contact=o.contact||0;
 var cx=x,base=groundY-(o.lift||0),top=base-h;
 ctx.save();
 var sh=clamp(1-(o.lift||0)/260,.35,1);
 ctx.fillStyle='rgba(0,0,0,.35)';ctx.beginPath();
 ctx.ellipse(x,groundY+10,w*.52*sh,13*sh,0,0,6.29);ctx.fill();
 ctx.translate(cx,base);ctx.rotate(tilt*dir);ctx.translate(-cx,-base);
 var g=ctx.createRadialGradient?ctx.createRadialGradient(cx-w*.22,top+h*.28,r*.2,cx,top+h*.55,w*.75):null;
 if(!g||!g.addColorStop)g=king?'#57c94e':weak?'#8fe06a':'#6fce5e';
 else{
 if(king){g.addColorStop(0,'#b8f79a');g.addColorStop(.45,'#57c94e');g.addColorStop(1,'#2e8f3a');}
 else if(weak){g.addColorStop(0,'#d8fbc0');g.addColorStop(.5,'#8fe06a');g.addColorStop(1,'#57ab45');}
 else{g.addColorStop(0,'#c9f7ae');g.addColorStop(.5,'#6fce5e');g.addColorStop(1,'#3e9e4f');}}
 ctx.beginPath();
 var bw=w/2,bFoot=bw*Math.min(foot,1.16);
 var front=bw*(1-.26*contact),back=bw*(1+.12*contact);
 var bwL=dir>0?back:front,bwR=dir>0?front:back;
 var bFootL=bwL*Math.min(foot,1.16),bFootR=bwR*Math.min(foot,1.16);
 var topCx=cx-dir*contact*bw*.10;
 if(foot>1.05){ctx.fillStyle=king?'#3da34a':'#57ab45';ctx.strokeStyle=king?'#1e6b2a':'#2c7a3c';
   ctx.lineWidth=Math.max(3,r*.06);ctx.beginPath();
   ctx.ellipse(cx,base-r*.04,bw*foot,r*.17,0,0,6.29);ctx.fill();ctx.stroke();
   ctx.fillStyle='rgba(255,255,255,.35)';
   [-.62,-.2,.22,.62].forEach(function(fx){ctx.beginPath();
     ctx.ellipse(cx+fx*bw*foot,base-r*.10,r*.13,r*.07,0,0,6.29);ctx.fill();});}
 ctx.moveTo(cx-bFootL,base);
 ctx.bezierCurveTo(cx-bwL*1.02,base-h*.34,cx-bwL*.86,top+h*.10,topCx-bw*.38,top+h*.015);
 ctx.bezierCurveTo(topCx-bw*.10,top-h*.045,topCx+bw*.16,top-h*.045,topCx+bw*.42,top+h*.02);
 ctx.bezierCurveTo(cx+bwR*.88,top+h*.12,cx+bwR*1.02,base-h*.34,cx+bFootR,base);
 ctx.quadraticCurveTo(cx,base+h*.075,cx-bFootL,base);
 ctx.closePath();ctx.fillStyle=g;ctx.fill();
 ctx.lineWidth=Math.max(3,r*.07);ctx.strokeStyle=king?'#1e6b2a':'#2c7a3c';ctx.stroke();
 ctx.fillStyle='rgba(255,255,255,.5)';ctx.beginPath();
 ctx.ellipse(cx-bw*.42,top+h*.30,bw*.20,h*.11,-.6,0,6.29);ctx.fill();
 ctx.fillStyle='rgba(255,255,255,.28)';
 [[-.55,.62,.07],[.30,.74,.055],[.58,.5,.045]].forEach(function(b){
   ctx.beginPath();ctx.arc(cx+b[0]*bw,top+b[1]*h,r*b[2]*2,0,6.29);ctx.fill();});
 var ex=cx+dir*bw*.46-dir*contact*r*.24,ey=top+h*.46,er=r*(king?.17:.19),gap=r*.42;
 [-gap/2,gap/2].forEach(function(off,i){
   var px=ex+off*(i?1:.82),py=ey+(i?r*.015:-r*.015),pr=er*(i?.86:1);
   ctx.fillStyle='#fff';ctx.beginPath();ctx.ellipse(px,py,pr,pr*1.12,0,0,6.29);ctx.fill();
   ctx.fillStyle='#17301b';ctx.beginPath();
   ctx.arc(px+dir*pr*.42,py+pr*.08,pr*.52,0,6.29);ctx.fill();
   ctx.fillStyle='#fff';ctx.beginPath();
   ctx.arc(px+dir*pr*.58,py-pr*.16,pr*.17,0,6.29);ctx.fill();});
 ctx.strokeStyle='#1e5c2a';ctx.lineWidth=Math.max(2.5,r*.055);ctx.lineCap='round';
 ctx.beginPath();
 if(o.mouth==='open'){ctx.fillStyle='#1e5c2a';ctx.beginPath();
   ctx.ellipse(ex+dir*r*.05,ey+r*.34,r*.13,r*.16,0,0,6.29);ctx.fill();}
 else if(o.mouth==='strain'){ctx.beginPath();
   ctx.moveTo(ex-r*.16,ey+r*.36);ctx.lineTo(ex+r*.16,ey+r*.30);ctx.stroke();}
 else{ctx.arc(ex,ey+r*.24,r*.17,dir>0?.15:Math.PI-.95,dir>0?.95:Math.PI-.15);ctx.stroke();}
 ctx.fillStyle='rgba(255,150,170,.55)';ctx.beginPath();
 ctx.ellipse(cx+dir*front*.80,ey+r*.22,r*.16,r*.09,0,0,6.29);ctx.fill();
 if(contact>.04){
   ctx.strokeStyle='rgba(30,107,42,'+(.75*contact)+')';
   ctx.lineWidth=Math.max(3,r*.07);ctx.lineCap='round';ctx.beginPath();
   ctx.ellipse(cx+dir*(front-r*.10),base-h*.47,r*.16,h*.30,0,
     dir>0?-1.15:Math.PI-1.15,dir>0?1.15:Math.PI+1.15);ctx.stroke();
   ctx.fillStyle='rgba(255,255,255,'+(.45*contact)+')';ctx.beginPath();
   ctx.ellipse(cx+dir*(front-r*.20),base-h*.72,r*.15,r*.09,dir*-.5,0,6.29);ctx.fill();}
 if(king){
   ctx.save();ctx.translate(cx-dir*bw*.05,top+r*.02);ctx.rotate((o.crownTilt||0)*dir);
   var cw=r*1.05,ch=r*.62;
   ctx.fillStyle='#ffd24d';ctx.strokeStyle='#b8860b';ctx.lineWidth=3;
   ctx.beginPath();ctx.moveTo(-cw/2,0);ctx.lineTo(-cw/2,-ch*.62);ctx.lineTo(-cw*.22,-ch*.28);
   ctx.lineTo(0,-ch);ctx.lineTo(cw*.22,-ch*.28);ctx.lineTo(cw/2,-ch*.62);ctx.lineTo(cw/2,0);
   ctx.closePath();ctx.fill();ctx.stroke();
   ctx.fillStyle='#ff5d7a';ctx.beginPath();ctx.arc(0,-ch*.30,r*.09,0,6.29);ctx.fill();
   ctx.fillStyle='#5dd6ff';[-cw*.3,cw*.3].forEach(function(jx){
     ctx.beginPath();ctx.arc(jx,-ch*.22,r*.065,0,6.29);ctx.fill();});
   ctx.restore();}
 ctx.restore();
 return {cx:cx,top:top,w:w,h:h,base:base};
}
function mouthOffset(r,sx,sy,dir){
 // Mouth centre relative to (centre x, groundY), matching drawBody geometry:
 // eyes ex=cx+dir*bw*.46 (bw=r*1.025*sx), mouth at ex+dir*r*.05, ey+r*.34.
 return [dir*(r*1.025*(sx||1)*.46+r*.05), -1.72*r*(sy||1)*.54+r*.34];
}
function drawTongue(ctx,rootX,rootY,tipX,tipY,reachT,time,dir,scale){
 // Glossy tongue in the SAME green tone as the king's body
 // (#b8f79a -> #57c94e -> #2e8f3a), outline #1e6b2a.
 scale=scale||1;
 if(reachT<=0.01)return;
 var segs=18;ctx.lineCap='round';ctx.lineJoin='round';
 var pt=function(f){
   var wave=Math.sin(f*7-time*10)*10*scale*reachT*f;
   return [lerp(rootX,tipX,f),
     lerp(rootY,tipY,f)-Math.sin(f*Math.PI)*34*scale*reachT+wave];
 };
 for(var pass=0;pass<3;pass++){
   for(var si=segs-1;si>=0;si--){
     var f0=si/segs,f1=(si+1)/segs,p0=pt(f0),p1=pt(f1);
     var wdt=lerp(30,13,f0)*scale;
     if(pass===0){ctx.strokeStyle='#1e6b2a';ctx.lineWidth=wdt+5*scale;}
     else if(pass===1){ctx.strokeStyle=si%2?'#57c94e':'#6fd65e';ctx.lineWidth=wdt;}
     else{ctx.strokeStyle='rgba(184,247,154,.85)';ctx.lineWidth=Math.max(2,wdt*.34);
       p0=[p0[0],p0[1]-wdt*.22];p1=[p1[0],p1[1]-wdt*.22];}
     ctx.beginPath();ctx.moveTo(p0[0],p0[1]);ctx.lineTo(p1[0],p1[1]);ctx.stroke();
   }
 }
 var tip=pt(1);
 ctx.fillStyle='#6fd65e';ctx.strokeStyle='#1e6b2a';ctx.lineWidth=4*scale;
 ctx.beginPath();ctx.ellipse(tip[0]+dir*8*scale,tip[1]-4*scale,17*scale,12*scale,dir*-.45,0,6.29);ctx.fill();ctx.stroke();
 ctx.fillStyle='rgba(216,251,192,.75)';ctx.beginPath();
 ctx.ellipse(tip[0]+dir*3*scale,tip[1]-10*scale,7*scale,4*scale,-.5,0,6.29);ctx.fill();
 if(reachT>.55){ctx.fillStyle='rgba(184,247,154,.85)';
   [[-16,16,4],[4,24,3],[20,12,3.4]].forEach(function(d){
     ctx.beginPath();ctx.ellipse(tip[0]+dir*d[0]*scale,tip[1]+d[1]*scale,d[2]*.7*scale,d[2]*1.25*scale,0,0,6.29);ctx.fill();});}
}
return {drawBody:drawBody,drawTongue:drawTongue,mouthOffset:mouthOffset,TONGUE_DUR:TONGUE_DUR};
})();
if(typeof module!=='undefined'&&module.exports)module.exports=SlimeArt;
