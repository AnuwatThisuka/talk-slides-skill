(function(){
const stage=document.getElementById('stage'),S=[...document.querySelectorAll('.s')],bar=document.querySelector('#bar i'),nb=document.getElementById('notes');
const ALL=/[?&]all/.test(location.search);
/* The Claude preview shows the deck in a sandboxed about:srcdoc iframe: history, storage and
   fullscreen calls throw there. Every such call goes through safe() so the deck keeps working. */
const safe=f=>{try{const r=f();if(r&&r.catch)r.catch(()=>{})}catch(e){}};
const CAN_URL=location.protocol!=='about:';
let cur=0,step=0;
const maxStep=s=>{let m=0;s.querySelectorAll('[data-s]').forEach(e=>m=Math.max(m,+e.dataset.s));return m};
function setStep(n){step=n;S[cur].querySelectorAll('[data-s]').forEach(e=>e.classList.toggle('in',+e.dataset.s<=n));sync()}
function go(i,end){
  i=Math.max(0,Math.min(S.length-1,i));
  S.forEach((s,k)=>s.classList.toggle('on',k===i));
  cur=i;setStep(end||ALL?maxStep(S[i]):0);
  bar.style.width=((i+1)/S.length*100)+'%';
  const n=S[i].querySelector('aside.notes');nb.textContent=(i+1)+' / '+S.length+'\n'+(n?n.textContent:'');
  if(CAN_URL)safe(()=>history.replaceState(null,'','#'+(i+1)));
  sync();
}
function next(){step<maxStep(S[cur])?setStep(step+1):go(cur+1)}
function prev(){step>0?setStep(step-1):go(cur-1,true)}
function fit(){const k=Math.min(innerWidth/1600,innerHeight/900);stage.style.transform='translate(-50%,-50%) scale('+k+')'}
addEventListener('resize',fit);fit();
/* black screen (B or .), presenter window (P), timer reset in presenter (R) */
const blk=document.createElement('div');blk.id='blk';document.body.appendChild(blk);
const MIN=+document.body.dataset.min||0;
let pw=null,t0=Date.now();
const mmss=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const PCSS='html,body{margin:0;height:100%;background:#111;color:#eee;overflow:hidden}#pv{display:grid;grid-template-columns:minmax(0,62fr) minmax(0,38fr);gap:22px;padding:22px;height:100%;box-sizing:border-box}'
+'.pc{position:relative;overflow:hidden;border-radius:10px;background:#000}.pf{position:absolute;left:0;top:0;width:1600px;height:900px;transform-origin:0 0}#pv *{transition:none!important}'
+'.side{display:flex;flex-direction:column;gap:12px;min-height:0}.clk{display:flex;align-items:baseline;gap:18px;flex-wrap:wrap}.clk b{font-size:56px;font-variant-numeric:tabular-nums}.clk span{font-size:20px;color:#aaa}.clk .over{color:#ff6b5b}'
+'.lab{font-size:16px;color:#999}#pn{flex:1;overflow:auto;white-space:pre-wrap;font-size:22px;line-height:1.6;background:#1b1b1d;border-radius:10px;padding:16px 20px}';
function frame(box,i,n){
  const c=S[i].cloneNode(true);c.classList.add('on');c.querySelectorAll('aside').forEach(a=>a.remove());
  c.querySelectorAll('[data-s]').forEach(e=>e.classList.toggle('in',+e.dataset.s<=n));
  const f=box.firstChild;f.replaceChildren(c);const k=box.clientWidth/1600;f.style.transform='scale('+k+')';box.style.height=(900*k)+'px'}
function clock(){if(!pw||pw.closed)return;const d=pw.document,e=(Date.now()-t0)/1000;
  d.getElementById('el').textContent=mmss(e);
  const l=d.getElementById('left');
  if(MIN){const r=MIN*60-e;l.textContent=r>=0?'เหลือ '+mmss(r)+' จาก '+MIN+' นาที':'เกินเวลา '+mmss(-r);l.className=r<0?'over':''}
  d.getElementById('now').textContent=new Date().toLocaleTimeString('th-TH',{hour:'2-digit',minute:'2-digit'})}
function sync(){if(!pw||pw.closed)return;const d=pw.document,m=maxStep(S[cur]),more=step<m;
  frame(d.getElementById('cur'),cur,step);
  if(more)frame(d.getElementById('nx'),cur,step+1);else if(cur<S.length-1)frame(d.getElementById('nx'),cur+1,0);else d.getElementById('nx').firstChild.replaceChildren();
  d.getElementById('nl').textContent=more?'คลิกถัดไป ('+(step+1)+' / '+m+')':(cur<S.length-1?'หน้าถัดไป':'หน้าสุดท้ายแล้ว');
  d.getElementById('pos').textContent='หน้า '+(cur+1)+' / '+S.length;
  const n=S[cur].querySelector('aside.notes');d.getElementById('pn').textContent=n?n.textContent:'';clock()}
function presenter(){
  if(pw&&!pw.closed){pw.focus();return}
  safe(()=>{pw=window.open('','talk-presenter','width=1280,height=800')});
  if(!pw)return;
  const d=pw.document;
  d.open();d.write('<!doctype html><html lang="'+document.documentElement.lang+'"><head><meta charset="utf-8"><title>ผู้บรรยาย · '+document.title.replace(/</g,'&lt;')+'</title></head><body></body></html>');d.close();
  d.head.appendChild(document.querySelector('style').cloneNode(true));
  const st=d.createElement('style');st.textContent=PCSS;d.head.appendChild(st);
  d.body.appendChild(document.body.firstElementChild.cloneNode(true));
  const v=d.createElement('div');v.id='pv';
  v.innerHTML='<div><div class="pc" id="cur"><div class="pf"></div></div></div><div class="side"><div class="clk"><b id="el">0:00</b><span id="left"></span><span id="now"></span><span id="pos"></span></div>'
    +'<div class="lab" id="nl"></div><div class="pc" id="nx"><div class="pf"></div></div><div class="lab">โน้ต · R เริ่มจับเวลาใหม่ · P กลับหน้าสไลด์</div><div id="pn"></div></div>';
  d.body.appendChild(v);
  d.addEventListener('keydown',key);pw.addEventListener('resize',sync);
  t0=Date.now();sync()}
setInterval(clock,1000);
function key(e){
  const k=e.key;
  if(['ArrowRight',' ','PageDown','Enter','ArrowDown'].includes(k)){e.preventDefault();next()}
  else if(['ArrowLeft','PageUp','Backspace','ArrowUp'].includes(k)){e.preventDefault();prev()}
  else if(k==='Home')go(0);else if(k==='End')go(S.length-1);
  else if(k==='f'||k==='F'){safe(()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen())}
  else if(k==='n'||k==='N')nb.classList.toggle('shown');
  else if(k==='b'||k==='B'||k==='.')blk.classList.toggle('on');
  else if(k==='p'||k==='P'){if(pw&&!pw.closed&&e.view===pw)window.focus();else presenter()}
  else if((k==='r'||k==='R')&&pw&&!pw.closed){t0=Date.now();clock()}
}
addEventListener('keydown',key);
/* ?auto=8: advance every 8 s and loop (booth / open-house screen) */
const AUTO=+((location.search.match(/[?&]auto=(\d+)/)||[])[1]||0);
if(AUTO&&!ALL)setInterval(()=>{cur===S.length-1&&step>=maxStep(S[cur])?go(0):next()},AUTO*1000);
document.getElementById('vp').addEventListener('click',e=>{e.clientX<innerWidth*0.2?prev():next()});
/* 3D models: drag to orbit, gentle sway otherwise */
const M=[...document.querySelectorAll('.m3')].map(el=>{
  const o={el,rx:+el.dataset.rx,rz:+el.dataset.rz,sw:+(el.dataset.sw||5),drx:0,drz:0,drag:false,moved:false};
  let sx,sy;
  el.addEventListener('pointerdown',e=>{o.drag=true;o.moved=false;sx=e.clientX;sy=e.clientY;el.setPointerCapture(e.pointerId);el.classList.add('drag')});
  el.addEventListener('pointermove',e=>{if(!o.drag)return;const dx=e.clientX-sx,dy=e.clientY-sy;if(Math.abs(dx)+Math.abs(dy)>4)o.moved=true;
    o.drz+=dx*0.35;o.drx=Math.max(-28,Math.min(22,o.drx-dy*0.25));sx=e.clientX;sy=e.clientY});
  const up=()=>{o.drag=false;el.classList.remove('drag')};
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  el.addEventListener('click',e=>{if(o.moved)e.stopPropagation()});
  el.addEventListener('dblclick',e=>{o.drx=0;o.drz=0;e.stopPropagation()});
  return o});
const still=ALL||/[?&]still/.test(location.search);
function tick(t){
  M.forEach(o=>{if(!o.el.closest('.s').classList.contains('on'))return;
    const sway=still?0:o.sw*Math.sin(t/2600);
    o.el.style.setProperty('--rx',(o.rx+o.drx)+'deg');o.el.style.setProperty('--rz',(o.rz+o.drz+sway)+'deg')});
  requestAnimationFrame(tick)}
M.forEach(o=>{o.el.style.setProperty('--rx',o.rx+'deg');o.el.style.setProperty('--rz',o.rz+'deg')});
requestAnimationFrame(tick);
const h=parseInt((location.hash||'#1').slice(1))||1;go(h-1);
window.deck={go,count:S.length};
})();
