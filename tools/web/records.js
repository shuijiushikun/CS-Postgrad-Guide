let recordFilter='all';
function home(){
  main.replaceChildren(el('front').content.cloneNode(true));
  let links='';
  if(state.spot)links+=action('resume-read',art('book')+'继续阅读 · '+esc(spotName()),'sub-btn');
  if(state.run && !state.run.done)links+=action('resume',art('clock')+'继续练习 · '+state.run.cursor+'/'+state.run.ids.length,'sub-btn');
  if(state.done.length)links+=`<a href="#sprint">冲刺进度 ${progressLabel()}</a>`;
  el('welcome-back').innerHTML=links;
}
function records(){
  const rated=Object.keys(state.grade);
  const stats=[['已自评',rated.length],...statuses.map(s=>[s,countOf(state.grade,s)]),['收藏',state.stars.length]];
  main.innerHTML=`<div class="column">
    ${heading('本机保存 · 无需登录','复习记录','收藏与自评分开保存。按自己的判断标记掌握程度，可随时重练。')}
    <div class="stats">${stats.map(([label,n])=>`<div><b>${n}</b>${label}</div>`).join('')}</div>
    <div class="actions">
      ${state.spot?action('resume-read',art('book')+esc(spotName())):''}
      ${state.card?action('continue-card','继续卡片'):''}
      <a href="#sprint">七天冲刺 ${progressLabel()}</a>
      <a href="#checklist">材料清单 ${state.checks.length}/${checkIds.length}</a>
    </div>
    ${runBanner()}
    <section id="backup" class="sheet">
      <h2>换设备或备份记录</h2>
      <p>复习进度、收藏和偏好存在当前浏览器里。备份里不含个人答案、简历或录音。</p>
      <p class="small muted">浏览器、设备、隐私窗口和离线文件的存储可能互相独立。清理站点数据前先导出。只导入本指南的 JSON 文件，最大 512 KiB，预览后再合并或覆盖。</p>
      <div class="actions">${action('export',art('download')+'导出记录','btn primary')+action('choose-import','导入记录')}
        <input type="file" id="import-file" accept=".json,application/json" hidden>${action('erase','清空本机记录','sub-btn danger')}</div>
    </section>
    <div class="section-title"><h2>个人题单</h2><label><span class="sr">筛选个人题单</span><select id="record-filter">
      ${choices([['all','收藏与自评'],['stars','我的收藏'],['weak','薄弱项'],...statuses],recordFilter)}
    </select></label></div>
    <div id="mine"></div></div>`;
  el('record-filter').onchange=e=>{recordFilter=e.target.value;myList();};
  el('import-file').onchange=e=>{
    const f=e.target.files[0];
    e.target.value='';
    importFile(f);
  };
  myList();
}
function myIds() {
  return unique([...state.stars,...Object.keys(state.grade)]).filter(id=>recordFilter==='all' ||
    (recordFilter==='stars'?state.stars.includes(id):recordFilter==='weak'?weak(state.grade[id]):state.grade[id]===recordFilter));
}
function myList() {
  const ids=myIds();
  el('mine').innerHTML=ids.length ? `<div class="actions">${action('my-practice','练习这 '+ids.length+' 题','btn primary')+action('my-cards','用卡片复习')}</div>
    <ul class="lines">${ids.map(id=>`<li>${qgo(id,id+'　'+pick(id).title)}
     <div class="actions">${starButton(id)} ${ratings(id)} ${action('append',state.extra.includes(id)?'移出追加':'追加到冲刺','sub-btn',`data-id="${id}"`)}</div></li>`).join('')}</ul>`
    :`<div class="empty"><h3>这份题单还是空的</h3><p>在阅读、卡片或模拟面试中点击收藏，或按口述情况自评。</p><a href="#selected">去看精选 100 题</a></div>`;
}
function startDay(day) {
  const remaining=byDay(day).filter(id=>!state.done.includes(id));
  if (pendingDay()===day) {
    navigate('mock',{play:true});
    return;
  }
  startRun(remaining.length?remaining:byDay(day),{mode:'day',day});
}
function dayList(day){
  const ids=byDay(day), done=ids.filter(id=>state.done.includes(id));
  const [title,task]=days[day-1];
  return `<details id="day-${day}" class="day">
    <summary><span>第 ${day} 天　${title}</span><span class="day-total">${done.length} / ${ids.length}</span></summary>
    <p>${day>=6?sprintAdvice(day):task}</p><div class="actions">
     ${action('start-day',done.length===ids.length?'再练一遍':'练习未完成题','btn primary',`data-day="${day}"`)}
     ${action('complete-day',done.length===ids.length?'取消整天勾选':'标记当天完成','btn',`data-day="${day}"`)}
     ${day===7?action('plan-mock','综合模拟','sub-btn')+'<a href="#checklist">准备清单</a>':''}
    </div>
    <ul>${ids.map(id=>`<li><input type="checkbox" data-check="${id}" aria-label="完成 ${id}" ${state.done.includes(id)?'checked':''}>
     ${qgo(id,id+'　'+pick(id).title)}${action('append',art(state.extra.includes(id)?'check':'plus'),'sub-btn',`data-id="${id}" aria-pressed="${state.extra.includes(id)}" aria-label="额外复习 ${id}" title="额外复习"`)}</li>`).join('')}</ul>
   </details>`;
}
function sprintAdvice(day) {
  const focus=state.prefs.focus;
  const task=day===6?'选一个熟悉的项目，谈谈为什么要做、你负责什么、具体怎么做。':'想想做项目时碰到的困难，讲讲是怎么解决的。再把没答好的题练一遍。';
  return task+(focus==='all'?' 另附五道案例题。':focus?' 另练一道'+labels[focus]+'的题。':'');
}
function pendingDay(){
  const run=state.run;
  if(!run?.day || run.done)return 0;
  return run.ids.slice(run.cursor).every(id=>byDay(run.day).includes(id))?run.day:0;
}
function sprint() {
  main.innerHTML=`<div class="column">
   ${heading('精选 100 题','七天冲刺','前五天复习专业课、英语和综合面试，最后两天练简历上的项目。自评后自动勾选，跳过的题可以下次再练。')}
   <div class="plan-choice">
    ${projectChoice(state.prefs.focus,'plan-project')}
    <p class="small muted">默认练 90 题。选一个案例加 2 题，选全部共 100 题。切换范围会保留已完成的记录。</p>
   </div>
   <div class="row"><strong id="percent"></strong><progress max="100" aria-label="已完成冲刺" id="progress"></progress></div>
   <div class="actions">${action('day-resume','接着练','btn primary')+download('sprint','空白冲刺表')+printButton()}<a href="#selected">精选题单</a></div>
   <div id="days">${days.map((_,i)=>dayList(i+1)).join('')}</div>
   <section class="sheet" id="extras"></section>
   <div class="actions"><a href="#mock">模拟面试</a><a href="#checklist">准备清单</a><a href="#record">记录与备份</a></div>
  </div>`;
  el('plan-project').onchange=e=>{
    const opened=Q('.day[open]',main).map(x=>x.id);
    state.prefs.focus=e.target.value;
    mockProject=planProject();
    save();sprint();
    for(const day of Q('.day',main))day.open=opened.includes(day.id);
    el('plan-project').focus({preventScroll:true});
  };
  for(const x of Q('[data-check]',main))x.onchange=()=>{toggleOne(state.done,x.dataset.check,x.checked);paintDays();};
  el('day-'+(remainingDay()||7)).open=true;
  paintDays();paintExtra();
}
function remainingDay() {return planRows().find(q=>!state.done.includes(q.id))?.day;}
function paintDays() {
  const {done,total}=progressCount();
  el('progress').max=total;
  el('progress').value=done;
  el('percent').textContent=`已完成 ${done} / ${total}`;
  const pending=pendingDay();
  $('[data-act="day-resume"]').textContent=pending?'继续第 '+pending+' 天':done===total?'进入综合模拟':'接着练第 '+remainingDay()+' 天';
  days.forEach((_,i)=>{
    const node=el('day-'+(i+1));
    const ids=byDay(i+1), done=ids.filter(id=>state.done.includes(id)).length;
    $('.day-total',node).textContent=done+' / '+ids.length;
    $('[data-act="complete-day"]',node).textContent=done===ids.length?'取消整天勾选':'标记当天完成';
    $('[data-act="start-day"]',node).textContent=pending===i+1?'继续本场':done===ids.length?'再练一遍':'练习未完成题';
    for(const c of Q('input',node))c.checked=state.done.includes(c.dataset.check);
  });
}
function paintExtra() {
  el('extras').innerHTML=`<h2>额外复习 · ${state.extra.length}</h2>
    <div class="actions">${action('add-weak','加入薄弱项')+action('add-stars','加入收藏')}
    ${state.extra.length?action('extra-practice','练这些题','btn primary'):''}</div>
    <ul class="lines">${state.extra.map(id=>`<li>${qgo(id,id+'　'+pick(id).title)}
    ${action('append','移除','sub-btn',`data-id="${id}"`)}</li>`).join('')}</ul>`;
  for(const b of Q('#days [data-act="append"]')) {
    const inList=state.extra.includes(b.dataset.id);
    b.setAttribute('aria-pressed',String(inList));b.innerHTML=art(inList?'check':'plus');
  }
}
function addExtra(ids){
  const old=state.extra.length;
  state.extra=unique([...state.extra,...ids]);
  save();paintExtra();
  toast(state.extra.length>old?'已加入 '+(state.extra.length-old)+' 题':'这些题都在列表里了');
}
function downloadsPage(){
  const groups=unique(assets.map(x=>x.group));
  main.innerHTML=`<div class="column" id="downloads">
    ${heading('资料库 · '+data.version,'下载中心',exercisesNote)}
    <div class="notice"><div>${packed?'当前在完整资料包内。下列文件可直接打开。':'所有资料下载后均可离线使用。课程、外部仓库与在线题目链接需联网。'}
    <div class="small muted">${packed?'如需重新下载整包，请联网访问 GitHub。':'免登录。手机预览功能可能限制脚本，离线练习请用浏览器打开 HTML。'}</div></div>
    ${download(packed?'offline':'bundle',packed?'离线练习册':'完整资料包','btn primary')}</div>
    <div class="inline-nav">${groups.map((name,i)=>`<a href="#dl-${i}">${name}</a>`).join('')}</div>
    ${groups.map((name,i)=>`<section id="dl-${i}"><h2>${name}</h2>
    <div class="resources">${assets.filter(x=>x.group===name).map(x=>{
      const kind=x.file.split('.').pop().toUpperCase();
      const size=x.size || (x.id==='offline'?'当前文件':x.id==='bundle'?'见发布页':'见附件');
      return `<div class="resource"><span class="format ${kind}">${kind}</span><div><h3>${x.label}</h3>
      <div class="small muted">${x.scope}</div></div><span class="small muted">${size}</span>${download(x.id,packed && x.id!=='bundle'?'打开':'下载','btn')}</div>`;
    }).join('')}</div></section>`).join('')}
    <p class="muted">匿名示例，按本人实际经历填写。文档与模板采用 CC BY-NC-SA 4.0。电池示例代码采用 MIT。<a href="${data.repo}/releases/tag/${data.version}" target="_blank" rel="noopener noreferrer">查看发布说明</a></p>
    </div>`;
}
