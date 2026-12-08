'use strict';
document.documentElement.classList.add('nav-ready');
const year=document.getElementById('year');if(year)year.textContent=new Date().getFullYear();
const menu=document.getElementById('menuBtn'),nav=document.getElementById('mainNav');
if(menu&&nav){
 const closeMenu=()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false')};
 if(!nav.querySelector('.mobile-contact')){const a=document.createElement('a');a.className='mobile-contact';a.href='index.html#contact';a.textContent='Contact';nav.appendChild(a)}
 menu.addEventListener('click',()=>menu.setAttribute('aria-expanded',String(nav.classList.toggle('open'))));
 nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',closeMenu));
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){closeMenu();menu.focus()}});
 document.addEventListener('click',e=>{if(nav.classList.contains('open')&&!nav.contains(e.target)&&!menu.contains(e.target))closeMenu()});
 const mq=window.matchMedia('(min-width:1021px)');if(mq.addEventListener)mq.addEventListener('change',closeMenu);else if(mq.addListener)mq.addListener(closeMenu);
}
const email='winchesterrammy@gmail.com';
function prepare(form,subject,lines){form.addEventListener('submit',e=>{e.preventDefault();const d=new FormData(form);window.location.href='mailto:'+email+'?subject='+encodeURIComponent(subject(d))+'&body='+encodeURIComponent(lines(d).join('\n'));});}
const ff=document.getElementById('feedbackForm');if(ff){ff.hidden=false;prepare(ff,()=> 'ProcessQuill client feedback',d=>['Client feedback after completed assignment','Name: '+d.get('name'),'Email: '+d.get('email'),'Organisation: '+(d.get('organisation')||''),'Assignment reference: '+(d.get('reference')||''),'Overall experience: '+d.get('rating')+'/5','Publication preference: '+d.get('permission'),'','Feedback:',d.get('message')]);}
const grid=document.getElementById('sampleGrid'),search=document.getElementById('sampleSearch'),filters=[...document.querySelectorAll('[data-filter]')];
if(grid&&search&&filters.length){
 const controls=document.querySelector('.portfolio-controls'),cards=[...grid.querySelectorAll('.sample-card')],count=document.getElementById('sampleCount'),empty=document.getElementById('sampleEmpty');let selected='all';controls.hidden=false;
 function apply(){const term=search.value.trim().toLowerCase();let shown=0;cards.forEach(card=>{const visible=(selected==='all'||card.dataset.category===selected)&&(!term||card.textContent.toLowerCase().includes(term));card.hidden=!visible;if(visible)shown++});count.textContent=shown+' of '+cards.length+' samples';if(empty)empty.hidden=shown!==0}
 search.addEventListener('input',apply);filters.forEach(btn=>btn.addEventListener('click',()=>{selected=btn.dataset.filter;filters.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));apply()}));apply();
}
document.querySelectorAll('.cert-card img').forEach(img=>{img.referrerPolicy='no-referrer';const fail=()=>{img.closest('.cert-preview')?.classList.add('certificate-unavailable')};img.addEventListener('error',fail);if(img.complete&&!img.naturalWidth)fail()});

const profile=document.querySelector('.portrait-frame img');if(profile){const unavailable=()=>{profile.hidden=true;profile.nextElementSibling.hidden=false};profile.addEventListener('error',unavailable);if(profile.complete&&!profile.naturalWidth)unavailable()}


// Training enquiry prefill; no submission is triggered by this script.
const trainingParams=new URLSearchParams(location.search);
const trainingInterest=document.querySelector('#contactForm select[name="service"]');
if(trainingInterest&&trainingParams.get('interest')==='training'){
 trainingInterest.value='Professional training / workshop enquiry';
 const code=trainingParams.get('course')||'',topic=(trainingParams.get('topic')||'').replace(/[\r\n]/g,' ').slice(0,180);
 const msg=document.querySelector('#contactForm textarea[name="message"]');
 if(msg&&!msg.value&&/^[A-F]0[1-8]$/.test(code)&&topic)msg.value='Training enquiry: '+code+' — '+topic+'\n\n';
}
const catalogueControls=document.getElementById('trainingControls');
if(catalogueControls){
 const cats=[...document.querySelectorAll('.training-category')],cards=[...document.querySelectorAll('.training-course')];
 const field=document.getElementById('trainingSearch'),level=document.getElementById('trainingLevel'),count=document.getElementById('trainingCount');
 catalogueControls.hidden=false;
 function filterTraining(){
  const terms=field.value.trim().toLowerCase().split(/\s+/).filter(Boolean),selected=level.value,filtered=terms.length>0||!!selected;
  let found=0;
  cards.forEach(card=>{const meta=card.querySelector('.training-meta').textContent.toLowerCase(),body=card.textContent.toLowerCase();card.hidden=!(terms.every(term=>body.includes(term))&&(!selected||meta.includes(selected)));if(!card.hidden)found++});
  cats.forEach(cat=>{cat.hidden=![...cat.querySelectorAll('.training-course')].some(card=>!card.hidden);if(filtered&&!cat.hidden)cat.open=true;});
  count.textContent=found+' of '+cards.length+' modules'+(found?'':' — no matches. Try another keyword or reset.');
 }
 field.addEventListener('input',filterTraining);level.addEventListener('change',filterTraining);
 document.getElementById('trainingExpand').addEventListener('click',()=>cats.forEach(cat=>{if(!cat.hidden)cat.open=true}));
 document.getElementById('trainingCollapse').addEventListener('click',()=>cats.forEach(cat=>cat.open=false));
 document.getElementById('trainingReset').addEventListener('click',()=>{field.value='';level.value='';filterTraining();});
 function revealCourse(){
  const id=location.hash.slice(1).toLowerCase();if(!/^[a-f]0[1-8]$/.test(id))return;
  const card=document.getElementById(id);if(!card||!card.classList.contains('training-course'))return;
  field.value='';level.value='';filterTraining();card.closest('.training-category').open=true;card.focus({preventScroll:true});card.scrollIntoView({block:'start'});
 }
 document.querySelectorAll('a[href^="#"]').forEach(a=>{if(/^#[a-f]0[1-8]$/.test(a.getAttribute('href')))a.addEventListener('click',()=>{if(location.hash===a.getAttribute('href'))revealCourse();});});
 window.addEventListener('hashchange',revealCourse);filterTraining();revealCourse();
}
