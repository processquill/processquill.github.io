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
const cf=document.getElementById('contactForm');
if(cf){
 cf.hidden=false;
 const subject=d=>'ProcessQuill introduction: '+d.get('service');
 const lines=d=>['Hello,','','Name: '+d.get('name'),'Email: '+d.get('email'),'Organisation: '+(d.get('organisation')||''),'Area of interest: '+d.get('service'),'',d.get('message')];
 prepare(cf,subject,lines);
 const copy=document.getElementById('copyEnquiry'),status=document.getElementById('enquiryStatus');
 if(copy&&status)copy.addEventListener('click',async()=>{if(!cf.reportValidity())return;const d=new FormData(cf),msg='To: '+email+'\nSubject: '+subject(d)+'\n\n'+lines(d).join('\n');try{await navigator.clipboard.writeText(msg);status.textContent='Introduction copied. Paste it into your email application.';}catch{status.textContent='Copy unavailable. Use Prepare email or contact the email address shown.';}});
}
const ff=document.getElementById('feedbackForm');if(ff){ff.hidden=false;prepare(ff,()=> 'ProcessQuill client feedback',d=>['Client feedback after completed assignment','Name: '+d.get('name'),'Email: '+d.get('email'),'Organisation: '+(d.get('organisation')||''),'Assignment reference: '+(d.get('reference')||''),'Overall experience: '+d.get('rating')+'/5','Publication preference: '+d.get('permission'),'','Feedback:',d.get('message')]);}
const grid=document.getElementById('sampleGrid'),search=document.getElementById('sampleSearch'),filters=[...document.querySelectorAll('[data-filter]')];
if(grid&&search&&filters.length){
 const controls=document.querySelector('.portfolio-controls'),cards=[...grid.querySelectorAll('.sample-card')],count=document.getElementById('sampleCount'),empty=document.getElementById('sampleEmpty');let selected='all';controls.hidden=false;
 function apply(){const term=search.value.trim().toLowerCase();let shown=0;cards.forEach(card=>{const visible=(selected==='all'||card.dataset.category===selected)&&(!term||card.textContent.toLowerCase().includes(term));card.hidden=!visible;if(visible)shown++});count.textContent=shown+' of '+cards.length+' samples';if(empty)empty.hidden=shown!==0}
 search.addEventListener('input',apply);filters.forEach(btn=>btn.addEventListener('click',()=>{selected=btn.dataset.filter;filters.forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));apply()}));apply();
}
document.querySelectorAll('.cert-card img').forEach(img=>{img.referrerPolicy='no-referrer';const fail=()=>{img.closest('.cert-preview')?.classList.add('certificate-unavailable')};img.addEventListener('error',fail);if(img.complete&&!img.naturalWidth)fail()});

const profile=document.querySelector('.portrait-frame img');if(profile){const unavailable=()=>{profile.hidden=true;profile.nextElementSibling.hidden=false};profile.addEventListener('error',unavailable);if(profile.complete&&!profile.naturalWidth)unavailable()}
