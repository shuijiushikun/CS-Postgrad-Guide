// Timers accumulate active time. A refresh or navigation away always pauses a run.
let startedAt=null, revealed=false, mockMode='quick', mockProject=planProject(), runView=false;
const modeNames={quick:'快速练习', full:'综合模拟', custom:'自定义抽题', day:'七天冲刺', chain:'项目连续追问', opening:'项目开场', retry:'重练'};
const randomRows=rows=>{
  const a=[...rows];
  for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];}
  return a;
};
function formFields(id,withCount=false) {
  const select=(label,key,opts)=>`<label>${label}<select name="${key}">${choices(opts,'')}</select></label>`;
  return `<div class="filters" id="${id}">
    ${select('科目','subject',subjects)}${select('关联项目','project',projectOptions)}
    ${select('优先级','level',[['','全部优先级'],...tiers])}
    ${select('掌握情况','status',[['','全部状态'],'未自评',...statuses])}
    ${select('题单','scope',scopes)}${select('题型','type',[['','全部题型'],['通用','通用题'],['个人','个人题']])}
    ${withCount?`<label>题量<input type="number" inputmode="numeric" name="amount" min="1" max="${questions.length}" value="10"></label>`:''}
    </div>`;
}
function values(id) {
  return Object.fromEntries(Q('select,input',el(id)).map(x=>[x.name,x.value]));
}
function avail(form) {
  const f=values(form), n=filtered(f).length;
  const invalid=!!el(form).querySelector('input:invalid') || (f.amount!==undefined && !f.amount);
  el('available').textContent=n?(invalid?`题量应为 1 到 ${questions.length} 的整数`:
    `可用 ${n} 题${Number(f.amount)>n?'，所选题量较大，本次将练习全部 '+n+' 题':''}`):'暂无符合条件的题。请重置筛选或先在题目旁收藏、自评。';
  el('begin').disabled=!n || invalid;
}
function setCards(ids,replace=false) {
  if(!ids.length){toast('当前筛选没有可练的题');return;}
  const start=()=>{
    state.card={ids:unique(ids),cursor:0};
    save();navigate('cards',{play:true});
  };
  if(!replace && state.card && state.card.cursor>0 && state.card.cursor<state.card.ids.length-1 &&
    state.card.ids.join()!==ids.join()) {
    confirmBox('切换题单？','会替换当前卡片进度，收藏和自评继续保留。','切换',start);
  } else start();
}
function cardSetup() {
  const previous=state.card;
  main.innerHTML=`<div class="column">
    ${heading('自测 · 不限时','自测卡片','先自己回答，再翻面核对。用方向键切题，按空格翻面。')}
    ${previous?`<div class="notice"><strong>上次停在 ${previous.ids[previous.cursor]}　${previous.cursor+1} / ${previous.ids.length}</strong>${action('continue-card','继续卡片','btn primary')}</div>`:''}
    <div class="actions">${action('chosen-cards','精选 100 题','btn')}${action('star-cards','我的收藏','btn')}${action('weak-cards','我的薄弱项','btn')}<a href="#mock">计时抽题</a></div>
    <div class="sheet"><h2>选择题单</h2>${formFields('card-form')}
    <p id="available" role="status"></p><div class="actions">
      <button class="btn primary" id="begin">开始卡片</button>${action('shuffle-cards','打乱顺序')+action('reset-cards','重置筛选','sub-btn')}
    </div></div></div>`;
  el('card-form').onchange=()=>avail('card-form');
  el('begin').onclick=()=>setCards(idsOf(filtered(values('card-form'))));
  avail('card-form');
}
function solutionOf(q) {
  const s=$('.solution',articles.get(q.page).querySelector('[data-id="'+q.id+'"]')).cloneNode(true);
  const details=$('details',s);
  if(details){details.open=true;$('summary',details).textContent='参考回答';}
  for(const n of Q('[id]',s)) n.removeAttribute('id');
  return s.outerHTML;
}
function face(q,title=q.title) {
  return `<div class="q-meta"><span>${q.id}</span><span>${labels[q.page]}</span><span>${q.level}</span>
    <span class="tools-inline">${starButton(q.id)}</span></div>
    <h2 class="prompt">${esc(title)}</h2>`;
}
function swipe(node,callback) {
  let x=0,y=0,valid=false;
  node.addEventListener('touchstart',e=>{
    valid=e.touches.length===1 && !e.target.closest('button,a,pre,.scroll,select,input');
    if(!valid)return;
    x=e.touches[0].clientX;y=e.touches[0].clientY;
  },{passive:true});
  node.addEventListener('touchend',e=>{
    if(!valid || !e.changedTouches.length || window.getSelection()?.toString())return;
    const dx=e.changedTouches[0].clientX-x, dy=e.changedTouches[0].clientY-y;
    if(Math.abs(dx)>70 && Math.abs(dx)>2*Math.abs(dy))callback(dx<0?1:-1);
    valid=false;
  },{passive:true});
}
function cardPage() {
  const c=state.card;
  if(!c){cardSetup();return;}
  const q=pick(c.ids[c.cursor]), count=c.ids.length;
  main.innerHTML=`<div class="column narrow" id="playing-card">
    <div class="section-title"><h1>自测卡片</h1>${action('reset-cards','换题单','sub-btn')}</div>
    <div class="row"><span>${c.cursor+1} / ${count}</span><progress value="${c.cursor+1}" max="${count}" aria-label="卡片位置"></progress></div>
    <section class="sheet study">${face(q)}
      <div class="card-nav">${action('card-prev',art('left')+'上一题','btn',c.cursor?'':'disabled')}
      ${action('flip','查看要点','btn primary','aria-expanded="false" aria-controls="card-answer"')}
      ${action('card-next',c.cursor===count-1?'结束':'下一题'+art('right'),'btn')}</div>
      <div id="card-answer" hidden>${solutionOf(q)}${ratings(q.id)}</div>
    </section><p class="row">${qgo(q.id,'完整条目')}<a href="#record">复习记录</a></p>
    <p class="muted small">左右滑动或使用方向键切题。自评后可在复习记录中筛选重练。</p></div>`;
  swipe($('.study',main),delta=>moveCard(delta));
}
function moveCard(delta) {
  const c=state.card;
  if(!c || c.cursor+delta<0)return;
  if(c.cursor+delta>=c.ids.length){
    const weakIds=c.ids.filter(id=>weak(state.grade[id]));
    const rated=c.ids.filter(id=>state.grade[id]);
    main.innerHTML=`<div class="column narrow">${heading('卡片复盘','已到题单末尾',`题单共 ${c.ids.length} 题。按当前记录，${rated.length} 题有自评，其中 ${weakIds.length} 题需要回顾。`)}
      <div class="actions">${action('redo-card','再看一遍','btn primary')}${weakIds.length?action('redo-weak-card','只练薄弱项'):''}${action('reset-cards','换题单')}<a href="#record">复习记录</a></div></div>`;
  } else {c.cursor+=delta; save();cardPage();}
  scrollTo(0,0);
}
function flipCard(){
  const ans=el('card-answer');
  if(!ans)return;
  ans.hidden=!ans.hidden;
  const b=$('[data-act="flip"]');
  b.textContent=ans.hidden?'查看要点':'隐藏要点';
  b.setAttribute('aria-expanded',String(!ans.hidden));
}
function runBanner() {
  const s=state.run;
  if(!s)return '';
  return `<div class="notice"><div><strong>${s.done?'最近一次':'还有未结束的'}${modeNames[s.mode]}</strong>
    <div class="small muted">已练 ${s.cursor-countOf(s.results,'跳过')} / ${s.ids.length}　·　用时 ${timeText(s.elapsed)}</div></div>
    ${action('resume',s.done?'查看复盘':'继续练习','btn')}</div>`;
}
function planMock() {
  mockMode='full';
  mockProject=planProject();
  navigate('mock');
}
function mockSetup() {
  runView=false;
  main.innerHTML=`<div class="column">
    ${heading('计时练习','模拟面试','每次看一道题，想多练一步可以点开追问。自己计时和打分，回答不会被录音或上传。')}
    ${runBanner()}
    <div class="switches nav-switch" role="group" aria-label="练习方式">${['quick','full','custom'].map(k=>action('mode',modeNames[k],'',`data-mode="${k}" aria-pressed="${mockMode===k}"`)).join('')}</div>
    <section class="sheet" id="configure"></section>
    <section class="section-title"><h2>项目答辩</h2><a href="#projects">先选项目</a></section>
    <p>选一个项目，先练 30 秒概述或 1 分钟展开。连续追问从项目介绍开始，逐步问到验证、局限和下一步。</p>
    <div class="directory">${projects.map(p=>`<a href="#${p}--chain">${labels[p]}${art('right')}</a>`).join('')}</div></div>`;
  configure();
}
function configure() {
  const mode=mockMode,full=mode==='full',custom=mode==='custom';
  const duration=full?15:custom?10:5;
  const times=[[0,'不限时'],...[3,5,10,15,20,30,45,60].map(n=>[n,n+' 分钟'])];
  const info=custom?'按条件随机抽取不重复的题目。多个条件同时生效。':full?
    '共 8 题，英语 1 题、专业课 3 题、项目 3 题、综合 1 题。默认用你简历上的项目来回答，也可以指定一个案例。':
    '从精选题中抽 5 题。项目题只问通用问题，用自己做过的项目回答就好。';
  for (const b of Q('[data-act="mode"]',main)) b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
  el('configure').innerHTML=`<h2>${modeNames[mode]}</h2>
    ${mode==='quick'?'<svg class="desk-art" viewBox="0 0 264 176" aria-hidden="true"><use href="#desk-mark"/></svg>':''}
    <p>${info}</p>
    ${custom?formFields('mock-form',true):''}
    <div class="fields">${full?projectChoice(mockProject):''}
    <label>整场目标时长<select id="duration">${choices(times,duration)}</select></label></div>
    <p id="available" role="status"></p>
    <div class="actions"><button type="button" class="btn primary" id="begin">${art('start')}开始${modeNames[mode]}</button>
    ${custom?action('clear-mock','重置筛选','sub-btn'):''}</div>
    <p class="small muted">到时提醒，不强制交卷。离开练习页或切到后台会暂停。跳过与未作答单独记录。</p>`;
  if(custom) {
    el('mock-form').oninput=()=>avail('mock-form');
    el('mock-form').onchange=()=>avail('mock-form');
    avail('mock-form');
  }
  if(full)el('focus-project').onchange=e=>mockProject=e.target.value;
  el('begin').onclick=beginMock;
}
function beginMock() {
  const budget=Number(el('duration').value)*60;
  let ids,project='';
  if(mockMode==='quick')ids=idsOf(randomRows(featured.filter(q=>!caseStudy(q))).slice(0,5));
  if(mockMode==='full') {
    project=el('focus-project').value;
    const from=p=>randomRows(questions.filter(q=>q.page===p))[0].id;
    const selectedCourses=randomRows(courses).slice(0,3);
    const detail=project?from('project-'+project):randomRows(['16-06','16-11','16-18','16-19'])[0];
    ids=[from('english'),...selectedCourses.map(from),'16-01',randomRows(['16-03','16-04'])[0],detail,from('open-questions')];
  }
  if(mockMode==='custom'){
    const f=values('mock-form');
    if(!el('mock-form').querySelector('input').reportValidity())return;
    ids=idsOf(randomRows(filtered(f)).slice(0,Number(f.amount)));
    project=f.project;
  }
  if(!ids?.length){toast('暂无可用题目，请重置筛选');return;}
  startRun(ids,{mode:mockMode,project,budget});
}
function startRun(ids,{mode='retry',project='',day=0,budget=0}={}) {
  if(!ids.length){toast('本次没有需要练习的题目');return;}
  const start=()=>{
    const run={mode,project,day,budget,elapsed:0,results:{},ids:unique(ids),cursor:0,done:false,follow:0};
    stopClock();
    state.run=run;
    startedAt=Date.now(); revealed=false;
    save();navigate('mock',{play:true});
  };
  if(state.run && !state.run.done) {
    confirmBox('开始另一场练习？','当前场次的进度将被替换，已做的自评、收藏和冲刺勾选都会保留。','开始新练习',start);
  } else start();
}
function projectRun(p,time) {
  const ids=chains[p].map(row=>row[0]);
  startRun(time?ids.slice(0,1):ids,{mode:time?'opening':'chain',project:p,budget:time||600});
}
function updateClock() {
  if(startedAt===null || !state.run || state.run.done)return;
  const now=Date.now(), s=state.run;
  const before=Math.floor(s.elapsed/4000);
  s.elapsed=Math.min(s.elapsed+Math.max(0,now-startedAt),31536000000);startedAt=now;
  if (before!==Math.floor(s.elapsed/4000))save();
  paintClock();
}
function stopClock() {
  if(startedAt!==null){updateClock();startedAt=null;save();}
}
function paintClock() {
  const s=state.run, t=el('elapsed');
  if(!t || !s)return;
  t.textContent=timeText(s.elapsed);
  const paused=startedAt===null, overdue=s.budget>0 && s.elapsed>=1000*s.budget;
  el('overdue').hidden=!overdue;
  t.classList.toggle('overdue',overdue);
  el('pause-run').textContent=paused?'继续计时':'暂停';
  el('paused').hidden=!paused;
}
function pause(only=false) {
  if(!runView || !state.run || state.run.done)return;
  if(startedAt!==null)stopClock();
  else if(!only)startedAt=Date.now();
  paintClock();
}
setInterval(updateClock,300);
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause(true);});
function runContext(s,q) {
  const opening=s.mode==='opening';
  let prompt=q.title, note='',branch='';
  if(s.mode==='chain' || opening) {
    const step=chains[s.project].findIndex(([id])=>id===q.id);
    prompt=chains[s.project][step][1];
    const chapter=articles.get(s.project);
    if(opening) {
      const start=$('h2[id$="--chain"]',chapter).nextElementSibling;
      note=txt(s.budget===30?start:start.nextElementSibling);
    } else {
      note='追问 · '+['项目介绍','具体做法','个人职责','方案选择','遇到的困难','验证方法','适用边界','下一步'][step];
      const part=$('h2[id$="--branch"]',chapter).nextElementSibling;
      branch=`<details class="branch"><summary>还可能怎么问？</summary>${part.outerHTML}${part.nextElementSibling.outerHTML}</details>`;
    }
  } else if(s.mode==='full' && s.project && q.page.startsWith('project-')) {
    note='结合'+labels[s.project]+'作答，重点说说自己做了什么。';
  }
  return {prompt,note,branch};
}
function showRun() {
  const s=state.run;
  if(!s){mockSetup();return;}
  runView=true;
  if(s.done){showReport();return;}
  const q=pick(s.ids[s.cursor]);
  const {prompt,note,branch}=runContext(s,q);
  const title=modeNames[s.mode]+(s.day?' · 第 '+s.day+' 天':'');
  main.innerHTML=`<div id="running" class="column narrow">
    <div class="section-title"><h1>${title}</h1>${action('end','提前结束','sub-btn')}</div>
    <div class="run-strip">
     <div>第 <strong>${s.cursor+1}</strong> / ${s.ids.length} 题</div>
     <div><strong id="elapsed">${timeText(s.elapsed)}</strong>${s.budget?' / '+timeText(s.budget*1000):''}</div>
     <button class="btn" id="pause-run" data-act="pause">暂停</button>
    </div><progress aria-label="当前题序" value="${s.cursor+1}" max="${s.ids.length}"></progress><p role="status" class="hint" id="paused" hidden>计时已暂停。准备好后点「继续计时」。</p>
    <p role="status" class="hint" id="overdue" hidden>已到目标时长，可以继续作答或结束复盘。</p>
    <section class="sheet study">
     ${note?`<div class="small muted">${esc(note)}</div>`:''}${face(q,prompt)}
     <div id="follow-box"></div>
     <div class="actions">
     ${action('follow','查看追问','btn','id="follow-next"')}
     ${action('reveal-run',q.type==='通用'?'对照回答':'查看回答思路','btn','aria-expanded="false"')}${action('skip','跳过','sub-btn')}</div>
     ${branch}
     <div class="answer" hidden>${solutionOf(q)}</div>
     <div class="run-grade"><p class="muted small">自评后进入${s.cursor===s.ids.length-1?'复盘':'下一题'}。跳过不会改动之前的自评。</p>${ratings(q.id,'submit')}</div>
    </section>
   </div>`;
  paintFollow();
  paintClock();
  if(revealed)revealRun(true);
  scrollTo(0,0);
}
function revealRun(on) {
  const answer=$('.answer',main);
  if(!answer)return;
  answer.hidden=!on;revealed=on;
  const b=$('[data-act="reveal-run"]',main);
  b.setAttribute('aria-expanded',String(on));
  if(!b.dataset.label)b.dataset.label=b.textContent;
  b.textContent=on?'收起要点':b.dataset.label;
}
function paintFollow() {
  const s=state.run;
  const {follow}=pick(s.ids[s.cursor]);
  const count=Math.min(follow.length,s.follow);
  el('follow-box').innerHTML=follow.slice(0,count).map(([label,text])=>`<p class="follow"><strong>${label}</strong>　${esc(text)}</p>`).join('');
  const b=el('follow-next');
  b.textContent=count===follow.length?'收起追问':count?'下一条追问':'查看追问';
}
function nextFollow() {
  const s=state.run;
  s.follow=s.follow>=pick(s.ids[s.cursor]).follow.length?0:s.follow+1;
  save();paintFollow();
}
function endRun(){
  stopClock();
  state.run.done=true;
  save();showReport();
}
function finishEarly(){
  pause(true);
  confirmBox('现在结束练习？','当前题及后续未自评的题会标记为未作答。已经跳过的题单独保留。','结束并复盘',endRun);
}
function submitGrade(value,id) {
  const s=state.run;
  if(!s || s.done || id!==s.ids[s.cursor] || ![...statuses,'跳过'].includes(value))return;
  updateClock();
  s.results[id]=value;
  if(value!=='跳过') {
    state.grade[id]=value;
    if(s.mode==='day' && onDay(id,s.day) && !state.done.includes(id))state.done.push(id);
  }
  s.follow=0;s.cursor++;revealed=false;
  if(s.cursor===s.ids.length)endRun();
  else{save();showRun();}
}
function reportSets(s) {
  const weakIds=s.ids.filter(id=>weak(s.results[id]));
  const skipped=s.ids.filter(id=>s.results[id]==='跳过');
  const blank=s.ids.filter(id=>!s.results[id]);
  return {weakIds,skipped,blank,again:[...weakIds,...skipped,...blank]};
}
function showReport(){
  const s=state.run;
  runView=true;
  const {weakIds,skipped,blank,again}=reportSets(s);
  const asked=id=>['chain','opening'].includes(s.mode) ?
    chains[s.project].find(row=>row[0]===id)[1] : pick(id).title;
  const groups=new Map();
  for(const id of weakIds) {
    const q=pick(id), label=labels[q.page]+' · '+q.topic;
    if(!groups.has(label)) groups.set(label,[]);
    groups.get(label).push(id);
  }
  const links = ids => ids.map(id=>qgo(id)).join('　') || '无';
  const stats = [['已掌握',countOf(s.results,'已掌握')],['不熟悉',countOf(s.results,'不熟悉')],['待复习',countOf(s.results,'待复习')],['跳过',skipped.length],['未作答',blank.length]];
  main.innerHTML=`<div class="column narrow">
    ${heading('本次自评 · '+modeNames[s.mode],'练习复盘',`完成 ${s.cursor-skipped.length} / ${s.ids.length} 题　·　用时 ${timeText(s.elapsed)}`)}
    <div class="stats">${stats.map(([name,n])=>`<div><b>${n}</b>${name}</div>`).join('')}</div>
    <div class="sheet"><h2>薄弱主题</h2>
    ${groups.size?[...groups].map(([label,ids])=>`<p>${esc(label)}　${links(ids)}</p>`).join(''):'<p>本次还没有标为不熟悉或待复习的题。</p>'}
    <p>跳过　${links(skipped)}</p><p>未作答　${links(blank)}</p>
    <p class="small muted">跳过和未作答不计错误。待练题包括本次薄弱项、跳过和未作答。</p>
    <div class="actions">
    ${again.length?action('retry','只重练这些题（'+again.length+'）','btn primary'):''}
    ${weakIds.length?action('retry-weak','仅练薄弱项'):''}${action('mock-setup','换一场')}
    ${s.mode==='opening'?action('chain','接着练连续追问','btn',`data-project="${s.project}"`):''}
    ${s.day?'<a href="#sprint">返回冲刺</a>':''}<a href="#record">复习记录</a></div></div>
    <h2>逐题回看</h2><ol class="review-items">${s.ids.map(id=>`<li>${qgo(id,id+'　'+asked(id))} <span>${s.results[id]||'未作答'}</span></li>`).join('')}</ol>
    </div>`;
  scrollTo(0,0);
}
function retryRun(weakOnly=false) {
  const s=state.run;
  const {weakIds,again}=reportSets(s);
  const ids=weakOnly?weakIds:again;
  const same=['chain','opening','day'].includes(s.mode);
  startRun(ids,{mode:same?s.mode:'retry',day:s.day,project:s.project,budget:s.mode==='opening'?s.budget:0});
}
function resetSessionUI() {
  returnTo=null;
  startedAt=null; revealed=false; runView=false; searchState=newSearch(); results=[]; mockMode='quick';mockProject=planProject();
}
