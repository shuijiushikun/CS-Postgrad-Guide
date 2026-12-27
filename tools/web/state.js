// Versioned, allow-listed progress. No user text, search terms or answer transcripts.
const limit = 512 * 1024;
const checkIds = Q('li', articles.get('checklist')).map((_,i)=>'c'+(i+1));
const modes = ['quick','full','custom','day','chain','opening','retry'];
const fresh = () => ({
  version:2, stars:[], grade:{}, checks:[], done:[], extra:[],
  prefs:{theme:'system',size:0,quiz:false,focus:''}, spot:null, run:null, card:null
});
// An unfinished sixth-day session may still include questions now listed on day seven.
function onDay(id,day) {
  return pick(id).day===day || (day===6 && ['16-06','16-11','16-18','16-19'].includes(id));
}
function validate(input) {
  const unknown=new Set();
  const ok = (test, msg='文件中的记录格式不正确') => {if (!test) throw new Error(msg);};
  const object = o => o !== null && !Array.isArray(o) && typeof o === 'object';
  const exact = (o,keys) => ok(object(o) && Object.keys(o).length === keys.length && keys.every(k=>validKey(o,k)), '字段缺失或含有未知字段');
  const integer = (v,lo,hi) => ok(Number.isSafeInteger(v) && v>=lo && v<=hi, '数值超出范围');
  function key(v) {
    ok(typeof v==='string' && /^\d\d-\d\d$/.test(v), '题号格式不正确');
    if(!bank.has(v)) unknown.add(v);
    return bank.has(v);
  }
  function ids(a) {
    ok(Array.isArray(a) && a.length<=2000 && unique(a).length===a.length, '题号列表过长或有重复');
    return a.filter(key);
  }
  function rating(entries,canSkip=false) {
    ok(object(entries) && Object.keys(entries).length<=2000);
    const out={};
    for (const [id,value] of Object.entries(entries)) {
      ok(statuses.includes(value) || (canSkip && value==='跳过'),'包含无法识别的自评记录');
      if (key(id)) out[id]=value;
    }
    return out;
  }
  function deck(x, run) {
    if (x===null) return null;
    exact(x,run ? ['mode','project','day','budget','elapsed','results','ids','cursor','done','follow'] : ['ids','cursor']);
    const picked=ids(x.ids);
    ok(x.ids.length>0);
    integer(x.cursor,0,x.ids.length-(run?0:1));
    if(!run) return picked.length===x.ids.length ? {ids:picked,cursor:x.cursor} : null;
    const results=rating(x.results,true);
    ok(modes.includes(x.mode) && (x.project==='' || projects.includes(x.project)));
    ok(typeof x.done==='boolean' && (x.done || x.cursor<x.ids.length));
    integer(x.day,0,7);
    integer(x.follow,0,50);
    integer(x.elapsed,0,31536000000);
    integer(x.budget,0,24*3600);
    ok(Object.keys(x.results).length===x.cursor && x.ids.slice(0,x.cursor).every(id=>validKey(x.results,id)),
       '练习进度和自评不一致');
    if (picked.length!==x.ids.length) return null;
    if (x.mode==='chain' || x.mode==='opening') {
      ok(projects.includes(x.project));
      const seq=chains[x.project].map(row=>row[0]);
      if(x.mode==='opening')ok(picked.length===1 && picked[0]===seq[0] && [30,60].includes(x.budget));
      else ok(picked.every(id=>seq.includes(id)));
    }
    if (x.mode==='day') ok(x.day && picked.every(id=>onDay(id,x.day) || input.extra.includes(id) || input.done.includes(id)));
    else ok(x.day===0);
    return {...x,ids:picked,results};
  }
  ok(object(input) && input.version===2, '请使用本指南导出的第 2 版 JSON 记录');
  const out=fresh();
  exact(input,Object.keys(out));
  const prefs=input.prefs;
  ok(object(prefs));
  exact(prefs,validKey(prefs,'focus')?['theme','size','quiz','focus']:['theme','size','quiz']);
  if(validKey(prefs,'focus'))ok(['','all',...projects].includes(prefs.focus),'所选项目无效');
  ok(['light','dark','system'].includes(prefs.theme) && typeof prefs.quiz==='boolean');
  integer(prefs.size,-1,3);
  out.prefs={...out.prefs,...prefs};
  out.stars=ids(input.stars);
  out.grade=rating(input.grade);
  out.extra=ids(input.extra);
  out.done=ids(input.done);
  ok(out.done.every(id=>pick(id).day), '冲刺完成项不属于精选');
  ok(Array.isArray(input.checks) && unique(input.checks).length===input.checks.length && input.checks.every(i=>checkIds.includes(i)));
  out.checks=[...input.checks];
  if (input.spot!==null) {
    const s=input.spot;
    exact(s,['id','offset']);
    ok(typeof s.id==='string' && (targets.has(s.id)||oldCoding(s.id)), '阅读位置无效');
    integer(s.offset,-5000,2000000);
    out.spot=oldCoding(s.id)?{id:'coding',offset:0}:{...s};
  }
  out.run=deck(input.run,true);
  out.card=deck(input.card,false);
  return {value:out,unknown:[...unknown]};
}
let state=fresh(), storageBlocked=false, preserveStorage=false;
try {
  const stored=localStorage.getItem(storageKey);
  if (stored!==null) {
    try {
      if (stored.length>limit) throw new Error();
      state=validate(JSON.parse(stored)).value;
    } catch {
      preserveStorage=true;
      el('no-store').innerHTML='本机已有记录无法读取，已保留在原处。可暂用本页，或到<a href="#record">复习记录</a>中导入备份或清空。';
      el('no-store').hidden=false;
    }
  } else {
    const probe=storageKey+':probe';
    localStorage.setItem(probe,'ok');
    localStorage.removeItem(probe);
  }
} catch { storageBlocked=true; el('no-store').hidden=false; }
function save() {
  if(storageBlocked || preserveStorage) return;
  try { localStorage.setItem(storageKey,JSON.stringify(state)); }
  catch {storageBlocked=true; el('no-store').hidden=false;}
}
function applyPrefs() {
  const root=document.documentElement;
  root.dataset.theme=state.prefs.theme==='system'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):state.prefs.theme;
  root.style.setProperty('--step',state.prefs.size);
  root.classList.toggle('quiz',state.prefs.quiz);
  for (const b of Q('[data-act="quiz"]',main)) {
    b.setAttribute('aria-pressed',String(state.prefs.quiz));
    b.textContent=state.prefs.quiz?'退出自测':'自测模式';
  }
}
function appearance() {
  const p=state.prefs;
  modal('显示设置',`<div class="fields">
    <label>配色<select id="theme">${choices([['system','跟随系统'],['light','浅色'],['dark','深色']],p.theme)}</select></label>
    <label>正文字号<select id="size">${choices([[-1,'较小'],[0,'标准'],[1,'较大'],[2,'大'],[3,'特大']],p.size)}</select></label>
    </div><p class="muted">配色和字号只在当前浏览器保存。可按 / 搜索，按 Esc 关闭弹窗。</p>`);
  el('theme').onchange=e=>{state.prefs.theme=e.target.value;applyPrefs();save();};
  el('size').onchange=e=>{state.prefs.size=Number(e.target.value);applyPrefs();save();};
}
function toggleOne(array,key,on=!array.includes(key)) {
  const pos=array.indexOf(key);
  if(on && pos===-1) array.push(key);
  if(!on && pos!==-1) array.splice(pos,1);
  save();
  return on;
}
function starButton(id) {
  const on=state.stars.includes(id);
  return action('star',art('star')+(on?'已收藏':'收藏'),'sub-btn',`data-id="${id}" aria-pressed="${on}"`);
}
function toggleStar(id,undo=false) {
  const on=toggleOne(state.stars,id,undo || !state.stars.includes(id));
  for(const b of Q(`[data-act="star"][data-id="${id}"]`,main)) b.outerHTML=starButton(id);
  if(current==='record') records();
  if (current==='search' && searchState.scope==='stars') listResults();
  if(!on) toast('已取消收藏 '+id,'撤销',()=>toggleStar(id,true));
  else toast(undo?'已恢复收藏 '+id:'已收藏 '+id);
}
function gradeSet(id,value) {
  if(!statuses.includes(value)) return;
  state.grade[id]=value;
  save();
  for(const b of Q(`[data-act="rate"][data-id="${id}"]`,main)) b.setAttribute('aria-pressed',String(b.dataset.value===value));
  if(current==='record') records();
  toast(id+' · '+value);
}
function ratings(id,act='rate') {
  return `<div class="ratings" role="group" aria-label="${id} 自评">${statuses.map((s,i)=>action(act,s,'rate r'+i,`data-id="${id}" data-value="${s}" aria-pressed="${act==='rate' && state.grade[id]===s}"`)).join('')}</div>`;
}
function exportState() {
  if(typeof updateClock==='function') updateClock();
  const json=JSON.stringify(validate(state).value,null,2);
  const url=URL.createObjectURL(new Blob([json],{type:'application/json'}));
  const a=document.createElement('a');
  a.href=url;
  a.download='CS-Postgrad-Guide-progress-'+new Date().toISOString().slice(0,10)+'.json';
  document.body.append(a); a.click(); a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),60000);
}
async function importFile(f) {
  if (!f) return;
  try {
    if (f.size>limit) throw new Error('文件超过 512 KiB，请选择较小的 JSON 备份');
    let raw;
    try { raw=JSON.parse((await f.text()).replace(/^\uFEFF/,'')); }
    catch { throw new Error('无法解析 JSON，请检查文件是否完整'); }
    const {value:src,unknown}=validate(raw);
    if (current!=='record') return;
    const conflicts=Object.keys(src.grade).filter(id=>state.grade[id] && src.grade[id]!==state.grade[id]);
    const merged = how => {
      if(how==='replace') return src;
      const remote=how==='remote', top=remote?src:state, other=remote?state:src;
      const mix={...state,grade:{...other.grade,...top.grade},prefs:top.prefs};
      for(const field of ['stars','checks','done','extra']) mix[field]=unique([...state[field],...src[field]]);
      for(const field of ['run','card','spot']) mix[field]=top[field] ?? other[field];
      return mix;
    };
    const counts = o => [o.stars.length,Object.keys(o.grade).length,o.done.length,o.checks.length,o.extra.length,o.run ? (o.run.done?'已结束':'进行中') : '无'];
    const row = (name,values) => `<tr><th>${name}</th>${values.map(n=>`<td>${n}</td>`).join('')}</tr>`;
    modal('预览备份',`<label>导入方式<select id="merge">
      <option value="local">合并 · 冲突时保留本机</option><option value="remote">合并 · 冲突时采用备份</option>
      <option value="replace">覆盖 · 全部使用备份</option></select></label>
      <div id="compare"></div><p>${conflicts.length} 道题的自评不同。${unknown.length?`跳过未知题号 ${unknown.slice(0,8).join('、')}（共 ${unknown.length} 个），含未知题号的练习不会导入。`:'题号全部有效。'}</p>
      <p class="muted">合并会保留两边的收藏与勾选。阅读位置、偏好、卡片和最近练习按冲突选择保留一份。覆盖会移除本机独有记录。</p>
      <div class="actions">${action('close','取消')}<button class="btn primary" id="import-ok">确认导入</button></div>`);
    const select=el('merge');
    select.onchange=()=>{
      const rows=[state,src,merged(select.value)].map(counts);
      el('compare').innerHTML=`<table><thead><tr><th>内容</th><th>本机</th><th>备份</th><th>导入后</th></tr></thead><tbody>${['收藏','自评','冲刺','清单','追加','练习'].map((name,i)=>row(name,rows.map(r=>r[i]))).join('')}</tbody></table>`;
      el('import-ok').textContent=select.value==='replace'?'确认覆盖本机记录':'确认合并';
    };
    select.onchange();
    el('import-ok').onclick=()=>{
      state=validate(merged(select.value)).value;
      close();
      resetSessionUI();
      preserveStorage=false;el('no-store').hidden= !storageBlocked;
      save();applyPrefs();records();
      toast(storageBlocked?'已导入本次会话，关闭前请导出':'已导入记录');
    };
  } catch(e) {
    modal('未导入',`<p>${esc(e.message)}。本机记录保持不变。</p>${action('close','知道了')}`);
  }
}
function erase() {
  confirmBox('清空本机记录？','收藏、自评、卡片、清单、冲刺、最近练习和显示偏好会一起移除。需要迁移时，请先取消并导出备份。','确认清空',()=>{
    state=fresh();preserveStorage=false;
    resetSessionUI();
    try{localStorage.removeItem(storageKey);storageBlocked=false;el('no-store').hidden=true;}
    catch{storageBlocked=true;el('no-store').hidden=false;}
    applyPrefs();records();
    toast(storageBlocked?'已清空本次会话，浏览器不允许访问原存储':'已清空本机记录');
  });
}
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',applyPrefs);
applyPrefs();
