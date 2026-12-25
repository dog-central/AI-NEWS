const $ = s => document.querySelector(s)
const paths = {
  save:'M6 4Q6 3 7 3H17Q18 3 18 4V21L12 17L6 21Z',
  moon:'M21 14A9 9 0 0 1 10 3A9 9 0 1 0 21 14Z',
  sun:'M12 2V4M2 12H4M12 20V22M20 12H22M5 5L6 6M18 18L19 19M5 19L6 18M18 6L19 5M17 12A5 5 0 1 0 7 12A5 5 0 1 0 17 12',
  github:'M12 1a11 11 0 0 0-3.48 21.44c.55.1.75-.24.75-.53v-2.05c-3.06.66-3.71-1.3-3.71-1.3-.5-1.28-1.22-1.62-1.22-1.62-1-.68.08-.67.08-.67 1.1.08 1.69 1.14 1.69 1.14.98 1.68 2.58 1.2 3.2.91.1-.71.38-1.19.7-1.46-2.44-.28-5.01-1.22-5.01-5.44 0-1.2.43-2.19 1.14-2.96-.11-.28-.49-1.4.11-2.91 0 0 .93-.3 3.03 1.13a10.6 10.6 0 0 1 5.5 0c2.1-1.43 3.03-1.13 3.03-1.13.6 1.51.22 2.63.11 2.91.71.77 1.14 1.76 1.14 2.96 0 4.23-2.58 5.16-5.03 5.43.39.34.74 1.01.74 2.04v3.02c0 .3.2.64.76.53A11 11 0 0 0 12 1Z',
  search:'M17 10.5A6.5 6.5 0 1 0 4 10.5A6.5 6.5 0 1 0 17 10.5M15 15L21 21',
  calendar:'M5 5H19Q21 5 21 7V19Q21 21 19 21H5Q3 21 3 19V7Q3 5 5 5M3 10H21M8 3V7M16 3V7',
  arrow:'M6 18L18 6M7 6H18V17',down:'M6 9L12 15L18 9',close:'M6 6L18 18M18 6L6 18',
  hash:'M4 9H21M3 15H20M10 4L7 20M17 4L14 20',
  chart:'M5 20V13M12 20V4M19 20V9',
  rss:'M4 4A16 16 0 0 1 20 20M4 10A10 10 0 0 1 14 20M6 18A1 1 0 1 0 4 18A1 1 0 1 0 6 18',
  dev:'M7 7L2 12L7 17M17 7L22 12L17 17M14 4L10 20',
  game:'M8 6H16Q20 6 21 12L22 17Q22 21 19 19L16 16H8L5 19Q2 21 2 17L3 12Q4 6 8 6ZM6 11H10M8 9V13M15 12H15.2M18 10H18.2',
  all:'M4 4H10V10H4ZM14 4H20V10H14ZM4 14H10V20H4ZM14 14H20V20H14Z'
}
function icon(k) {
  const i = document.createElement('i')
  i.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round" '+
    (k==='github'?'fill="currentColor"':'fill="none" stroke="currentColor" stroke-width="1.9"')+
    '><path d="'+(paths[k] || paths.all)+'"/></svg>'
  return i
}
document.querySelectorAll('i[data-icon]').forEach(i=>i.replaceWith(icon(i.dataset.icon)))
function el(tag, value, cls) {
  const e = document.createElement(tag)
  if (cls) e.className = cls
  if (value) e.textContent = value
  return e
}
function button(text, run, cls) {
  const b=el('button',text,cls)
  b.type='button'
  b.onclick=run
  return b
}
function theme(dark) {
  document.documentElement.classList.toggle('dark',dark)
  $('#theme').replaceChildren(icon(dark?'sun':'moon'))
}
theme(localStorage.getItem('theme')==='dark')
$('#theme').onclick=()=>{
  const dark=!document.documentElement.classList.contains('dark')
  theme(dark)
  localStorage.setItem('theme',dark?'dark':'light')
}
const saved=new Map(JSON.parse(localStorage.getItem('ai-news-saved')||'[]'))
let index, rows=[], category='all', tag='', onlySaved=false, limit=20, request=0
let from, until, period='최근 7일'
const daysAgo=n=>new Date(Date.now()+32400000-n*86400000).toISOString().slice(0,10)
const dateLabel=(day,long=false)=>new Date(day+'T00:00:00Z').toLocaleDateString('ko-KR',{
  timeZone:'UTC', year:long?'numeric':undefined, month:'long', day:'numeric',weekday:'long'
})
const presets={'오늘':1,'최근 7일':7,'최근 30일':30,'전체 기간':0}
const updateCount=()=>$('#total').textContent=saved.size||''
updateCount()
function makeTag(name) {
  return button('#'+name,()=>{
    tag=tag===name?'':name
    render()
    if($('.tools').getBoundingClientRect().top<0) $('.tools').scrollIntoView()
  },'tag'+(tag===name?' active':''))
}
function article(row) {
  const node=el('article')
  const body=el('div',null,'body')
  const meta=el('div',null,'meta')
  const badge=button(index.categories[row.category],()=>{category=row.category; render()},'badge '+row.category)
  badge.prepend(icon(row.category))
  meta.append(badge,el('span',row.source),el('time',row.published.slice(11,16)))
  const a=el('a',row.title)
  a.href=row.url
  a.target='_blank'
  a.rel='noopener noreferrer'
  a.append(icon('arrow'))
  const tags=el('div',null,'labels')
  tags.append(...row.tags.map(makeTag))
  body.append(meta,a,tags)
  const mark=button('',()=>{
    if(saved.has(row.id)) saved.delete(row.id)
    else saved.set(row.id,row)
    localStorage.setItem('ai-news-saved',JSON.stringify([...saved]))
    updateCount()
    if(onlySaved) render(true)
    else paint()
  },'mark')
  function paint(){
    mark.setAttribute('aria-pressed', saved.has(row.id))
    mark.setAttribute('aria-label',(saved.has(row.id)?'보관함에서 삭제':'보관함에 저장')+' · '+row.title)
  }
  paint()
  mark.append(icon('save'))
  node.append(body,mark)
  return node
}
function render(keep=false) {
  if(!index) return
  if(!keep) limit=20
  const q=$('#query').value.toLowerCase().trim()
  const all=onlySaved?[...saved.values()].sort((a,b)=>b.published.localeCompare(a.published)):rows
  const matches=all.filter(r=>[r.title,r.source,...r.tags].join(' ').toLowerCase().includes(q))
  const popular=new Map()
  for(const r of matches) if(category==='all'||r.category===category) {
    for(const t of r.tags) popular.set(t,(popular.get(t)||0)+1)
  }
  $('#tags').replaceChildren(...[...popular].sort((a,b)=>b[1]-a[1]).slice(0,12).map(([t])=>makeTag(t)))
  $('.popular').hidden=!popular.size
  const tagged=matches.filter(r=>!tag||r.tags.includes(tag))
  $('#tabs').replaceChildren(...Object.entries({all:'전체',...index.categories}).map(([key,label])=>{
    const b=button(label,()=>{category=key;render()})
    b.prepend(icon(key))
    b.append(el('span',String(key==='all'?tagged.length:tagged.filter(r=>r.category===key).length)))
    b.setAttribute('aria-pressed',category===key)
    return b
  }))
  const visible=tagged.filter(r=>category==='all'||r.category===category)
  $('#filters').replaceChildren()
  if(tag || onlySaved) {
    const b=button(onlySaved?'보관함 · 전체 기간':'#'+tag,()=>{
      if(onlySaved) toggleSaved()
      else {tag='';render()}
    },'tag active')
    b.append(icon('close'))
    $('#filters').append(b)
    if(onlySaved && tag) $('#filters').append(makeTag(tag))
  }
  const feed=$('#feed')
  feed.replaceChildren()
  if(!visible.length) {
    const empty=el('div',onlySaved&&!saved.size?'저장한 뉴스가 없습니다. 기사 옆의 북마크를 눌러 보세요.':'조건에 맞는 뉴스가 없습니다.','empty')
    empty.append(button('전체 뉴스 보기',()=>{onlySaved=false;clearFilters();choose('전체 기간')}))
    feed.append(empty)
  }
  let day=''
  for(const r of visible.slice(0,limit)) {
    const d=r.published.slice(0,10)
    if(day!==d){
      day=d
      const h=el('h2',dateLabel(d,d.slice(0,4)!==daysAgo(0).slice(0,4)))
      if(d===daysAgo(0)) h.append(el('small','오늘'))
      feed.append(h)
    }
    feed.append(article(r))
  }
  $('#more').hidden=visible.length<=limit
}
function clearFilters(){
  category='all'
  tag=''
  $('#query').value=''
  $('#saved').setAttribute('aria-pressed',onlySaved)
  $('#period').disabled=onlySaved
  $('#period span').textContent=onlySaved?'전체 기간':period
}
function toggleSaved(){
  onlySaved=!onlySaved
  clearFilters()
  render()
}
$('#saved').onclick=toggleSaved
$('#query').oninput=()=>render()
$('#more').onclick=()=>{ limit+=20; render(true) }
$('#period').onclick=()=>{
  $('#start').value=from
  $('#end').value=until
  $('#start').max=$('#end').max=daysAgo(0)
  $('#calendar').showModal()
}
$('#close').onclick=()=>$('#calendar').close()
$('#start').onchange=()=>$('#end').min=$('#start').value
$('#range').onsubmit=e=>{
  e.preventDefault()
  const f=$('#start').value,u=$('#end').value
  if(f<=u) choose(f===u?f:f+' ~ '+u,f,u)
}
for(const key in presets) $('#presets').append(button(key,()=>choose(key)))
function choose(label,start,end){
  if(!index) return
  $('#calendar').close()
  $('#end').min=''
  from=start||(presets[label]?daysAgo(presets[label]-1):Object.keys(index.days).at(-1)||daysAgo(0))
  until=end||daysAgo(0)
  period=label
  onlySaved=false
  $('#saved').setAttribute('aria-pressed','false')
  $('#period').disabled=false
  $('#period span').textContent=label
  load()
}
async function json(path){
  const res=await fetch(path,{cache:'no-cache'})
  if(!res.ok) throw Error(res.status)
  return res.json()
}
const cache=new Map()
async function load(){
  const id=++request
  $('#feed').textContent='뉴스를 불러오고 있습니다.'
  $('#more').hidden=true
  const dates=Object.keys(index.days).filter(d=>from<=d && d<=until)
  try {
    for(let i=0;i<dates.length;i+=8) {
      await Promise.all(dates.slice(i,i+8).map(async d=>{
        if(!cache.has(d)) cache.set(d,await json('./data/'+d+'.json'))
      }))
      if(id!==request) return
    }
    rows=dates.flatMap(d=>cache.get(d))
    render()
  } catch {
    if(id===request) failure()
  }
}
function failure(){
  $('#feed').replaceChildren('뉴스를 불러오지 못했습니다. ',button('다시 시도',()=>location.reload()))
}
function chart(){
  const days=Array.from({length:7},(_,i)=>daysAgo(6-i))
  const counts=days.map(d=>index.days[d]||0)
  $('#weekly').textContent=counts.reduce((a,b)=>a+b,0)+'건'
  $('#chart').replaceChildren(...days.map((d,i)=>{
    const b=button('',()=>{clearFilters(); choose(d,d,d)})
    b.title=dateLabel(d)+' · '+counts[i]+'건'
    const bar=el('span')
    bar.style.height=(counts[i]/Math.max(1,...counts)*56+2)+'px'
    b.append(el('strong',String(counts[i])),bar,el('small',i===6?'오늘':d.slice(8)+'일'))
    return b
  }))
}
async function init(){
  $('#date').textContent=dateLabel(daysAgo(0),true)
  index=await json('./index.json')
  $('#updated').textContent=index.updated.slice(5,10).replace('-','.')+' '+index.updated.slice(11,16)+' 업데이트  ·  매시간 수집'
  chart()
  choose(period)
}
init().catch(failure)
