const mobile=matchMedia('(max-width: 920px)');
function menu(open) {
  const button=$('.menu');
  const was=side.classList.contains('open');
  const show=!!(open && mobile.matches);
  side.classList.toggle('open',show);
  document.body.classList.toggle('no-scroll',show);
  el('shade').hidden=!show;
  side.inert=mobile.matches && !show;
  $('.workspace').inert=show;
  button.setAttribute('aria-expanded',String(show));button.setAttribute('aria-label',show?'关闭目录':'打开目录');
  if(show) ($('a[aria-current]',side)||$('a',side)).focus();
  else if(was) button.focus({preventScroll:true});
}
mobile.addEventListener('change',()=>menu(false));
menu(false);
if('scrollRestoration' in history)history.scrollRestoration='manual';
function canonical(value) {
  let id=value;
  try{id=decodeURIComponent(id);}catch{return 'home';}
  if(!id || ['dots','leaf','right','active','library'].includes(id))return 'home';
  if(oldCoding(id))return 'coding';
  if(id==='hits')return 'search';
  if(id==='open-questions--q-10-13' || /^(q-)?10-13$/.test(id))return anchor('10-09');
  const short=id.replace(/^q-/,'');
  if(bank.has(short))return anchor(short);
  return id;
}
function locate(id) {
  if(targets.has(id)) return targets.get(id);
  if(['learn','subjects'].includes(id)) return 'home';
  if(/^dl-[0-4]$/.test(id))return 'downloads';
  if(/^day-[1-7]$/.test(id))return 'sprint';
  if(['backup','mine'].includes(id))return 'record';
  return validKey(labels,id) ? id : '';
}
function snapshot() {
  if(!current)return;
  if(current==='search')searchState.y=scrollY;
  if(articles.has(current))updateSpot(true);
  const props={...history.state,y:Math.floor(scrollY),route:routeId,play:runView || !!el('playing-card')};
  try{history.replaceState(props,'');}catch{}
}
function navigate(id,options={}) {
  const dest=canonical(id);
  if(!options.returning && !dest.includes('--q-') && !['hits','search'].includes(dest))returnTo=null;
  snapshot();
  if(dest==='search' && current==='search' && !options.restore)searchState.y=0;
  const props={route:dest,play:!!options.play};
  const hash='#'+encodeURIComponent(dest);
  try {
    history[dest===routeId?'replaceState':'pushState'](props,'',hash);
  } catch {
    location.hash=hash;
  }
  show(dest,options);
}
let lastURL='', scrollTask, scrollSave;
function show(id,options={}) {
  const key=locate(id);
  clearTimeout(scrollSave);cancelAnimationFrame(scrollTask);
  if(current==='mock' && runView && !(key==='mock' && options.play)) {stopClock();revealed=false;}
  if(current==='search' && key!=='search') searchState.back=!!options.hit;
  if(key==='home' || key==='search')searchState.back=false;
  const reuse=key===current && articles.has(key) && !options.hit && !options.history;
  current=key; routeId=id; lastURL=location.href;
  close();menu(false);
  if(!reuse)bookFlow=[];
  if(key!=='mock')runView=false;
  if(!key) {
    main.innerHTML=`<div class="column">${heading('链接提示','没有找到这一页','可用原题号或关键词重新搜索。')}<a class="btn primary" href="#search">搜索题库</a></div>`;
  } else if(key==='home')home();
  else if(key==='search')searchPage();
  else if(key==='cards')options.play ? cardPage() : cardSetup();
  else if(key==='mock')options.play ? showRun() : mockSetup();
  else if(key==='record')records();
  else if(key==='downloads')downloadsPage();
  else if(key==='sprint')sprint();
  else if(articles.has(key) && !reuse)readChapter(key);
  setView(labels[key] || '链接提示');
  if(!reuse)main.focus({preventScroll:true});
  if(key==='sprint' && id!==key && el(id))el(id).open=true;
  if(options.openDays)for(const d of Q('.day',main))d.open=options.openDays.includes(d.id);
  if(options.hit) {
    focusHit(options.hit);
  } else if(options.y!=null)scrollTo(0,options.y);
  else if(key==='search' && options.restore)scrollTo(0,searchState.y);
  else if(key==='search') {scrollTo(0,0);el('query').focus({preventScroll:true});}
  else if(options.offset!=null)goToNode(el(id),options.offset);
  else if(id && id!==key) {
    let target=id;
    if(id.includes('-follow-') && el(id)){
      if(state.prefs.quiz)target=el(id).closest('.question').id;
      else {
        const d=el(id).closest('details');
        if(d)d.open=true;
      }
    }
    goHeading(target,true);
  } else scrollTo(0,0);
  sizeTables();updateSpot(false);schedulePosition();
  if(!mobile.matches) {
    const n=$('a[aria-current]',side);
    if(n && (n.offsetTop<side.scrollTop || n.offsetTop+n.offsetHeight>side.scrollTop+side.clientHeight))side.scrollTop=Math.max(0,n.offsetTop-90);
  }
}
function schedulePosition(){
  cancelAnimationFrame(scrollTask);
  scrollTask=requestAnimationFrame(()=>{
    el('back-up').hidden=scrollY<720 || runView;
    updateSpot(false);
  });
  clearTimeout(scrollSave);
  if(articles.has(current))scrollSave=setTimeout(()=>updateSpot(true),340);
}
function fromHistory(){
  const id=canonical(location.hash.slice(1));
  const p=history.state?.route===id ? history.state : {};
  if(current==='search')searchState.y=scrollY;
  show(id,{history:true,play:p.play,y:p.y,restore:id==='search'});
}
window.addEventListener('popstate',fromHistory);
window.addEventListener('hashchange',()=>{if(lastURL!==location.href)fromHistory();});
window.addEventListener('scroll',schedulePosition,{passive:true});
function sizeTables() {
  for(const t of Q('.scroll',main))t.classList.toggle('fits',t.scrollWidth<=t.clientWidth+1);
}
window.addEventListener('resize',()=>{sizeTables();schedulePosition();});
window.addEventListener('pagehide',()=>{stopClock();snapshot();});
document.addEventListener('visibilitychange',()=>{if(document.hidden)snapshot();});
window.addEventListener('pageshow',e=>{if(e.persisted)paintClock();});
Object.assign(actions,{
  menu:()=>menu(!side.classList.contains('open')), 'close-menu':()=>menu(false), close,
  top:()=>{scrollTo(0,0);main.focus({preventScroll:true});},
  appearance, quiz:quizMode, 'expand-all':expandAll, 'back-list':restoreList,
  'resume-read':resumeReading, 'practice-topic':b=>setCards(idsOf(filtered({subject:b.dataset.subject}))),
  'filter-topic':b=>searchFor({subject:b.dataset.subject}),
  reveal:b=>{reveal(b.closest('.question'),b.getAttribute('aria-expanded')!=='true');updateExpansion();},
  'save-figure':b=>saveFigure(b.closest('figure')),
  zoom:b=>zoom(b.closest('figure')),larger:()=>resizeFigure(1.4),smaller:()=>resizeFigure(.72),'reset-zoom':()=>resizeFigure(0),
  copy:b=>copyQuestion(b.dataset.id),star:b=>toggleStar(b.dataset.id),
  rate:b=>gradeSet(b.dataset.id,b.dataset.value),
  prev:b=>turn(b.dataset.id,-1),next:b=>turn(b.dataset.id,1),
  'clear-search':()=>searchFor(),more:()=>{
    const count=searchState.count;searchState.count+=60;paintHits();
    Q('.result',main)[count]?.focus({preventScroll:true});
  },
  'study-matches':()=>setCards(searchState.seq),
  'chosen-cards':()=>setCards(idsOf(featured)),'star-cards':()=>setCards(state.stars),
  'weak-cards':()=>setCards(idsOf(filtered({scope:'weak'}))),
  'continue-card':()=>navigate('cards',{play:true}),'reset-cards':()=>navigate('cards'),
  'shuffle-cards':()=>setCards(idsOf(randomRows(filtered(values('card-form'))))),
  'card-prev':()=>moveCard(-1),'card-next':()=>moveCard(1),flip:flipCard,
  'redo-card':()=>setCards(state.card.ids,true), 'redo-weak-card':()=>setCards(state.card.ids.filter(id=>weak(state.grade[id])),true),
  'mock-setup':()=>navigate('mock'),resume:()=>navigate('mock',{play:true}),
  'clear-mock':configure, mode:b=>{mockMode=b.dataset.mode;configure();},
  chain:b=>projectRun(b.dataset.project,0),opening:b=>projectRun(b.dataset.project,Number(b.dataset.time)),
  pause:()=>pause(),follow:nextFollow,'reveal-run':()=>revealRun(!revealed),
  skip:()=>submitGrade('跳过',state.run.ids[state.run.cursor]),submit:b=>submitGrade(b.dataset.value,b.dataset.id),
  end:finishEarly, retry:()=>retryRun(),
  'retry-weak':()=>retryRun(true),
  'my-practice':()=>startRun(myIds()), 'my-cards':()=>setCards(myIds()),
  export:exportState,'choose-import':()=>el('import-file').click(),erase,
  append:b=>{
    const on=toggleOne(state.extra,b.dataset.id);
    if(current==='record')myList();else paintExtra();
    toast(on?'已追加到冲刺复习':'已移出追加题');
  },
  'add-weak':()=>addExtra(idsOf(filtered({scope:'weak'}))), 'add-stars':()=>addExtra(state.stars),
  'extra-practice':()=>startRun(state.extra),'start-day':b=>startDay(Number(b.dataset.day)),
  'complete-day':b=>{
    const ids=byDay(Number(b.dataset.day));
    state.done=ids.every(id=>state.done.includes(id)) ? state.done.filter(id=>!ids.includes(id)) : unique([...state.done,...ids]);
    save();paintDays();
  },
  'plan-mock':planMock,
  'day-resume':()=>{
    if(pendingDay())navigate('mock',{play:true});
    else if(!remainingDay())planMock();
    else startDay(remainingDay());
  },
  print:()=>{
    const folded=Q('.day:not([open])',main);
    for(const d of folded)d.open=true;
    window.addEventListener('afterprint',()=>{for(const d of folded)d.open=false;},{once:true});
    window.print();
  }
});
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-act]');
  if(b && actions[b.dataset.act]){e.preventDefault(); actions[b.dataset.act](b);return;}
  const a=e.target.closest('a[href^="#"]');
  if(!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.defaultPrevented || e.button!==0)return;
  e.preventDefault();
  if(a.classList.contains('skip')) {main.focus();return;}
  const hit=a.hasAttribute('data-hit') ? results[Number(a.dataset.hit)] : null;
  const dest=a.hash.slice(1);
  if(hit) returnTo=null;
  else if(dest.includes('--q-') && main.contains(a) && !data.stats.counts[current] && current!=='search'){
    const ids=Q('a[href*="--q-"]',main).map(x=>x.hash.split('--q-')[1]).filter(id=>bank.has(id));
    returnTo={key:current,seq:unique(ids),y:scrollY,play:runView || !!el('playing-card'),
      openDays:Q('.day[open]',main).map(d=>d.id)};
  }
  navigate(dest,{hit});
});
document.addEventListener('keydown',e=>{
  if(dialog.open || e.defaultPrevented || e.isComposing || e.altKey || e.metaKey || e.ctrlKey)return;
  if(e.key==='Escape'){
    if(side.classList.contains('open'))menu(false);
    else if(e.target.tagName==='INPUT')e.target.blur();
    return;
  }
  if(e.target.closest('input,select,textarea,[contenteditable]'))return;
  if(e.key==='/'){
    e.preventDefault();
    if(current!=='search')navigate('search');
    el('query').focus();el('query').select();return;
  }
  if(side.classList.contains('open'))return;
  const delta=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;
  if(el('playing-card')){
    if(delta){e.preventDefault();moveCard(delta);}
    else if(e.code==='Space' && !e.target.closest('button,a,summary')){e.preventDefault();flipCard();}
  } else if(delta && activeQuestion && articles.has(current) && !e.target.closest('.scroll,pre')) {
    e.preventDefault();turn(activeQuestion,delta);
  }
});
const first=canonical(location.hash.slice(1));
const previous=history.state?.route===first?history.state:{};
show(first,{play:previous.play || (first==='mock' && state.run && !state.run.done), y:previous.y});
