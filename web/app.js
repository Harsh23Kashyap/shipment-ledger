import {replay} from './replay.mjs?v=c0de4dae5307';
const $=id=>document.getElementById(id);
const names={baseline:'Original base-stock',envelope6:'Six-period envelope',rolling10:'Rolling-ten forecast',rolling10_envelope6:'Rolling + envelope',envelope12:'Twelve-period envelope',helper_information:'Privileged helper control',mean_flow:'Demand-flow control'};
const descriptions={baseline:'Original capped base-stock calculation with all history and the ordinary observed pending total.',envelope6:'Pending used for planning is capped by the sum of orders placed in the previous six periods. Shipments remain physically active.',rolling10:'The source calculation uses the ten latest observed demand values; pending inventory is unchanged.',rolling10_envelope6:'Rolling-ten demand estimation and the six-period pending envelope together.',envelope12:'The same envelope with a fixed twelve-period history. This is a sensitivity control, not a tuned best window.',helper_information:'Privileged negative control: the simulator reveals failed supply by omitting lost shipments immediately. This violates the intended equal-history contract and is not deployable.',mean_flow:'The exact ceiling of the expanding historical mean is ordered each period. Inventory and cost tradeoffs are ignored by this control.'};
let overview,world,method='envelope6',activeId='B480',epoch=0,cache=new Map(),frame,counter=null;
const patternName=x=>x.replace(/^p\d+_/, '').replaceAll('_',' ');
const number=x=>Number(x).toLocaleString(undefined,{maximumFractionDigits:2});
const tabNotes=new Map(),motion=matchMedia('(prefers-reduced-motion: reduce)');
const notesKey=()=>`shipment-ledger:${world.id}:${method}`;
function stop(){if(frame)cancelAnimationFrame(frame);frame=null;$('play').textContent='Play saved trajectory';}
function stale() {
  counter = null;
  $('counterfactual').hidden = true;
  const status = $('override-status');
  if (status.textContent) status.textContent = '';
}
function decisionText(row) {
  return `Order ${number(row[5])} units. ${number(row[6])} units arrive and ${number(row[8])} are sold against demand ${number(row[7])}.`;
}
function announceDecision(prefix = '', includePeriod = true) {
  const period = Number($('period').value);
  const trace = world.methods[method].trace;
  const position = includePeriod ? `Period ${period} of ${trace.length}. ` : '';
  $('decision-announcement').textContent = prefix + position + decisionText(trace[period - 1]);
}
function addRow(table,values){const row=document.createElement('tr');for(const value of values){const cell=document.createElement('td');cell.textContent=value;row.append(cell);}table.append(row);}
function aggregate(){if(!overview)return;const group=overview.groups[$('subset').value];$('aggregate').replaceChildren();for(const m of overview.methods.filter(m=>m!=='helper_information')){const row=document.createElement('div');row.className='score-row';const name=document.createElement('span');name.textContent=names[m];const track=document.createElement('div');track.className='track';const fill=document.createElement('div');fill.className='fill';fill.style.width=`${Math.max(0,Math.min(1,group.means[m]))*100}%`;track.append(fill);const score=document.createElement('span');score.textContent=group.means[m].toFixed(3);row.append(name,track,score);$('aggregate').append(row);}}
function draw(){
 if(!world)return;stale();const t=Number($('period').value)-1,arm=world.methods[method],r=arm.trace[t];
 $('period-value').textContent=t+1;$('case-id').textContent=`${world.id} · ${world.kind==='released_synthetic'?'released synthetic':'authored delay stress'}`;$('method-note').textContent=descriptions[method];
 $('pending').previousElementSibling.textContent=method==='helper_information'?'Privileged reported pending':'Observed pending';$('pending').textContent=number(r[2]);$('effective').textContent=method==='mean_flow'?'Ignored':number(r[3]);$('discount').textContent=method==='mean_flow'?'—':number(r[2]-r[3]);
 $('decision-summary').textContent=`Order ${number(r[5])} units at decision ${t+1}. After that decision, ${number(r[6])} units arrive and ${number(r[8])} are sold against demand ${number(r[7])}. ${method.includes('envelope')?'Discounting an old order changes the planning calculation; it does not cancel its future delivery.':''}`;
 $('period-caption').textContent=`${world.id} · period ${t+1} · ${names[method]}`;$('period-table').replaceChildren();
 for(const pair of [['Before: on-hand',r[0]],['Before: main-game pending',r[1]],['Before: rule-reported pending',r[2]],['Before: recent-order quantity bound',r[4]],['Decision: order',r[5]],['After: arrivals',r[6]],['After: realized demand',r[7]],['After: sales',r[8]],['After: ending inventory',r[9]],['After: period reward',r[10]]])addRow($('period-table'),[pair[0],number(pair[1])]);
 $('case-scores').replaceChildren();for(const m of overview.methods){if(m==='helper_information'&&!$('privileged').checked)continue;const s=world.methods[m].score;addRow($('case-scores'),[names[m],number(s[0]),s[2].toFixed(4)]);}
 const maxOrder=Math.max(1,...arm.trace.flatMap(r=>[r[5],r[6]])),maxPending=Math.max(1,...arm.trace.flatMap(r=>[r[1],r[3]]));
 const x=i=>55+i*11.2;const orderY=v=>145-90*v/maxOrder;const pendingY=v=>310-90*v/maxPending;
 const path=column=>arm.trace.map((r,i)=>`${i?'L':'M'}${x(i)},${pendingY(r[column])}`).join(' ');
 $('timeline').innerHTML=`<svg viewBox="0 0 650 370" role="img" aria-label="Saved orders and arrivals above; main-game pending and planning pending below, with separate quantity scales. Current period ${t+1}; table provides exact values."><text x="55" y="25">Orders (amber) / arrivals (blue)</text><text x="45" y="55" text-anchor="end">${Math.ceil(maxOrder)}</text><path d="M50 45V145H620" fill="none" stroke="#66818b"/>${arm.trace.map((r,i)=>`<rect x="${x(i)-4}" y="${orderY(r[5])}" width="4" height="${145-orderY(r[5])}" fill="#eeb768"/><rect x="${x(i)}" y="${orderY(r[6])}" width="4" height="${145-orderY(r[6])}" fill="#91c7e4"/>`).join('')}<text x="55" y="195">${method==='mean_flow'?'Recorded pending; not used by flow control':'Pending (blue) / planning amount (amber)'}</text><text x="45" y="220" text-anchor="end">${Math.ceil(maxPending)}</text><path d="M50 215V310H620" fill="none" stroke="#66818b"/><path d="${path(1)}" fill="none" stroke="#91c7e4" stroke-width="2"/><path d="${path(3)}" fill="none" stroke="#eeb768" stroke-width="2" stroke-dasharray="6 3"/><line x1="${x(t)}" x2="${x(t)}" y1="35" y2="315" stroke="#f2eddc" stroke-dasharray="3 4"/><text x="55" y="340">1</text><text x="585" y="340">50</text><text x="260" y="340">decision period</text><text x="55" y="365">Two quantity scales; compare within each panel.</text></svg>`;
 if(method==='mean_flow')$('timeline').querySelector('svg').setAttribute('aria-label','Orders and arrivals above; recorded pending quantities below are not used by the demand-flow decision rule. Exact period values are in the table.');
 $('override').value=r[5];
}
function note(){const key=notesKey();if(tabNotes.has(key)){$('note').value=tabNotes.get(key);$('note-status').textContent='Note kept in this tab only; browser storage was unavailable.';}else try{$('note').value=localStorage.getItem(key)||'';$('note-status').textContent=$('note').value?'Saved note for this case and method.':'';}catch{$('note').value='';$('note-status').textContent='Browser storage is unavailable. Download your note before closing the tab.';}}
async function select(){const token=++epoch;stop();stale();$('review').hidden=true;$('retry').hidden=true;const meta=overview.cases.find(r=>r.id===activeId);if(!meta)return;$('status').textContent=`Loading ${activeId}…`;try{let bag=cache.get(meta.group);if(!bag){const response=await fetch(`${meta.group}.json`);if(!response.ok)throw Error(`HTTP ${response.status}`);bag=await response.json();cache.set(meta.group,bag);}if(token!==epoch)return;world=bag.find(r=>r.id===activeId);if(!world||world.methods.baseline.trace.length!==50)throw Error('Saved case shape mismatch');draw();note();$('review').hidden=false;$('status').textContent=`${world.id} · ${patternName(world.pattern)} · promised lead ${world.promised} · profit/holding ${world.p}/${world.h}`;}catch(e){if(token!==epoch)return;$('status').textContent=`Saved evidence unavailable (${e.message}). Retry to recover.`;$('retry').hidden=false;}}
function filter(){if(!overview)return;const query=$('search').value.toLowerCase().trim(),set=$('case-filter').value;const rows=overview.cases.filter(r=>(set==='stress'?r.kind!=='released_synthetic':r.kind==='released_synthetic'&&(set==='released'||set==='stochastic'&&r.promised===2||set==='losses'&&r.promised===2&&r.delta< -1e-12))&&`${r.id} ${r.pattern} ${r.source_case} ${r.pattern.replaceAll('_',' ')}`.toLowerCase().includes(query));$('case').replaceChildren();for(const row of rows){const option=document.createElement('option');option.value=row.id;option.textContent=`${row.id} · ${patternName(row.pattern)} · lead ${row.promised}`;$('case').append(option);}if(!rows.length){epoch++;stop();$('review').hidden=true;$('retry').hidden=true;$('status').textContent='No matching cases. Clear the search or choose another case set.';return;}if(!rows.some(r=>r.id===activeId))activeId=rows[0].id;$('case').value=activeId;select();}
async function load(){try{const r=await fetch('overview.json');if(!r.ok)throw Error(`HTTP ${r.status}`);overview=await r.json();if(overview.cases.length!==768)throw Error('Evidence index mismatch');aggregate();filter();}catch(e){$('status').textContent=`Evidence index unavailable (${e.message}). Retry to recover.`;$('retry').hidden=false;}}
$('subset').addEventListener('change',aggregate);
$('search').addEventListener('input',filter);
$('case-filter').addEventListener('change',filter);
$('case').addEventListener('change',()=>{activeId=$('case').value;select();});
$('method').addEventListener('change',()=>{
  stop();
  method=$('method').value;
  draw();
  note();
  announceDecision(`${names[method]}. `);
});
$('period').addEventListener('input',()=>{
  stop();
  draw();
  announceDecision('', false);
});
$('privileged').addEventListener('change',()=>{stop();if($('privileged').checked){const option=document.createElement('option');option.value='helper_information';option.textContent=names.helper_information;$('method').append(option);}else{const option=$('method').querySelector('[value="helper_information"]');if(option)option.remove();if(method==='helper_information'){method='envelope6';$('method').value=method;}}draw();note();announceDecision(`${names[method]}. `);});
$('contract-toggle').addEventListener('click',()=>{const open=$('contract-detail').hidden;$('contract-detail').hidden=!open;$('contract-toggle').setAttribute('aria-expanded',String(open));});
$('override').addEventListener('input',()=>{stale();$('override-status').textContent='Changed quantity has not been replayed.';});$('apply').addEventListener('click',()=>{const q=Number($('override').value);if($('override').value===''||!Number.isSafeInteger(q)||q<0||q>1000000){$('override-status').textContent='Enter a whole number from 0 to 1,000,000.';return;}const t=Number($('period').value)-1,orders=world.methods[method].trace.map(r=>r[5]);orders[t]=q;try{counter={period:t+1,quantity:q,result:replay(world,orders)};const base=world.methods[method].score[0],delta=counter.result.profit-base;$('counter-profit').textContent=`${delta>=0?'+':''}${number(delta)} profit units`;$('counter-detail').textContent=`Replayed total ${number(counter.result.profit)} versus saved ${number(base)}. Normalized reward ${counter.result.normalized_reward.toFixed(4)}. Later orders remain fixed, so this is not a policy forecast. ${world.lead[t]<0?'This order never arrives in the saved world.':t+world.lead[t]>=world.demand.length?'This delivery falls beyond the saved horizon.':`This order arrives in saved period ${t+world.lead[t]+1}.`}`;$('counterfactual').hidden=false;$('override-status').textContent='Retrospective replay complete.';}catch(e){$('override-status').textContent=`Replay unavailable: ${e.message}`;}});
$('reset').addEventListener('click',()=>{stale();$('override').value=world.methods[method].trace[Number($('period').value)-1][5];$('override-status').textContent='Saved quantity restored.';});
$('save').addEventListener('click',()=>{if(!world)return;const key=notesKey(),value=$('note').value;try{localStorage.setItem(key,value);tabNotes.delete(key);$('note-status').textContent='Note saved in this browser for this case and method.';}catch{tabNotes.set(key,value);$('note-status').textContent='Note kept in this tab only. Download it before closing the tab.';}});
function payload(){return {world,method,selected_period:Number($('period').value),counterfactual:counter,note:$('note').value,display_precision:overview.precision,source:'https://github.com/TianyiPeng/InventoryBench/tree/62b1f1162f19a41d428d47c6cd4ca431f098f6f3',scope:'Retrospective synthetic review. Counterfactuals hold all later saved actions fixed. No physical orders, full-paper reproduction, model/human experiment or safety guarantee.',helper_control_privileged:method==='helper_information'};}
function download(body,type,extension){const url=URL.createObjectURL(new Blob([body],{type}));const a=document.createElement('a');a.href=url;a.download=`shipment-ledger-${world.id}-${method}.${extension}`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('export-json').addEventListener('click',()=>download(JSON.stringify(payload(),null,2),'application/json','json'));$('export-md').addEventListener('click',()=>{const p=payload(),s=world.methods[method].score;download(`# Shipment review: ${world.id}\n\n- Rule: ${names[method]}\n- Selected decision: ${p.selected_period}\n- Saved raw profit: ${s[0]}\n- Saved normalized reward: ${s[2]}\n- Case: ${world.source_case}\n- Data kind: ${world.kind}\n\n${counter?`Single-order retrospective change: period ${counter.period}, quantity ${counter.quantity}; replayed profit ${counter.result.profit}. All later saved orders fixed.\n\n`:''}## Review note\n\n${p.note||'No note entered.'}\n\n${p.scope}\n\n${method==='helper_information'?'This control uses privileged loss information and is not deployable.\n\n':''}Source: ${p.source}\n`,'text/markdown','md');});
function traceVisible(){const r=$('timeline').getBoundingClientRect();return r.bottom>0&&r.top<innerHeight&&!document.hidden;}
motion.addEventListener('change',stop);$('note').addEventListener('focus',stop);
$('play').addEventListener('click', () => {
  if (frame) {
    stop();
    announceDecision('Playback paused. ');
    return;
  }
  if (motion.matches) {
    $('period').value = Number($('period').value) % 50 + 1;
    draw();
    announceDecision('');
    return;
  }
  if (!traceVisible()) $('timeline').scrollIntoView({block:'center',behavior:'instant'});
  const start = performance.now();
  $('play').textContent = 'Stop playback';
  function tick(now) {
    if (motion.matches || !traceVisible()) {
      stop();
      return;
    }
    const t = Math.min(50, 1 + Math.floor((now - start) / 180));
    if (Number($('period').value) !== t) {
      $('period').value = t;
      draw();
    }
    if (t < 50) {
      frame = requestAnimationFrame(tick);
    } else {
      stop();
      announceDecision('Playback finished. ');
    }
  }
  frame = requestAnimationFrame(tick);
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
new IntersectionObserver(entries=>{if(entries.every(e=>!e.isIntersecting))stop();}).observe($('bench'));
$('retry').addEventListener('click',()=>overview?select():load());$('text-size').addEventListener('change',()=>document.documentElement.style.setProperty('--font-scale',$('text-size').value));load();
