document.querySelectorAll("input[readonly]").forEach(el=>el.value=new URL(el.value,location.origin).href)
for(const b of document.querySelectorAll('.copy'))b.onclick=async()=>{
 const field=b.previousElementSibling
 field.select()
 try{await navigator.clipboard.writeText(field.value);b.textContent='Copied'}catch{b.textContent='Select and copy manually'}
}
for(const f of document.querySelectorAll('.confirm'))f.onsubmit=()=>confirm(f.querySelector('button').textContent+'? This cannot be undone.')
const modal=document.querySelector('dialog')
if(modal){
 const form=modal.querySelector('form'),back=document.querySelector('#back')
 const screens=[...form.querySelectorAll('[data-step]')]
 const visible=()=>screens.filter(s=>form.elements.plus.value==='yes'||!['companion','music2','food2'].includes(s.dataset.step))
 let index=0
 function show(n){
  index=n
  const steps=visible(),active=steps[n]
  for(const s of screens){
   s.hidden=s!==active
   for(const el of s.querySelectorAll('input,button')) el.disabled=s.hidden
  }
  back.hidden=!n
  const submit=active.querySelector('[type=submit]')
  if(submit) {submit.dataset.original ||= submit.textContent; submit.textContent=submit.dataset.original}
  if(submit&&n===steps.length-1)submit.textContent=document.querySelector('#save').textContent
  active.querySelector('h3').focus()
 }
 document.querySelector('#start').onclick=()=>{modal.showModal();show(0)}
 document.querySelector('#close').onclick=()=>modal.close()
 back.onclick=()=>show(index-1)
 for(const btn of form.querySelectorAll('[data-choice]'))btn.onclick=()=>{
  const key=btn.parentNode.dataset.step
  form.elements[key].value=btn.dataset.choice
  if(btn.dataset.choice==='Declined')form.requestSubmit()
  else show(index+1)
 }
 form.onsubmit=e=>{
  if(form.elements.reply.value==='Declined')return
  if(index<visible().length-1){
   e.preventDefault()
   if(visible()[index].querySelector('input'))show(index+1)
   return
  }
  for(const s of visible())for(const input of s.querySelectorAll('input'))input.disabled=false
 }
}
const album=document.querySelectorAll('.album img')
let current=0
if(album.length>1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
 setInterval(()=>{album[current].hidden=true;current=(current+1)%album.length;album[current].hidden=false},5000)
if(document.querySelector('header') && 'IntersectionObserver' in window){
 const reveal=new IntersectionObserver(entries=>{
  for(const entry of entries)if(entry.isIntersecting){
   entry.target.classList.add('arrive')
   reveal.unobserve(entry.target)
  }
 },{threshold:.12})
 document.querySelectorAll('#place>*,.dress p,.row,#reply>h2,#reply>p,#start,.gift').forEach(el=>reveal.observe(el))
 document.querySelectorAll('.row').forEach((row,i)=>row.style.setProperty('--delay',i*.14+'s'))
 const highlight=new IntersectionObserver(entries=>{
  for(const e of entries)if(e.isIntersecting)document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+e.target.id))
 },{rootMargin:'-10% 0px -65% 0px'})
 document.querySelectorAll('#place,#day,#reply,header,.dress,#gifts').forEach(el=>highlight.observe(el))
}
