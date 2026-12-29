(() => {
  const host = document.createElement('div');
  host.id = 'synthetic-calendar-zufarovvv';
  const root = host.attachShadow({mode: 'open'});
  function el(parent, tag, text, cls) {
    const child = document.createElement(tag);
    if (cls) child.className=cls;
    if (text) child.textContent=text;
    parent.append(child);
    return child;
  }
  el(root,'style',`
    :host{display:block;color-scheme:dark;font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;margin:20px 0}
    *{box-sizing:border-box}
    .card{background:#0d1117;border:1px solid #30363d;border-radius:10px;color:#e6edf3;padding:18px}
    .line,nav,.legend{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
    .line{justify-content:space-between}.tag{color:#73df9a;font-weight:600}
    nav{margin:14px 0;gap:5px}
    button{background:#161b22;color:#c9d1d9;font:inherit;cursor:pointer;border:1px solid #30363d;border-radius:6px;padding:5px 9px}
    button[aria-pressed=true]{background:#1f6feb;border-color:#388bfd;color:white}
    button:hover{border-color:#79c0ff}
    .title{font-size:16px;font-weight:600}.scroll{overflow:auto;margin:12px 0}
    .grid{min-width:665px;display:grid;grid-template-columns:34px repeat(54,minmax(0,1fr));grid-template-rows:21px repeat(7,auto);gap:3px}
    .label{font-size:12px;line-height:1.1;align-self:center}
    .cell,.key{border-radius:2px;aspect-ratio:1}.cell{cursor:crosshair}
    .cell:hover{outline:1px solid white}.key{width:12px;display:inline-block}
    .legend,.detail{color:#b1bac4;font-size:13px}.legend{gap:6px}
    input{font:inherit;color:#e6edf3;padding:3px 6px;background:#161b22;border:1px solid #30363d;border-radius:5px}
  `);
  const card=el(root,'section',null,'card');
  const top=el(card,'div',null,'line');
  el(top,'span','Синтетические данные · 2014–2026','tag');
  el(top,'span','50 000 тестовых коммитов','detail');
  const nav=el(card,'nav');
  nav.setAttribute('aria-label','Год тестового календаря');
  const head=el(card,'div',null,'line');
  const title=el(head,'span',null,'title');
  const date=el(head,'input');
  date.type='date';date.min='2014-01-01';date.max='2026-12-29';
  date.setAttribute('aria-label','Дата тестового календаря');
  const grid=el(el(card,'div',null,'scroll'),'div',null,'grid');
  const foot=el(card,'div',null,'line');
  const detail=el(foot,'span',null,'detail');
  const legend=el(foot,'span',null,'legend');
  const colors=['#161b22','#0e4429','#006d32','#26a641','#39d353'];
  ['0','1–6','7–10','11–14','15+'].forEach((name,i)=>{
    el(legend,'i',null,'key').style.background=colors[i];el(legend,'span',name);
  });
  function show(y,selected) {
    const values=calendarSeries[y];
    grid.replaceChildren();
    for (const b of nav.children) b.setAttribute('aria-pressed',String(+b.textContent===y));
    title.textContent=y+' · '+values.reduce((n,v)=>n+v,0).toLocaleString('ru')+' коммитов · '+values.filter(Boolean).length+' из '+values.length+' дней';
    const start=Date.UTC(y,0,1);
    const offset=new Date(start).getUTCDay();
    function place(node,col,row) {
      node.style.gridColumn=String(col);node.style.gridRow=String(row);
    }
    for (const [r,name] of [[1,'Mon'],[3,'Wed'],[5,'Fri']]) place(el(grid,'span',name,'label'),1,r+2);
    function inspect(i) {
      const day=new Date(start+i*86400000);
      date.value=day.toISOString().slice(0,10);
      detail.textContent=day.toLocaleDateString('ru',{timeZone:'UTC'})+' · коммитов за день — '+values[i];
    }
    values.forEach((v,i)=>{
      const day=new Date(start+i*86400000), col=Math.floor((offset+i)/7)+2;
      if (day.getUTCDate()===1) place(el(grid,'span',day.toLocaleDateString('en',{month:'short',timeZone:'UTC'}),'label'),col,1);
      const cell=el(grid,'div',null,'cell');
      place(cell,col,day.getUTCDay()+2);
      cell.style.background=colors[[1,7,11,15].filter(k=>v>=k).length];
      cell.title=day.toISOString().slice(0,10)+' · '+v;
      cell.onpointerenter=cell.onclick=()=>inspect(i);
    });
    inspect(selected===undefined?values.length-1:selected);
  }
  for(let y=2026;y>=2014;y--) {
    const b=el(nav,'button',String(y));b.type='button';b.onclick=()=>show(y);
  }
  date.onchange=()=>{
    if (!date.value||!date.validity.valid) return;
    const y=+date.value.slice(0,4);
    show(y,(date.valueAsNumber-Date.UTC(y,0,1))/86400000);
  };
  function mount(){
    const offline=document.getElementById('local-calendar-preview');
    const query=new URLSearchParams(location.search);
    if (!offline && (!/^\/zufarovvv\/?$/.test(location.pathname)||!['overview',null].includes(query.get('tab')))) {
      host.remove();return;
    }
    if (host.isConnected) return;
    const native=document.querySelector('.js-yearly-contributions, .yearly-contributions, #js-contribution-activity-description');
    if (offline) offline.append(host);
    else if (native) native.before(host);
    else document.querySelector('main .Layout-main,main')?.prepend(host);
    const y=Number((query.get('from')||'').slice(0,4));
    show(calendarSeries[y]?y:2026);
  }
  mount();
  document.addEventListener('turbo:load',mount);
  document.addEventListener('turbo:render',mount);
})();
