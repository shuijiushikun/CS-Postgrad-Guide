// The query and result list live in memory. Search never leaves this page.
const synonyms=[
 ['os','操作系统'],['ds','数据结构'],['计网','计算机网络'],['计组','计算机组成'],['db','数据库'],['dbms','数据库管理系统'],
 ['cpu','处理器','中央处理器'],['虚存','虚拟内存','虚拟存储'],['tlb','快表','地址转换缓存'],
 ['缓存','cache','高速缓存'],['fifo','先进先出'],['rr','时间片轮转'],['sjf','短作业优先','最短作业优先'],
 ['ip','互联网协议'],['dns','域名系统','域名解析'],['tcp','传输控制协议'],['udp','用户数据报协议'],
 ['https','安全超文本传输协议'],['arp','地址解析协议'],['ipv4','网际协议版本4'],['nat','网络地址转换'],
 ['rtt','往返时间'],['cwnd','拥塞窗口'],['bfs','广度优先','宽度优先'],['dfs','深度优先'],['dp','动态规划'],
 ['bst','二叉搜索树','二叉排序树'],['hash','哈希','散列'],['b+树','b+ tree'],['avl','平衡二叉树'],
 ['acid','事务特性','事务的四个特性'],['mvcc','多版本并发控制'],['索引','index'],
 ['ml','机器学习'],['dl','深度学习'],['cnn','卷积神经网络'],['rnn','循环神经网络'],
 ['lstm','长短期记忆'],['llm','大语言模型','大模型'],['mcp','模型上下文协议'],['rl','强化学习'],
 ['rag','检索增强生成'],['agent','智能体'],['sft','监督微调'],['bn','batchnorm','批量归一化'],
 ['nms','非极大值抑制'],['iou','交并比'],['attention','注意力'],['soh','健康状态'],['简历','resume'],
 ['hello-agents','hello agents'],['learn-claude-code','learn-claudecode','learn claude code'],
 ['租卡','租用 GPU'],['学生券','学生优惠','额度券','抵扣金'],
 ['c++','cpp'],['mock','模拟面试'],['自我介绍','introduce yourself']
];
const clean = s => String(s || '').normalize('NFKC').trim().toLowerCase().replace(/[‐‑‒–—－]/g,'-');
const norm = s => clean(s).replace(/\s+/g,'');
function tokens(term) {
  const word=clean(term).replace(/^(?:q-)?(\d{1,2})[. -](\d{1,2})$/,(_,a,b)=>a.padStart(2,'0')+'-'+b.padStart(2,'0'));
  const group=synonyms.find(row=>row.some(v=>norm(v)===norm(word)));
  return unique([word,...(group||[])]).filter(Boolean);
}
function match(s,terms) {
  const n=norm(s);
  return terms.some(t=>n.includes(norm(t)));
}
function marked(s,terms) {
  if(!terms.length) return esc(s);
  const p=terms.map(v=>v.split(/\s+/).map(part=>part.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('\\s*')).join('|');
  const re=new RegExp('('+p+')','giu');
  return s.split(re).map((v,i)=>i%2?' <mark>'+esc(v)+'</mark> ':esc(v)).join('').replace(/ <mark>/g,'<mark>').replace(/<\/mark> /g,'</mark>');
}
function excerpt(text,terms) {
  const n=clean(text);
  const i=Math.max(0,...terms.map(w=>n.indexOf(w)).filter(n=>n!==-1).slice(0,1));
  const start=Math.max(0,i-20), end=Math.min(text.length,i+76+Math.max(0,...terms.map(t=>t.length)));
  return (start?'…':'')+marked(text.slice(start,end),terms)+(end<text.length?'…':'');
}
function markIn(node,terms) {
  if(!terms.length || !node)return;
  const walker=document.createTreeWalker(node,NodeFilter.SHOW_TEXT);
  const nodes=[];
  while(walker.nextNode()) {
    const n=walker.currentNode;
    if(n.parentElement.closest('svg,button,mark,summary,.q-meta,.turn,.evaluate') || !match(n.textContent,terms)) continue;
    nodes.push(n);
  }
  for(const n of nodes) {
    const t=document.createElement('template');
    t.innerHTML=marked(n.textContent,terms);
    n.replaceWith(t.content);
  }
}
function newSearch() {return {term:'',subject:'',level:'',type:'',status:'',scope:'',kind:'',count:40,y:0,seq:[],back:false,focus:null};}
let searchState=newSearch();
const fields = ['subject','level','type','scope','status','kind'];
const extras=[];
const answers=new Map();
function indexLibrary() {
  if(answers.size)return;
  for (const [key,article] of articles) {
    for (const node of Q('.question',article)) {
      const items=Q('.solution p,.solution pre,.solution li,.solution td',node).filter(n=>!n.matches('.follow,.connections,.verify,.cue'));
      answers.set(node.dataset.id,items.map(txt));
    }
    if(key==='source-index') {
      for(const tr of Q('tr[id]',article)) {
        const a=$('a',tr);
        const q=pick(a.hash.slice(-5));
        extras.push({kind:'variant',name:txt(tr.cells[1]),dest:tr.id,key,subject:q.page,qid:q.id,note:txt(tr.cells[2])});
      }
    }
    if(key==='oral-index') {
      for(const li of Q('li',article)) {
        const h=li.closest('ol').previousElementSibling;
        const num=Number(h.id.split('-').pop());
        const subject=['english','open-questions','english','english','project-common','project-birds','project-soh','project-common'][num];
        extras.push({kind:'oral',name:txt(li),dest:li.id,key,subject,note:txt(h)});
      }
    }
    if(key.startsWith('project-')) {
      for(const li of Q('li[id]',article)) extras.push({kind:'oral',name:txt(li),dest:li.id,key,subject:key,note:'项目开场与追问'});
    }
    if(!data.stats.counts[key] && !['source-index','oral-index','selected'].includes(key)) {
      for(const h of Q('h2',article)) {
        const parts=[];
        for(let n=h.nextElementSibling;n && n.tagName!=='H2';n=n.nextElementSibling) {
          if(n.matches('figure')) {
            if(n.matches('.technical')) parts.push(n.dataset.alt,...Q('text',n).map(txt));
            continue;
          }
          parts.push(txt(n));
        }
        extras.push({kind:h.id.includes('--tech-')?'diagram':h.id.includes('--ex-')?'exercise':'guide',name:txt(h),dest:h.id,key,subject:projects.includes(key)?'project-'+key:key,note:parts.join(' ')});
      }
    }
  }
}
const kindNames={diagram:'项目技术图',oral:'更多问法',exercise:'拓展练习',guide:'资料',variant:'基础课索引',main:'面试题'};
function queryResults() {
  indexLibrary();
  const f=searchState, terms=tokens(f.term), results=[];
  const term=terms[0];
  if (!f.kind || f.kind==='main') {
    for(const q of filtered(f)) {
      const row={dest:anchor(q.id),qid:q.id,subject:q.page,key:q.page,kind:'main',name:q.title,note:'',hit:'',rank:0};
      if(terms.length) {
        if(q.id===term || (term==='10-13' && q.id==='10-09')) {
          if(term==='10-13'){row.hit='兼容题号';row.note='10-13 已并入 10-09';}
        } else if(match(q.title,terms) || q.id.includes(term)) row.rank=1;
        else {
          const alias=q.aliases.find(a=>match(a,terms));
          const idx=q.follow.findIndex(x=>match(x[1],terms));
          const answer=answers.get(q.id).find(a=>match(a,terms));
          if(idx>=0) {
            row.hit=q.follow[idx][0];row.note=q.follow[idx][1];row.rank=2;
            row.dest+='-follow-'+(idx+1);
          } else if(alias) {row.hit='其他问法';row.note=alias;row.rank=3;}
          else if(match(q.cue,terms)) {row.hit=q.type==='通用'?'回答要点':'回答思路';row.note=q.cue;row.rank=4;}
          else if(answer) {row.hit=q.type==='通用'?'参考回答':'题意';row.rank=5;row.note=answer;}
          else if(match(q.topic+' '+labels[q.page],terms)) {row.hit='主题';row.note=q.topic;row.rank=6;}
          else continue;
        }
      }
      results.push(row);
    }
  }
  if(f.kind && f.kind!=='main' || !f.kind && terms.length) {
    for(const item of extras) {
      if(f.kind && f.kind!==item.kind)continue;
      if(!f.kind && item.kind==='variant') continue;
      if(item.kind!=='variant' && (f.level||f.status||f.type||f.scope))continue;
      if(f.subject && !inSubject({page:item.subject},f.subject))continue;
      const q=pick(item.qid);
      if(q && (!inScope(q,f.scope) || (f.level && q.level!==f.level) || (f.type && q.type!==f.type) || (f.status && (state.grade[q.id]||'未自评')!==f.status)))continue;
      let hit='',note='';
      if(terms.length && !match(item.name,terms)) {
        if(!match(item.note,terms) && !match(labels[item.key],terms))continue;
        hit=kindNames[item.kind];note=item.note;
      }
      results.push({...item,hit,note:note || (item.kind==='variant'?item.note:''),rank:hit?8:7});
    }
  }
  return results.sort((a,b)=>a.rank-b.rank);
}
let results=[];
function paintHits() {
  const f=searchState, terms=tokens(f.term);
  const rows=results.slice(0,f.count);
  el('hits').innerHTML=rows.map((r,i)=>{
    const q=pick(r.qid);
    const tag=q && r.kind==='main'?q.id+'　'+labels[q.page]+' · '+q.level+' · '+q.type+(state.stars.includes(q.id)?' · 收藏':''):kindNames[r.kind]+' · '+labels[r.key];
    const hidden=state.prefs.quiz && q && !['','其他问法','主题','兼容题号'].includes(r.hit);
    return `<a class="result" data-hit="${i}" href="#${r.dest}"><span class="byline">${marked(tag,terms)}</span><strong>${marked(r.name,terms)}</strong>${r.note?`<span class="snippet">${esc(r.hit)}　${hidden?'自测模式下隐藏内容':excerpt(r.note,terms)}</span>`:''}</a>`;
  }).join('') || `<div class="empty"><h2>没有符合条件的内容</h2><p>试试更短的关键词，或清空筛选条件。</p>${action('clear-search','清空筛选','btn primary')}</div>`;
  el('more').hidden=f.count>=results.length;
  el('more').textContent=`继续加载（已显示 ${rows.length} / ${results.length}）`;
}
function listResults(reset=false) {
  if(!el('hits'))return;
  if(reset){searchState.count=40;searchState.y=0;}
  results=queryResults();
  searchState.seq=results.filter(r=>r.kind==='main').map(r=>r.qid);
  el('hits-total').textContent=results.length+' 项结果';
  el('study-matches').hidden=!searchState.seq.length;
  paintHits();
}
function searchPage() {
  const f=searchState;
  const select = (id,name,options) => `<label>${name}<select id="filter-${id}">${choices(options,f[id])}</select></label>`;
  main.innerHTML=`<div class="column">${heading('题库 · 索引 · 资料','搜索与筛选')}
   <label class="big-find">${art('search')}<input type="search" autocomplete="off" maxlength="100" aria-label="搜索内容" id="query" placeholder="搜索题号、考点、项目或课程" value="${esc(f.term)}"></label>
   <div class="filters">
   ${select('subject','科目',subjects)}
   ${select('type','题型',[['','全部题型'],['通用','通用题'],['个人','个人题']])}
   ${select('level','优先级',[['','全部优先级'],...tiers])}
   ${select('kind','内容',[['','综合搜索'],...Object.entries(kindNames)])}
   ${select('scope','题单',scopes)}
   ${select('status','掌握情况',[['','全部状态'],'未自评',...statuses])}
   </div>
   <div class="actions search-actions"><strong id="hits-total" aria-live="polite"></strong>${action('clear-search','重置','sub-btn')}<button id="study-matches" class="btn" data-act="study-matches">卡片练习</button></div>
   <p class="small muted">可以按科目和优先级筛题。找课程或工具时，在「内容」中选「资料」。${state.prefs.quiz?'自测模式已开启。':''}</p>
   <div id="hits"></div><button class="btn" id="more" data-act="more">继续加载</button></div>`;
  for(const k of fields)el('filter-'+k).onchange=e=>{f[k]=e.target.value;listResults(true);};
  let composing=false;
  const refresh=()=>{f.term=el('query').value;listResults(true);};
  const query=el('query');
  query.oncompositionstart=()=>composing=true;
  query.oncompositionend=()=>{composing=false;refresh();};
  query.oninput=()=>{if(!composing)refresh();};
  query.onkeydown=e=>{if(e.key==='Enter' && !e.isComposing){refresh();$('.result',main)?.focus();}};
  listResults();
}
function searchFor(values={}) {
  returnTo=null;
  searchState={...newSearch(),...values};
  navigate('search');
}
function restoreList() {
  if(returnTo) {
    const origin=returnTo;
    returnTo=null;
    navigate(origin.key,{...origin,returning:true});
  } else if(searchState.back)navigate('search',{restore:true});
  else if(current.startsWith('route-'))navigate('learning');
  else if(articles.has(current) && data.stats.counts[current]) searchFor({subject:current});
  else navigate('home');
}
function focusHit(row) {
  const node=el(row.dest),terms=tokens(searchState.term);
  if(!node)return;
  let target=node;
  if(row.kind==='main') {
    const entry=el(anchor(row.qid));
    if(state.prefs.quiz)target=entry;
    else if(row.dest.includes('-follow-')) {
      const d=node.closest('details');
      if(d)d.open=true;
    } else if(['参考回答','题意','回答要点','回答思路'].includes(row.hit)) {
      const d=$('details',entry);
      if(d)d.open=true;
      target=Q('.solution p,.solution li,.solution pre',entry).find(p=>match(txt(p),terms)) || entry;
    }
    markIn(entry,terms);
  } else {
    markIn(node,terms);
    if(node.tagName==='H2') {
      for(let s=node.nextElementSibling;s && s.tagName!=='H2';s=s.nextElementSibling) {
        markIn(s,terms);
        const mark=$('mark',s);
        if(mark && target===node){target=mark;const d=mark.closest('details');if(d)d.open=true;}
      }
    }
  }
  goToNode(target);
  target.classList.add('flash');
  setTimeout(()=>target.classList.remove('flash'),2400);
}
