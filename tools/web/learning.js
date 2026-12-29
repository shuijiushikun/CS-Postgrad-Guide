// The chapters, search index and offline copy all use the same Markdown.
const projectRoutes = {
  underwater:'route-dl--vision', birds:'route-dl--vision', soh:'route-dl--series',
  aster:'route-agent--aster', ticketflow:'route-backend--tickets'
};

function prepareLearning(article,key) {
  const overview=key==='learning';
  const title=$('h1',article);
  const headings=Q('h2[id]',article);
  const hero=document.createElement('header');
  hero.className='path-head';
  title.before(hero);
  const shortcuts=overview
    ? [['learning--time','时间安排'],['learning--tools','实验工具'],['learning--student','学生优惠']]
    : [['learning','全部路线'],['learning--tools','实验工具'],['projects','项目案例']];
  hero.innerHTML='<nav aria-label="路线导航">'+shortcuts.map(([id,name])=>
    `<a href="#${id}">${name}</a>`).join('')+'</nav>';
  hero.append(title,title.nextElementSibling);
  const drawing=id=>$('.routes a[href="#'+id+'"] .spot',el('front').content).cloneNode(true);
  if(overview) {
    for(const a of Q('#learning--paths + ul > li > a',article)) {
      const li=a.parentElement;
      const id=a.hash.slice(1);
      const desc=document.createElement('span');
      desc.append(...Array.from(li.childNodes).slice(1));
      li.replaceChildren(a);
      a.className='route';
      a.append(drawing(id),desc);
      a.insertAdjacentHTML('beforeend',art('arrow'));
    }
    for(const li of Q('#learning--time + ul > li',article)) {
      const label=$('strong',li);
      const body=document.createElement('div');
      body.append(...Array.from(li.childNodes).slice(1));
      li.replaceChildren(label,body);
    }
    for(const a of Q('#learning--tools ~ ul > li > a:first-child',article))
      a.insertAdjacentHTML('beforeend',art('out'));
    const offer=$('#learning--student + p a',article);
    offer.className='btn primary';
    offer.insertAdjacentHTML('beforeend',art('out'));
  } else {
    article.className='study-path';
    hero.prepend(drawing(key));
    const jump=hero.nextElementSibling;
    const nav=document.createElement('nav');
    nav.className='stage-links';
    nav.setAttribute('aria-label','跳到学习阶段');
    nav.append(...Q('a',jump));
    jump.replaceWith(nav);
  }
  for(const [i,h] of headings.entries()) {
    const section=document.createElement('section');
    section.className=overview?'learn-group':'path-step';
    h.before(section);
    section.append(h);
    while(section.nextElementSibling && section.nextElementSibling.tagName!=='H2')
      section.append(section.nextElementSibling);
    if(!overview) {
      const step=key==='route-dl'?['1','2A','2B','2C','3'][i]:i+1;
      section.dataset.step=step;
    }
  }
}
