// Each chapter is a clone of the offline library. Only one chapter is mounted.
let readerAnchor='', activeQuestion='', bookFlow=[];
const readPad = () => Math.ceil($('.top').getBoundingClientRect().height + ($('.reader-tools')?.getBoundingClientRect().height || 0) + 17);
function goToNode(n,offset=0) {
  if (!n) return;
  const y=scrollY+n.getBoundingClientRect().top-readPad()+offset;
  scrollTo(0,Math.max(0,y));
}
function goHeading(id,flash=false) {
  const n=el(id);
  if (!n || !main.contains(n)) { scrollTo(0,0); return; }
  if (flash) {
    n.classList.add('flash');
    setTimeout(()=>n.classList.remove('flash'),2200);
  }
  goToNode(n);
}
function updateSpot(store=false) {
  if (!articles.has(current) || !bookFlow.length) return;
  const pad=readPad();
  let low=0,high=bookFlow.length;
  while(low<high) {
    const mid=(low+high)>>1;
    if(bookFlow[mid].getBoundingClientRect().top<=pad+12) low=mid+1;
    else high=mid;
  }
  const active=bookFlow[Math.max(0,low-1)];
  const heading=active.classList.contains('question') ? pick(active.dataset.id).heading : active.id;
  if (heading !== readerAnchor) {
    readerAnchor=heading;
    const jump=el('jump');
    if(jump && Array.from(jump.options).some(i=>i.value===heading)) jump.value=heading;
    for(const link of Q('.toc a',main)) link.classList.toggle('active',link.hash==='#'+heading);
  }
  if (active.dataset.id) activeQuestion=active.dataset.id;
  else activeQuestion='';
  if(store && main.contains(active)) {
    state.spot={id:active.id,offset:Math.round(pad-active.getBoundingClientRect().top)};
    save();
  }
}
function spotName() {
  if(!state.spot) return '';
  const s=state.spot.id;
  return labels[targets.get(s)] + (s.includes('--q-')?' '+s.split('--q-')[1].slice(0,5):'');
}
function resumeReading() {
  if(!state.spot)return;
  const {id,offset}=state.spot;
  navigate(id,{offset});
}
function readerTools(article,key) {
  const items=[[key,'章节开头'], ...Q('h2[id]',article).map(h=>[h.id,txt(h)])];
  const hasQuestions=!!data.stats.counts[key];
  return `<div class="reader-tools">${action('back-list',art('left')+'列表','sub-btn', 'aria-label="返回列表"')}
    <label class="stretch"><span class="sr">切换章节</span><select id="jump">${choices(items,key)}</select></label>
    ${hasQuestions?action('quiz','自测模式','sub-btn')+action('expand-all','展开全部','sub-btn'):article.querySelector('details')?action('expand-all','展开全部','sub-btn'):''}
    ${action('appearance','Aa','sub-btn aa','aria-label="调节字号和配色"')}
    </div>`;
}
function toc(article,key) {
  const links=Q('h2[id]',article).map(h=>`<a href="#${h.id}">${esc(txt(h))}</a>`).join('');
  return `<aside class="toc" aria-label="本页目录"><h2>本页目录</h2>${links}
    <a class="muted" href="#${key}">回到开头 ${art('up')}</a></aside>`;
}
function correction(id,exercise=false) {
  const url=new URL(data.repo+'/issues/new');
  const link=data.site+'#'+(bank.has(id)?anchor(id):id);
  url.searchParams.set('template',exercise?'exercise.md':'correction.md');
  url.searchParams.set('title',(exercise?'[专项练习] ':'[纠错] ')+id);
  url.searchParams.set('body',`关联题号或章节　${id}\n页面　${link}\n\n${exercise?'练习情境与限制条件\n\n建议追问与核对要点':'需要核对的句子\n\n建议修改和适用条件'}\n\n公开依据\n\n请勿提交真实简历、联系方式或受限材料。`);
  return `<a class="minor" target="_blank" rel="noopener noreferrer" href="${esc(url.href)}">${exercise?'补充练习':'纠错'} ${art('out')}</a>`;
}
function addQuestionTools(node) {
  const id=node.dataset.id;
  const meta=$('.q-meta',node);
  meta.insertAdjacentHTML('beforeend',`<span class="tools-inline">${starButton(id)}${action('copy',art('copy'),'sub-btn',`data-id="${id}" aria-label="复制 ${id} 链接" title="复制链接"`)}</span>`);
  $('.solution',node).insertAdjacentHTML('beforebegin',action('reveal','查看要点与追问','btn reveal','aria-expanded="false"'));
  $('.solution',node).insertAdjacentHTML('beforeend',`<div class="evaluate">${ratings(id)} ${correction(id)}</div>`);
  node.insertAdjacentHTML('beforeend',`<div class="turn">${action('prev','上一题','sub-btn','data-id="'+id+'"')}${action('back-list','返回列表','sub-btn')}${action('next','下一题','sub-btn','data-id="'+id+'"')}</div>`);
  const d=$('details',node);
  if(d) d.addEventListener('toggle',()=>{
    $('summary',d).textContent=d.open?'收起参考回答':'展开参考回答';
    updateExpansion();
  });
}
function updateExpansion() {
  const b=$('[data-act="expand-all"]',main);
  if(!b)return;
  const closed=$('article details:not([open])',main) ||
    ((state.prefs.quiz || $('article.collapsed',main)) && $('.question:not(.revealed)',main));
  b.textContent=closed?'展开全部':'收起全部';
}
function reveal(node,on=true) {
  node.classList.toggle('revealed',on);
  const b=$('.reveal',node);
  b.textContent=on?'隐藏要点与追问':'查看要点与追问';
  b.setAttribute('aria-expanded',String(on));
}
function expandAll() {
  const open=$('[data-act="expand-all"]',main).textContent==='展开全部';
  const section=$('article',main);
  if(section.querySelector('.question'))section.classList.toggle('collapsed',!open && !state.prefs.quiz);
  for(const d of Q('article details',main)) d.open=open;
  for(const node of Q('.question',main)) reveal(node,open);
  updateExpansion();
}
function quizMode() {
  const keep=el(activeQuestion?anchor(activeQuestion):readerAnchor);
  const top=keep?.getBoundingClientRect().top;
  state.prefs.quiz=!state.prefs.quiz;
  $('article',main).classList.remove('collapsed');
  for(const n of Q('.question',main)) {
    reveal(n,false);
    for(const d of Q('details',n)) d.open=false;
  }
  applyPrefs();save();updateExpansion();
  if(keep) scrollBy(0,keep.getBoundingClientRect().top-top);
  toast(state.prefs.quiz?'回答和提示已收起，先自己说一遍':'已恢复口述要点');
}
function prepareChecks(article) {
  Q('li',article).forEach((li,i)=>{
    const key=checkIds[i], label=document.createElement('label'), check=document.createElement('input');
    check.type='checkbox';check.checked=state.checks.includes(key);
    check.onchange=()=>{toggleOne(state.checks,key,check.checked);paintChecks();};
    const copy=document.createElement('span');
    copy.append(...li.childNodes);label.append(check,copy);li.append(label);
  });
  $('h1',article).insertAdjacentHTML('afterend',`<div class="actions"><strong id="checked"></strong>${printButton()}${download('checklist','空白 PDF')}</div>`);
}
function paintChecks() { if(el('checked')) el('checked').textContent=`已完成 ${state.checks.length} / ${checkIds.length}`; }
function prepareProjects(article,key) {
  setupScenario(article);
  const h=$('h2[id$="--chain"]',article);
  h.insertAdjacentHTML('afterend', `<div class="actions exercise">
    ${[30,60].map(t=>action('opening',art('clock')+(t===30?'30 秒概述':'1 分钟展开'),'btn',`data-project="${key}" data-time="${t}"`)).join('')}
    ${action('chain','练 8 道连续追问','btn primary',`data-project="${key}"`)}
    <a href="#${key}--branch">易错分支</a></div>`);
  $('h1',article).insertAdjacentHTML('afterend', `<div class="inline-nav">
    <a href="#${key}--practice">切换场景</a><a href="#${key}--map">知识地图</a>
    <a href="#${key}--chain">模拟答辩</a><a href="#project-${key}--opening">项目开场</a></div>`);
  const dest=['aster','ticketflow'].includes(key)?'engineering':'research';
  const first=$('h2[id$="--h2"]',article);
  first.insertAdjacentHTML('afterend',`<p class="practice-note"><a href="#resume-${dest}">查看${dest==='engineering'?'工程':'科研'}方向的匿名样例</a>　只写亲自完成且能说明的工作。</p>`);
}
function prepareChapter(article,key) {
  let nav='';
  if(data.stats.counts[key]) {
    nav=action('practice-topic',art('layers')+'卡片自测','btn',`data-subject="${key}"`)+action('filter-topic','筛选本章','btn',`data-subject="${key}"`);
    if(courses.includes(key)) {
      const subject=Number(questions.find(q=>q.page===key).id.slice(0,2));
      nav+=download(key,'分科 PDF')+`<a href="#source-index--subject-${subject}">其他问法</a>`;
    } else if(key.startsWith('project-')) {
      const p=key.slice(8);
      nav+=p==='common'?'<a href="#projects">选项目</a>':`<a href="#${p}">业务流程</a><a href="#${p}--chain">连续追问</a>`;
    } else nav+='<a href="#oral-index">口述索引</a>';
    for (const n of Q('.question', article)) addQuestionTools(n);
  }
  if(key==='selected') {
    nav='<a class="btn primary" href="#sprint">七天冲刺</a>'+action('chosen-cards','精选自测','btn')+download('selected','精选 PDF');
    for(const h of Q('h2[id*="--day-"]',article)){
      const day=Number(h.id.slice(-1));
      h.insertAdjacentHTML('afterend',action('start-day','练习第 '+day+' 天','sub-btn',`data-day="${day}"`));
    }
  }
  if(key==='projects') nav='<a href="#project-common">项目通用问题</a><a href="#materials">简历与材料</a>'+download('defense','项目答辩 PDF');
  if(key==='checklist') prepareChecks(article);
  if(key==='coding') nav=download(key,'机试 PDF')+'<a href="#coding--route">八个专题</a>';
  if(key.startsWith('resume-')) {
    const k=key.slice(7);
    nav=download(k,'匿名 PDF','btn primary')+download(k+'-doc','空白 Word')+`<a href="#${key}--review">替换与追问</a>`;
  }
  if(key==='presentation') nav=download('slides','可编辑 PPTX','btn primary')+download('preview','PDF 预览');
  if(key==='materials') nav='<a class="btn primary" href="#resume-engineering">工程简历</a><a class="btn" href="#resume-research">科研简历</a><a class="btn" href="#presentation">汇报模板</a><a href="#checklist">准备清单</a>';
  if(key==='contribute') nav=correction('home')+correction('coding',true);
  if(nav)$('h1',article).insertAdjacentHTML('afterend',`<div class="actions lead-actions">${nav}</div>`);
  if(projects.includes(key))prepareProjects(article,key);
  for(const fig of Q('.flow',article)) {
    fig.insertAdjacentHTML('beforeend',action('zoom',art('zoom')+'放大图解','sub-btn'));
    $('svg',fig).addEventListener('click',()=>zoom(fig));
  }
  for(const h of Q('h2[id*="--ex-"]',article)) {
    h.insertAdjacentHTML('beforebegin','<div class="special-tools">'+correction(h.id,true)+'</div>');
  }
  if(packed) {
    for(const a of Q('a[data-file]',article)) a.href=a.dataset.file;
    for(const a of Q('a[href^="'+data.repo+'/tree/main/research/battery-soh"]',article)) a.href='research/battery-soh/';
    for(const a of Q('a[href^="'+data.repo+'/blob/main/"]',article)) {
      const path=a.href.slice((data.repo+'/blob/main/').length);
      if(['LICENSE','research/battery-soh/LICENSE','interview/review.tsv'].includes(path)) a.href=path;
    }
  }
}
function readChapter(key) {
  const article=articles.get(key).cloneNode(true);
  prepareChapter(article,key);
  main.innerHTML=`<div class="reader-layout"><div class="reader-body">${readerTools(article,key)}</div>${toc(article,key)}</div>`;
  $('.reader-body',main).append(article);
  el('jump').onchange=e=>navigate(e.target.value);
  bookFlow=[article,...Q('h2[id],.question',article)];
  paintChecks();applyPrefs();updateExpansion();
  readerAnchor=activeQuestion='';
}
function zoom(fig) {
  const svg=$('svg',fig).cloneNode(true);
  modal('查看图解',`<div class="zoom-box"></div><div class="actions">${action('larger','放大')+action('smaller','缩小')+action('reset-zoom','适合窗口')}</div><p class="muted">${esc(fig.dataset.alt)}</p>`,'zoom');
  $('.zoom-box',panel).append(svg);
  svg.style.width='max(100%, 820px)';
}
function resizeFigure(factor) {
  const pic=$('.zoom-box svg',panel);
  if(pic)pic.style.width=factor ? Math.min(3600,Math.max(300,pic.getBoundingClientRect().width*factor))+'px' : '100%';
}
async function copyQuestion(id) {
  const url=data.site+'#'+anchor(id);
  try{await navigator.clipboard.writeText(url);toast('已复制 '+id+' 的在线链接');}
  catch{
    modal('复制在线链接',`<label>${id}<input id="link-copy" type="text" readonly value="${esc(url)}"></label><p>选中后使用设备的复制功能。</p>`);
    el('link-copy').select();
  }
}
function turn(id,delta) {
  const q=pick(id);
  const seq=searchState.back ? searchState.seq : returnTo?.seq;
  const order=seq?.includes(id) ? seq : idsOf(questions.filter(i=>i.page===q.page));
  const next=order[order.indexOf(id)+delta];
  if(!next){toast(delta>0?'已经是最后一题':'已经是第一题');return;}
  navigate(anchor(next));
}
