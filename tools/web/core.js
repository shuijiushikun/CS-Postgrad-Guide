// DOM text from readers and imported data is never treated as HTML.
const $ = (s, root=document) => root.querySelector(s);
const Q = (s, root=document) => Array.from(root.querySelectorAll(s));
const el = id => document.getElementById(id);
const data = JSON.parse(el('data').textContent);
const {questions, labels, courses, projects, days, assets, chains} = data;
const bank = new Map(questions.map(q => [q.id, q]));
const articles = new Map(Q('article', el('library').content).map(a => [a.id, a]));
const targets = new Map();
for (const [key, node] of articles) {
  targets.set(key, key);
  for (const t of Q('[id]', node)) targets.set(t.id, key);
}
const main = el('active'), dialog = el('dialog'), panel = el('panel'), side = el('side');
const packed = location.protocol === 'file:' && new URLSearchParams(location.search).get('pack') === '1';
const pick = id => bank.get(id);
let returnTo=null;
const anchor = id => pick(id).page + '--q-' + id;
const idsOf = rows => rows.map(q => q.id);
const featured = questions.filter(q => q.day).sort((a,b) => a.day-b.day);
const unique = a => Array.from(new Set(a));
const oldCoding = id => /^coding--(?:route|input|ex-code-0[1-8])$/.test(id);
const caseStudy = q => q.page.startsWith('project-') && q.page !== 'project-common';
const planRows = () => featured.filter(q => !caseStudy(q) || state.prefs.focus==='all' || q.page==='project-'+state.prefs.focus);
const planProject = () => projects.includes(state.prefs.focus) ? state.prefs.focus : '';
const byDay = n => idsOf(planRows().filter(q => q.day === n));
function progressCount() {
  const rows=planRows();
  return {total:rows.length, done:rows.filter(q=>state.done.includes(q.id)).length};
}
const progressLabel = () => {
  const {done,total}=progressCount();
  return done+'/'+total;
};
const esc = x => String(x ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const art = name => `<svg class="i" aria-hidden="true"><use href="#i-${name}"></use></svg>`;
const txt = n => n?.textContent.trim() || '';
const file = key => assets.find(x => x.id === key);
const localFile = name => name === file('offline').file ? name+'?pack=1' : name;
const download = (key,label,style='btn') => {
  const item = file(key);
  const path = packed && key !== 'bundle' ? localFile(item.file) : item.url;
  return `<a class="${style}" href="${path}" data-file="${item.file}" target="_blank" rel="noopener noreferrer">${art('download')}${esc(label || item.label)}</a>`;
};
const action = (key,text,css='btn',more='') => `<button type="button" class="${css}" data-act="${key}" ${more}>${text}</button>`;
const opt = (v,l,sel) => `<option value="${esc(v)}"${String(v)===String(sel)?' selected':''}>${esc(l)}</option>`;
const choices = (items,value) => items.map(i => Array.isArray(i) ? opt(...i,value) : opt(i,i,value)).join('');
const qgo = (id,label) => `<a href="#${anchor(id)}">${esc(label || id)}</a>`;
const heading = (small,title,blurb='') => `<div class="intro"><div class="kicker">${small}</div><h1>${title}</h1>${blurb?`<p>${blurb}</p>`:''}</div>`;
const countOf = (obj, val) => Object.values(obj).filter(v => v===val).length;
const validKey = (obj,k) => Object.prototype.hasOwnProperty.call(obj,k);
const storageKey = 'cs-postgrad-guide:study:v2';
const statuses = ['已掌握','不熟悉','待复习'];
const weak = s => s === '不熟悉' || s === '待复习';
const tiers = ['必会','进阶','拓展'];
const allTopics = unique(questions.map(q => q.page));
const subjects = [['','全部科目'],['courses','全部专业课'],['defense','全部项目题'],...allTopics.map(p => [p,labels[p]])];
const scopes = [['','不限范围'],['selected','只练精选'],['stars','只练收藏'],['weak','只练薄弱项'],['todo','只练待复习']];
const projectOptions = [['','不限项目'], ...projects.map(p => [p,labels[p]])];
const inSubject = (q, key) => !key || (key==='courses' ? courses.includes(q.page) : key==='defense' ? q.page.startsWith('project-') : q.page===key);
const inScope = (q,scope) => !scope || ({selected: !!q.day, stars: state.stars.includes(q.id),
  weak: weak(state.grade[q.id]), todo: state.grade[q.id]==='待复习'})[scope];
function filtered(f) {
  return questions.filter(q => inSubject(q,f.subject) && inScope(q,f.scope)
    && (!f.type || q.type===f.type)
    && (!f.level || q.level === f.level)
    && (!f.project || q.page === 'project-'+f.project || q.projects.includes(f.project))
    && (!f.status || (state.grade[q.id] || '未自评') === f.status));
}
const actions = Object.create(null);
let current = '', routeId = '', toastTimer, prevFocus;
function toast(message,label='',callback=null) {
  clearTimeout(toastTimer);
  const box = el('toast');
  box.replaceChildren(document.createTextNode(message));
  if (label && callback) {
    const b = document.createElement('button');
    b.textContent = label;
    b.onclick = () => {box.hidden = true; callback();};
    box.append(b);
  }
  box.hidden = false;
  toastTimer = setTimeout(()=>box.hidden=true, label ? 7200 : 3200);
}
function modal(title,content,style='') {
  if (!dialog.open) prevFocus=document.activeElement;
  dialog.className=style;
  el('dlg-title').textContent=title;
  panel.innerHTML=content;
  if (!dialog.open) dialog.showModal();
  panel.scrollTop=0;
}
function close() {
  if (dialog.open) dialog.close();
}
dialog.addEventListener('close',()=>{
  panel.replaceChildren();
  if (prevFocus?.isConnected) prevFocus.focus({preventScroll:true});
});
dialog.addEventListener('click', e=>{
  if (e.target === dialog) {
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) close();
  }
});
function confirmBox(title,description,label,doIt) {
  modal(title, `<p>${description}</p><div class="actions">${action('close','取消')}<button class="btn primary" id="confirm">${label}</button></div>`);
  el('confirm').onclick=()=>{close();doIt();};
}
function timeText(ms) {
  const s=Math.max(0,Math.floor(ms/1000));
  return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
}
function setView(title=labels[current]) {
  document.title = current === 'home' ? data.title : title + ' · ' + data.title;
  const parent = projects.includes(current) || current.startsWith('project-') && current!=='project-common' ? 'projects'
    : current.startsWith('route-') ? 'learning'
    : ['resume-engineering','resume-research','presentation'].includes(current) ? 'materials'
    : ({spoken:'english',situations:'open-questions','research-practice':'project-common'})[current];
  for (const a of Q('a',side)) {
    if (a.hash==='#'+current) a.setAttribute('aria-current','page');
    else if(parent && a.hash==='#'+parent) a.setAttribute('aria-current','location');
    else a.removeAttribute('aria-current');
  }
}
function printButton() {
  return action('print',art('paper')+'打印','btn');
}
function projectChoice(value='',id='focus-project') {
  const items=[['','自己的项目（只练通用题）'], ...projectOptions.slice(1)];
  if(id==='plan-project')items.push(['all','全部五个项目']);
  return `<label>项目范围<select id="${id}">${choices(items,value)}</select></label>`;
}
const exercisesNote = '按科目下载 PDF，或保存完整资料包。简历样例可以直接看，空白模板可用 Word 编辑。';
