function setupScenario(article){
 const original=article.querySelector('h2[id$="--practice"] + p + .scroll');
 if(!original)return;
 const rows=Q('tbody tr',original),heads=Q('th',original);
 const demo=document.createElement('section'), choices=document.createElement('div'), output=document.createElement('dl');
 demo.className='demo';choices.className='switches';choices.setAttribute('role','group');choices.setAttribute('aria-label',heads[0].textContent);
 output.setAttribute('aria-live','polite');output.setAttribute('aria-atomic','true');
 const buttons=rows.map((row,i)=>{
  const b=document.createElement('button');b.textContent=row.cells[0].textContent;
  b.onclick=()=>select(i);choices.append(b);return b;
 });
 function select(i){
  buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
  output.replaceChildren();
  for(let j=1;j<heads.length;j++){
   const pair=document.createElement('div'),term=document.createElement('dt'),desc=document.createElement('dd');
   term.textContent=heads[j].textContent;desc.textContent=rows[i].cells[j].textContent;
   pair.append(term,desc);output.append(pair);
  }
 }
 const compare=document.createElement('button');compare.className='compare';
 function expand(all){
  compare.setAttribute('aria-expanded',String(all));
  compare.textContent=all?'逐项查看':'对照全部';
  original.hidden=!all;output.hidden=all;
  if(all)sizeTables();
  buttons.forEach(b=>b.hidden=all);
 }
 compare.onclick=()=>expand(original.hidden);choices.append(compare);
 original.before(demo);demo.append(choices,output,original);select(0);expand(false);
}
