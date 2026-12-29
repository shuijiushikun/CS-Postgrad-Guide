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
  let active=bookFlow[Math.max(0,low-1)];
  // Near the end, a chosen heading may have too little text below it to reach the top.
  const atEnd=scrollY+innerHeight>=document.documentElement.scrollHeight-1;
  if(atEnd && routeId!==current) {
    const chosen=el(routeId);
    if(chosen?.matches('h2') && main.contains(chosen) && chosen.getBoundingClientRect().top>pad)
      active=chosen;
  }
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
    const offset=Math.round(pad-active.getBoundingClientRect().top);
    state.spot={id:active.id,offset:atEnd && active.id===routeId ? Math.max(0,offset) : offset};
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
  url.searchParams.set('title',(exercise?'[补充练习] ':'[纠错] ')+id);
  url.searchParams.set('body',`关联题号或章节　${id}\n页面　${link}\n\n${exercise?'想补充的内容\n\n建议的追问与回答要点':'需要核对的句子\n\n建议修改和适用条件'}\n\n公开依据\n\n请勿提交真实简历、联系方式或受限材料。`);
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
  toast(state.prefs.quiz?'回答和提示已收起，先自己说一遍':'已显示回答要点');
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

function prepareFigureIndex(article) {
  const table=$('#projects--diagrams + p + .scroll',article);
  const list=document.createElement('nav');
  list.className='figure-index';
  list.setAttribute('aria-label','按项目浏览图解');
  for(const tr of Q('tbody tr',table)) {
    const [project,business,...tech]=Q('a',tr);
    const row=document.createElement('div');
    const group=document.createElement('div');
    business.insertAdjacentHTML('beforeend',art('right'));
    group.append(...tech);row.append(project,business,group);list.append(row);
  }
  table.replaceWith(list);
}
function prepareProjects(article,key) {
  setupScenario(article);
  const h=$('h2[id$="--chain"]',article);
  h.insertAdjacentHTML('afterend', `<div class="actions exercise">
    ${[30,60].map(t=>action('opening',art('clock')+(t===30?'30 秒概述':'1 分钟展开'),'btn',`data-project="${key}" data-time="${t}"`)).join('')}
    ${action('chain','练 8 道连续追问','btn primary',`data-project="${key}"`)}
    <a href="#${key}--branch">可能的追问</a></div>`);
  const artStart=$('h2[id*="--tech-"]',article);
  $('h1',article).insertAdjacentHTML('afterend', `<div class="inline-nav">
    <a href="#${projectRoutes[key]}">学习路线</a><a href="#${key}--h0">项目流程</a><a href="#${artStart.id}">技术图解</a><a href="#${key}--practice">动手试试</a>
    <a href="#${key}--h2">简历写法</a><a href="#${key}--map">相关知识点</a>
    <a href="#project-${key}">面试题</a><a href="#${key}--chain">模拟答辩</a>${download('diagrams','图册 PDF','atlas-link')}</div>`);
  const dest=['aster','ticketflow'].includes(key)?'engineering':'research';
  const first=$('h2[id$="--h2"]',article);
  first.insertAdjacentHTML('afterend',`<p class="practice-note"><a href="#resume-${dest}">查看${dest==='engineering'?'工程':'科研'}方向的匿名样例</a>　</p>`);
}
// These previews come from the same Word documents as the downloads.
function resumeFiles(kind) {
  return download(kind+'-doc','空白 Word','btn primary') + download(kind+'-sample','样例 Word') + download(kind,'样例 PDF');
}
function resumeChoice(article) {
  const cards=document.createElement('div');
  cards.className='resume-options';
  for (const [kind,detail] of [['engineering','横排联系方式 · 两段开发项目'],['research','校徽和照片位 · 两段科研经历']]) {
    const title=labels['resume-'+kind];
    const item=document.createElement('section');
    item.innerHTML=`<a class="resume-link" href="#resume-${kind}">
      <strong>${title}${art('right')}</strong><span>${detail}</span>
      <img loading="lazy" width="1251" height="1769" alt="${title}单页样例，查看样例和空白版式">
      </a><div class="resume-files">${resumeFiles(kind)}</div>`;
    $('img',item).src=data.resumes[kind].sample;
    cards.append(item);
  }
  $('.scroll',article).replaceWith(cards);
}
function resumePreview(article,kind) {
  const box=document.createElement('div');
  box.className='resume-preview';
  const title=labels['resume-'+kind];
  box.innerHTML=`<div class="resume-bar">
    <div role="group" aria-label="选择简历预览"><button type="button" data-view="sample">填写样例</button>
    <button type="button" data-view="blank">空白模板</button></div>
    <button type="button" class="sub-btn resume-zoom">${art('zoom')}放大查看</button></div>
    <button type="button" class="resume-page"><img width="1251" height="1769" alt=""></button>`;
  const page=$('.resume-page',box), img=$('img',page);
  const options=Q('button[data-view]',box);
  const choose=b=>{
    for(const button of options)button.setAttribute('aria-pressed',String(b===button));
    img.src=data.resumes[kind][b.dataset.view];
    img.alt=title+' · '+txt(b);
    page.setAttribute('aria-label','放大查看'+img.alt);
  };
  for(const b of options)b.onclick=()=>choose(b);
  choose(options[0]);
  page.onclick=$('.resume-zoom',box).onclick=()=>{
    modal(img.alt,`<p class="resume-pan">可上下左右滑动查看整页</p><div class="resume-viewport" role="region" aria-label="滚动查看简历" tabindex="0"></div>`,'resume-dialog');
    const viewport=$('.resume-viewport',panel);
    viewport.append(img.cloneNode());
    viewport.focus({preventScroll:true});
  };
  $('h1',article).nextElementSibling.after(box);
}
function prepareChapter(article,key) {
  let nav='';
  if(key==='learning' || key.startsWith('route-'))prepareLearning(article,key);
  if(data.stats.counts[key]) {
    nav=action('practice-topic',art('layers')+'卡片自测','btn',`data-subject="${key}"`)+action('filter-topic','筛选本章','btn',`data-subject="${key}"`);
    if(courses.includes(key)) {
      const subject=Number(questions.find(q=>q.page===key).id.slice(0,2));
      nav+=download(key,'分科 PDF')+`<a href="#source-index--subject-${subject}">其他问法</a>`;
    } else if(key.startsWith('project-')) {
      const p=key.slice(8);
      nav+=p==='common'?'<a href="#projects">选项目</a>':`<a href="#${p}">业务流程</a><a href="#${$('h2[id*="--tech-"]',articles.get(p)).id}">技术图解</a><a href="#${p}--chain">连续追问</a>`;
    } else nav+='<a href="#oral-index">更多问法</a>';
    for (const n of Q('.question', article)) addQuestionTools(n);
  }
  if(key==='selected') {
    for (const a of Q('li a',article)) {
      const [id,...title]=txt(a).split('　');
      const marker=document.createElement('span');
      marker.textContent=id;
      a.replaceChildren(marker,title.join('　'));
    }
    nav='<a class="btn primary" href="#sprint">七天冲刺</a>'+action('chosen-cards','精选自测','btn')+download('selected','精选 PDF');
    for(const h of Q('h2[id*="--day-"]',article)){
      const day=Number(h.id.slice(-1));
      const focus=state.prefs.focus;
      const scope=focus==='all'?'全部案例':focus?labels[focus]:'只练通用题';
      const label='练习第 '+day+' 天'+(day>=6?' · '+scope:'');
      h.insertAdjacentHTML('afterend',action('start-day',label,'sub-btn',`data-day="${day}"`)+
        (day>=6?'<a class="sub-btn" href="#sprint">改选项目</a>':''));
    }
  }
  if(key==='projects') nav='<a href="#learning">学习路线</a><a href="#projects--diagrams">技术图解</a><a href="#project-common">项目通用问题</a><a href="#materials">简历与材料</a>'+download('defense','项目答辩 PDF');
  if(key==='checklist') prepareChecks(article);
  if(key==='english') nav+='<a href="#spoken">自我介绍与口语练习</a>';
  if(key==='open-questions') nav+='<a href="#situations">临场应对</a>';
  if(key==='deep-learning') nav+='<a href="#route-dl">深度学习路线</a><a href="#ai">AI 常见考点</a>';
  if(key==='project-common') nav+='<a href="#research-practice">科研项目怎么讲</a>';
  if(key==='coding') article.insertAdjacentHTML('beforeend', '<div class="actions">'+download(key,'保存三个网站的链接 · PDF')+'</div>');
  if(key.startsWith('resume-')) {
    const k=key.slice(7);
    resumePreview(article,k);
    nav=resumeFiles(k)+`<a href="#${key}--review">填写建议和追问</a>`;
  }
  if(key==='presentation') nav=download('slides','可编辑 PPTX','btn primary')+download('preview','PDF 预览');
  if(key==='materials') {
    resumeChoice(article);
    nav='<a class="btn primary" href="#resume-engineering">工程简历</a><a class="btn" href="#resume-research">科研简历</a><a href="#presentation">汇报模板</a><a href="#checklist">准备清单</a>';
  }
  if(key==='contribute') nav=correction('home')+correction('home',true);
  if(nav)$('h1',article).insertAdjacentHTML('afterend',`<div class="actions lead-actions">${nav}</div>`);
  if(key==='projects')prepareFigureIndex(article);
  if(projects.includes(key))prepareProjects(article,key);
  for(const fig of Q('.flow',article)) {
    const technical=fig.classList.contains('technical');
    if(technical) {
      const head=fig.previousElementSibling.previousElementSibling;
      head.dataset.figure=String(Q('figure.technical',article).indexOf(fig)+1).padStart(2,'0');
      const links=fig.nextElementSibling;
      links.classList.add('figure-links');
      const [problems,sources]=['关联题','依据'].map(s=>{
        const group=document.createElement('span');
        group.className='diagram-sources';
        const title=document.createElement('strong');
        title.textContent=s;group.append(title);return group;
      });
      for(const link of Q('a',links)) (link.hash.includes('--q-')?problems:sources).append(link);
      links.replaceChildren(problems);
      if(sources.childElementCount>1)links.append(sources);
    }
    fig.insertAdjacentHTML('beforeend','<div class="figure-tools">'+action('zoom',art('zoom')+'放大图解','sub-btn')
      +action('save-figure',art('download')+'下载 SVG','sub-btn')+'</div>');
    $('svg',fig).addEventListener('click',()=>zoom(fig));
  }
  if(Q('h2[id*="--ex-"]',article).length) article.insertAdjacentHTML('beforeend','<div class="special-tools">'+correction(key,true)+'</div>');
  if(packed) {
    for(const a of Q('a[data-file]',article)) a.href=localFile(a.dataset.file);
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
  if(key==='coding') {
    main.innerHTML='<div class="column"></div>';
    for(const h of Q('h2',article)) {
      const group=document.createElement('section');
      group.className='site-link';
      h.before(group);
      group.append(h,h.nextElementSibling);
    }
    $('.column',main).append(article);
    bookFlow=[article,...Q('h2',article)];
    readerAnchor=activeQuestion='';
    return;
  }
  main.innerHTML=`<div class="reader-layout"><div class="reader-body">${readerTools(article,key)}</div>${toc(article,key)}</div>`;
  $('.reader-body',main).append(article);
  el('jump').onchange=e=>navigate(e.target.value);
  bookFlow=[article,...Q('h2[id],.question',article)];
  paintChecks();applyPrefs();updateExpansion();
  readerAnchor=activeQuestion='';
}

function saveFigure(fig) {
  const svg=$('svg',fig);
  const markup=new XMLSerializer().serializeToString(svg);
  const blob=new Blob([markup],{type:'image/svg+xml;charset=utf-8'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download=fig.dataset.src.split('/').pop();
  document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
// Stay in the same chapter when turning pages in the viewer. The reading position never moves.
function zoom(fig) {
  const figures=Q('figure.flow',fig.closest('article'));
  const turn=delta=>{
    const idx=figures.indexOf(fig)+delta;
    if(idx<0 || idx>=figures.length)return;
    fig=figures[idx];
    const svg=$('svg',fig).cloneNode(true);
    const heading=Q('h2',fig.closest('article')).filter(n=>n.compareDocumentPosition(fig)&Node.DOCUMENT_POSITION_FOLLOWING).pop();
    el('dlg-title').textContent=heading ? txt(heading) : '查看图解';
    const box=$('.zoom-box',panel);
    box.replaceChildren(svg);
    if (svg.viewBox.baseVal.width>780 && box.clientWidth<700) svg.style.width='890px';
    else resizeFigure(0);
    box.scrollTo(0,0);
    figureScrollHint(box);
    $('.diagram-description',panel).textContent=fig.dataset.alt;
    $('.diagram-count',panel).textContent=(idx+1)+' / '+figures.length;
    $('.diagram-prev',panel).disabled=!idx;
    $('.diagram-next',panel).disabled=idx===figures.length-1;
  };
  modal('查看图解',`<div class="figure-bar">
    <div class="figure-pager"><button type="button" class="sub-btn diagram-prev">上一张</button>
    <span class="diagram-count" aria-live="polite"></span><span class="pan-hint" hidden>拖动查看细节</span><button type="button" class="sub-btn diagram-next">下一张</button></div>
    <div class="figure-scale">${action('smaller','缩小','sub-btn')+action('larger','放大','sub-btn')+action('reset-zoom','适合窗口','sub-btn')}
    <button type="button" class="sub-btn save-svg">${art('download')}下载 SVG</button></div></div>
    <div class="zoom-box" role="region" tabindex="0" aria-label="放大后可上下左右滚动看图"></div>
    <p class="diagram-description muted"></p>`,'zoom');
  $('.diagram-prev',panel).onclick=()=>turn(-1);
  $('.diagram-next',panel).onclick=()=>turn(1);
  $('.save-svg',panel).onclick=()=>saveFigure(fig);
  const viewport=$('.zoom-box',panel);
  viewport.ondblclick=()=>resizeFigure(1.4);
  viewport.onpointerdown=e=>{
    if(e.pointerType!=='mouse'||e.button!==0||!viewport.classList.contains('pannable'))return;
    e.preventDefault();
    viewport.setPointerCapture(e.pointerId);
    const x=viewport.scrollLeft+e.clientX, y=viewport.scrollTop+e.clientY;
    viewport.onpointermove=ev=>viewport.scrollTo(x-ev.clientX,y-ev.clientY);
  };
  viewport.onlostpointercapture=()=>{viewport.onpointermove=null;};
  turn(0);
}
function figureScrollHint(box) {
  const pan=box.scrollWidth>box.clientWidth+2 || box.scrollHeight>box.clientHeight+2;
  box.classList.toggle('pannable',pan);
  $('.pan-hint',panel).hidden=!pan;
}
function resizeFigure(factor) {
  const pic=$('.zoom-box svg',panel);
  if(!pic)return;
  const box=pic.parentElement;
  if(!factor){
    const vb=pic.viewBox.baseVal;
    const aspect=vb.width && vb.height ? vb.width/vb.height : 1;
    const limit=parseFloat(getComputedStyle(box).maxHeight);
    const width=Math.min(box.clientWidth,limit*aspect);
    pic.style.width=Math.floor(width)+'px';
    box.scrollTo(0,0);
    figureScrollHint(box);
    return;
  }
  const oldWidth=pic.getBoundingClientRect().width;
  const width=Math.min(3900,Math.max(240,oldWidth*factor));
  const ratio=width/oldWidth;
  const x=Math.min(oldWidth,box.clientWidth)/2+box.scrollLeft;
  const y=box.scrollTop+box.clientHeight/2;
  pic.style.width=width+'px';
  box.scrollTo(x*ratio-box.clientWidth/2,y*ratio-box.clientHeight/2);
  figureScrollHint(box);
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
