import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const chrome = spawn(process.env.HOME + '/.cache/ms-playwright/chromium-1260/chrome-linux64/chrome',
  ['--headless=new','--no-sandbox','--disable-gpu','--remote-debugging-port=9333',
   '--window-size=1100,1400','about:blank'], {stdio:'ignore'});
const sleep = ms => new Promise(r=>setTimeout(r,ms));
let targets=null;
for(let k=0;k<30;k++){await sleep(1000);
  try{targets=await (await fetch('http://127.0.0.1:9333/json')).json();break;}catch(e){}}
if(!targets) throw new Error('chrome debug port never came up');
const ws = new WebSocket(targets[0].webSocketDebuggerUrl);
await new Promise(r=>ws.onopen=r);
let id=0; const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id&&pending.has(m.id)){pending.get(m.id)(m);pending.delete(m.id);}};
const send=(method,params={})=>new Promise(res=>{const i=++id;pending.set(i,res);ws.send(JSON.stringify({id:i,method,params}));});
await send('Page.enable'); await send('Runtime.enable');
const url='file://'+process.env.HOME+'/workspace/skill_show_work/tide-witch-racial-a3-take2/out/'+encodeURIComponent('潮汐龍巫-racial-A3-展示.html');
await send('Page.navigate',{url}); await sleep(1200);
async function ev(expr){const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true});
  if(r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails));
  return r.result.result.value;}
async function shot(name){const r=await send('Page.captureScreenshot',{format:'png'});
  writeFileSync(process.env.HOME+'/workspace/skill_show_work/tide-witch-racial-a3-take2/out/qc/'+name,
    Buffer.from(r.result.data,'base64'));}
console.log('initial info:', await ev(`document.getElementById('info').textContent`));
await ev(`document.getElementById('play').click()`); // pause
const before = await ev(`document.getElementById('info').textContent`);
await ev(`document.getElementById('next').click()`);
const afterNext = await ev(`document.getElementById('info').textContent`);
await sleep(400);
const afterWait = await ev(`document.getElementById('info').textContent`);
console.log('paused:',before); console.log('after next:',afterNext);
console.log('next advances exactly 1 and stays paused:', afterNext!==before && afterWait===afterNext);
await ev(`document.getElementById('prev').click()`);
console.log('after prev:', await ev(`document.getElementById('info').textContent`));
// jump to frame 11 via next clicks from current, check glow frame info, screenshot peak
await ev(`document.getElementById('replay').click();document.getElementById('play').click();
  for(let k=0;k<10;k++)document.getElementById('next').click()`);
console.log('peak check:', await ev(`document.getElementById('info').textContent`));
await shot('showcase-verify-peak.png');
await ev(`document.getElementById('verBody').click()`);
console.log('body toggle:', await ev(`document.getElementById('info').textContent`));
await shot('showcase-verify-body.png');
await ev(`document.getElementById('verComp').click();document.getElementById('flip').click();
  document.querySelector('[data-bg="checker"]').click()`);
await shot('showcase-verify-flip-checker.png');
await ev(`document.getElementById('replay').click()`);
await sleep(350);
console.log('replay playing:', await ev(`document.getElementById('info').textContent`));
await shot('showcase-verify-playing.png');
ws.close(); chrome.kill();
console.log('DONE');
