// Real local TLS with a temporary self-signed certificate; Railway TLS remains untested.
import {createRequire} from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const origin='https://localhost:8002';
const root=path.resolve(import.meta.dirname,'..'),out=path.join(root,'test-artifacts/cloud');
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
const context=await browser.newContext({viewport:{width:1440,height:1000},reducedMotion:'reduce',ignoreHTTPSErrors:true});
const page=await context.newPage(),errors=[],results=[];page.setDefaultTimeout(20000);
page.on('pageerror',e=>errors.push(e.message));
await context.route('**/*',route=>route.request().url().startsWith(origin)?route.continue():route.abort());
const pass=s=>{results.push(s);console.log('PASS '+s)};
try{
 await page.goto(origin+'/login');await page.locator('#login').waitFor();
 await page.locator('#language').selectOption('ar');assert.equal(await page.locator('html').getAttribute('dir'),'rtl');
 await page.screenshot({path:path.join(out,'login-ar.png'),fullPage:true});
 await page.locator('#language').selectOption('en');
 await page.locator('#username').fill('professor');await page.locator('#password').fill('test-only-different-password-67890');await page.locator('#submit').click();
 await page.locator('.operational-kpis').waitFor();pass('bilingual login and professor session');
 assert.equal((await context.cookies(origin)).find(c=>c.name==='__Host-safesite-session').httpOnly,true);
 const resources=Object.fromEntries(['en','ar'].map(l=>[l,JSON.parse(fs.readFileSync(path.join(root,`.cloud-build/site/frontend/src/locales/${l}.json`),'utf8'))]));
 for(const lang of ['en','ar']){
  await page.locator('.topbar .language-selector select').selectOption(lang);
  assert.equal(await page.locator('html').getAttribute('dir'),lang==='ar'?'rtl':'ltr');
  assert.equal(await page.locator('.cloud-account button').textContent(),resources[lang].cloud_logout);
  for(const width of [1440,390]){
   await page.setViewportSize({width,height:1000});
   for(const route of ['dashboard','inspect','history','violations','reports','settings','about']){
    await page.goto(origin+'/#'+route);await page.locator('main h1').waitFor();await page.locator('main .loading').waitFor({state:'hidden'});
    assert.ok(await page.locator('main h1').textContent());
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false,`${lang} ${width} ${route} overflow`);
   }
   await page.screenshot({path:path.join(out,`${lang}-about-${width}.png`),fullPage:true});
  }
  pass(`${lang}: seven pages at desktop/mobile widths, account translations and direction`);
 }
 await page.setViewportSize({width:1440,height:1000});await page.locator('.topbar .language-selector select').selectOption('en');
 const tr=value=>{const key=Object.keys(resources.en).find(k=>resources.en[k].trim()===value);assert.ok(key,value);return resources.en[key]};
 await page.goto(origin+'/#inspect');await page.locator('input[type=file]').setInputFiles(path.join(root,'test-artifacts/synthetic-smoke.png'));
 await page.getByRole('button',{name:tr('Analyze image'),exact:true}).click();
 await page.getByRole('heading',{name:tr('Photographic evidence'),exact:true}).waitFor({timeout:120000});
 await page.getByRole('button',{name:tr('Save inspection'),exact:true}).click();await page.getByLabel(tr('Supervisor name'),{exact:true}).waitFor();
 pass('real CPU inference and save through browser CSRF/session wrapper');
 const invalidStatus=await page.evaluate(async()=>{const form=new FormData();form.set('site_id','1');form.set('location','Main Entrance');form.set('request_key',crypto.randomUUID());form.set('file',new File(['invalid image'],'invalid.png',{type:'image/png'}));return (await fetch('/api/inspections/analyze',{method:'POST',body:form})).status});
 assert.equal(invalidStatus,415);pass('malformed image rejected safely after real YOLO initialization');
 await page.locator('.cloud-account button').click();await page.locator('#login').waitFor();
 assert.equal(await page.evaluate(async()=> (await fetch('/api/dashboard')).status),401);pass('logout denies subsequent private API access');
 assert.deepEqual(errors,[]);pass('no browser JavaScript errors');
 fs.writeFileSync(path.join(out,'browser-results.json'),JSON.stringify({status:'passed',results,errors,transport:'local HTTPS with self-signed certificate; Railway TLS pending'},null,2));
}catch(error){await page.screenshot({path:path.join(out,'browser-failure.png'),fullPage:true});throw error}
finally{await browser.close()}
