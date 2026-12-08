/* Functional browser checks for the static portfolio. */
const { chromium } = require('playwright-core');
const { spawn } = require('node:child_process');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const http = require('node:http');
const server = spawn('python3',['-m','http.server','8765','--bind','127.0.0.1'],{stdio:'ignore'});
const base = 'http://127.0.0.1:8765/';
const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));
async function startServer(){for(let i=0;i<30;i++){const ready=await new Promise(resolve=>{const r=http.get(base,res=>{res.resume();resolve(true)});r.on('error',()=>resolve(false));});if(ready)return;await sleep(100)}throw Error('Local server unavailable')}
(async()=>{let browser;
try{
 await startServer();
 browser=await chromium.launch({channel:'chrome',headless:true,args:['--no-sandbox']});
 const pages=fs.readdirSync('.').filter(n=>n.endsWith('.html')&&!n.startsWith('google'));
 const failures=[], warnings=[];
 let tested=0;
 for(const viewport of [{width:1440,height:1000},{width:390,height:844}]){
  const ctx=await browser.newContext({viewport});
  await ctx.route('**/*',route=>route.request().url().startsWith(base)?route.continue():route.abort());
  const page=await ctx.newPage();
  let errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  for(const name of pages){
   errors=[];
   const res=await page.goto(base+name,{waitUntil:'domcontentloaded'});
   if(!res||!res.ok())failures.push(name+' HTTP '+res?.status());
   await page.evaluate(()=>document.fonts.ready);
   const layout=await page.evaluate(()=>({w:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth}));
   if(layout.scroll>layout.w+3)failures.push(name+' at '+viewport.width+' overflow '+layout.scroll+' > '+layout.w);
   if(errors.length)failures.push(name+' JS '+errors.join('; '));
   tested++;
  }
  await page.goto(base+'portfolio.html');
  await page.waitForFunction(()=>document.querySelector('.portfolio-controls')?.hidden===false);
  assert.equal(await page.locator('#sampleGrid .sample-card:visible').count(),12);
  await page.locator('[data-filter=sterile]').click();
  assert.equal(await page.locator('#sampleGrid .sample-card:visible').count(),4);
  await page.locator('#sampleSearch').fill('PUPSIT');
  assert.equal(await page.locator('#sampleGrid .sample-card:visible').count(),1);
  await page.locator('#sampleSearch').fill('not-a-document-title');
  assert.equal(await page.locator('#sampleGrid .sample-card:visible').count(),0);
  await page.locator('#sampleSearch').fill('');
  await page.locator('[data-filter=all]').click();
  assert.equal(await page.locator('#sampleGrid .sample-card:visible').count(),12);
  const localImages=await page.locator('#sampleGrid img').evaluateAll(async imgs=>{await Promise.all(imgs.map(img=>{img.loading='eager';return img.decode().catch(()=>null)}));return imgs.map(img=>({src:img.getAttribute('src'),ok:img.naturalWidth>0}))});
  assert.equal(localImages.length,12);
  assert(localImages.every(x=>x.ok),'Not all twelve local document previews decoded');
  await page.goto(base+'index.html');
  assert.match(await page.locator('h1').innerText(),/European GMP expertise/);
  assert.equal(await page.locator('.home-expertise article').count(),4);
  assert.equal(await page.locator('#experience .sample-card').count(),3);
  assert.equal(await page.locator('.hero-actions a').count(),2);
  if(viewport.width<1021){
   await page.locator('#menuBtn').click();
   assert.equal(await page.locator('#menuBtn').getAttribute('aria-expanded'),'true');
   await page.keyboard.press('Escape');
   assert.equal(await page.locator('#menuBtn').getAttribute('aria-expanded'),'false');
  }
  await page.locator('#contactForm').waitFor({state:'visible'});
  await page.locator('input[name=name]').fill('Test visitor');
  await page.locator('input[name=email]').fill('visitor@example.com');
  await page.locator('textarea[name=message]').fill('Non-confidential test.');
  assert(await page.locator('#contactForm').evaluate(form=>form.checkValidity()));
  // Intercept the real destination: no test enquiries leave the runner.
  const endpoint='https://www.formpost.eu/f/a2bd387d';
  assert.equal(await page.locator('#contactForm').getAttribute('action'),endpoint);
  assert.equal((await page.locator('#contactForm').getAttribute('method')).toUpperCase(),'POST');
  assert.equal(await page.locator('#contactForm input[name=_gotcha]').inputValue(),'');
  await page.locator('input[name=organisation]').fill('Test organisation');
  let submitted=null;
  await page.route(endpoint,async route=>{
   submitted={method:route.request().method(),body:route.request().postData()};
   await route.fulfill({status:200,contentType:'text/html',body:'<html><body>Simulated submission confirmation</body></html>'});
  });
  await Promise.all([page.waitForURL(endpoint),page.locator('#contactForm button[type=submit]').click()]);
  assert.equal(submitted?.method,'POST');
  const fields=new URLSearchParams(submitted.body);
  assert.equal(fields.get('name'),'Test visitor');
  assert.equal(fields.get('email'),'visitor@example.com');
  assert.equal(fields.get('organisation'),'Test organisation');
  assert.equal(fields.get('message'),'Non-confidential test.');
  assert(fields.get('service'));
  assert.equal(fields.get('_gotcha'),'');
  await page.unroute(endpoint);
  console.log('Direct contact POST verified at viewport '+viewport.width+' (simulated response, no external email sent).');
  await page.goto(base+'index.html');
  if(viewport.width<1021)await page.locator('#menuBtn').click();
  await page.locator('#mainNav a[href="training.html"]').click();
  assert.equal(page.url(),base+'training.html');
  assert.equal(await page.locator('.training-category').count(),6);
  assert.equal(await page.locator('.training-course').count(),38);
  await page.locator('.training-category').first().locator('summary').first().click();
  await page.locator('.training-objectives').first().locator('summary').click();
  assert(await page.locator('.training-objectives').first().locator('li').first().isVisible());
  await page.locator('a[href="index.html?interest=training#contact"]').first().click();
  assert.equal(await page.locator('#contactForm select[name=service]').inputValue(),'Professional training / workshop enquiry');
  await page.goto(base+'partnerships.html');
  assert.match(await page.locator('#models .section-heading').innerText(),/PRICING & ENGAGEMENT MODELS/);
  await page.locator('#fees a[href="pricing.html"]').click();
  assert.equal(page.url(),base+'pricing.html');
  assert.match(await page.locator('h1').innerText(),/Tailored pricing/);
  assert.equal(await page.locator('#models article').count(),3);
  assert.match(await page.locator('#models').innerText(),/Hourly or daily support/);
  await page.goto(base+'certificates.html');
  assert.match(await page.locator('#iso9001').innerText(),/ISO 9001/);
  const certImages=await page.locator('.cert-card img').evaluateAll(async imgs=>{await Promise.all(imgs.map(img=>{img.loading='eager';return img.decode().catch(()=>null)}));return imgs.map(img=>({src:img.getAttribute('src'),ok:img.naturalWidth>0}))});
  assert.equal(certImages.length,9);
  assert(certImages.every(x=>x.ok&&x.src.startsWith('assets/media/thumbs/')),'Gallery thumbnails failed to decode');
  const card=page.locator('.cert-card').first();
  await card.click();
  await page.locator('#modal').waitFor({state:'visible'});
  assert.equal(await page.locator('#modal').getAttribute('aria-hidden'),'false');
  await page.locator('#modalImage').evaluate(img=>img.decode());
  assert((await page.locator('#fullLink').getAttribute('href')).startsWith('assets/media/'));
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#modal').getAttribute('aria-hidden'),'true');
  await page.goto(base+'index.html');
  assert(await page.locator('.portrait-frame img').evaluate(async img=>{await img.decode();return img.naturalWidth>0&&img.getAttribute('src').startsWith('assets/media/')}));
  await ctx.close();
 }
 console.log('Browser checked '+tested+' page/viewport combinations and portfolio, menu, form, local portrait, nine certificate thumbnails, certificate viewer and preview functionality.');
 if(failures.length)throw Error(failures.join('\n'));
 console.log('Browser checks passed. External network requests were intentionally blocked.');
}finally{await browser?.close();server.kill();}
})().catch(err=>{console.error(err);process.exitCode=1;});
