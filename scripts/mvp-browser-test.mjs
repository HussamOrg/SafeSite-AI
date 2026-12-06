// Isolated real Edge checks. Never target the user's normal database/server.
import {createRequire} from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const base=process.env.SAFESITE_TEST_URL, fixture=process.env.SAFESITE_REVIEW_FIXTURE;
assert.equal(new URL(base).port,'8001');assert.ok(fixture);
const root=path.resolve(import.meta.dirname,'..'),output=path.join(root,'test-artifacts');
const resources=Object.fromEntries(['en','ar'].map(l=>[l,JSON.parse(fs.readFileSync(path.join(root,`frontend/src/locales/${l}.json`),'utf8'))]));
let lang='en';
const tr=(value)=>{const key=Object.keys(resources.en).find(k=>resources.en[k].trim()===value.trim());assert.ok(key,'Missing translation key: '+value);return resources[lang][key].trim()};
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
const context=await browser.newContext({viewport:{width:1440,height:1050},acceptDownloads:true,reducedMotion:'reduce'});
const page=await context.newPage(),errors=[],external=[],results=[];
page.setDefaultTimeout(15000);page.on('pageerror',e=>errors.push(e.message));
await context.route('**/*',route=>{const url=route.request().url();if(url.startsWith(base)||url.startsWith('blob:')||url.startsWith('data:'))return route.continue();external.push(url);return route.abort()});
const pass=(s)=>{results.push(s);console.log('PASS '+s)};
const button=(s)=>page.getByRole('button',{name:tr(s),exact:true});
const field=(s)=>page.getByLabel(tr(s),{exact:true});
const get=async(p)=>(await context.request.get(base+'/api'+p)).json();
const go=async(route)=>{await page.goto(base+'#'+route);await page.locator('main h1').waitFor();await page.locator('main .loading').waitFor({state:'hidden'})};
const switchLanguage=async(value)=>{await page.locator('.topbar .language-selector select').selectOption(value);lang=value;assert.equal(await page.locator('html').getAttribute('dir'),lang==='ar'?'rtl':'ltr')};
const shot=async(name)=>page.screenshot({path:path.join(output,name+'.png'),fullPage:true});
try {
 await page.goto(base);await page.locator('.operational-kpis').waitFor();
 assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.equal(await page.locator('.operational-kpis>a').count(),5);
 await page.locator('.operational-kpis>a').nth(2).click();await field('Review / resolution').waitFor();assert.equal(await field('Review / resolution').inputValue(),'Pending Review');pass('five KPI cards and pending-finding navigation');
 await go('inspection/'+fixture);await field('Supervisor name').fill('مشرف الاختبار');
 assert.equal(await page.locator('.advanced-details').getAttribute('open'),null);
 const before=await get('/inspections/'+fixture);assert.equal(before.violations.length,2);
 const boxes=before.violations.map(v=>v.box);
 for(const v of before.violations){await page.locator('#finding-'+v.id+' .evidence-link').click();const box=page.locator(`g[data-finding-id="${v.id}"]`);assert.equal(await box.getAttribute('data-selected'),'true');assert.equal(Number(await box.locator('rect').first().getAttribute('x')),v.box[0]);assert.match(await box.textContent(),new RegExp(v.reference));}
 await button('Focus selected detection').click();assert.notEqual(await page.locator('.annotated-svg').getAttribute('viewBox'),'0 0 320 240');await button('Show full photograph').click();
 pass('distinct violation-to-detection links, highlighting, focus, collapsed details');
 const first=page.locator('#finding-'+before.violations[0].id),second=page.locator('#finding-'+before.violations[1].id);
 await first.getByRole('button',{name:tr('Confirm violation'),exact:true}).click();await first.getByRole('button',{name:tr('Record action'),exact:true}).waitFor();
 let record=await get('/inspections/'+fixture);assert.equal(record.outcome,'Verified Non-Compliant');assert.equal(record.potential_findings,1);assert.equal(record.finalized,false);assert.deepEqual(record.detections,before.detections);
 await second.getByRole('button',{name:tr('Reject finding'),exact:true}).click();await field('Rejection reason').selectOption('Other');await button('Save rejection').click();assert.equal((await get('/inspections/'+fixture)).potential_findings,1);
 await field('Rejection reason').selectOption('Required PPE is present');await button('Save rejection').click();await second.locator('.review-note').waitFor();
 await first.getByRole('button',{name:tr('Record action'),exact:true}).click();await field('Warning / enforcement action').selectOption('Verbal warning');await button('Save action').click();await first.locator('.action-history').waitFor();assert.equal((await get('/inspections/'+fixture)).violations[0].resolution_status,'Open');
 await button('Corrected now').click();await page.locator('.action-form input[type=checkbox]').check();await button('Save action').click();await first.getByRole('button',{name:tr('Corrected now'),exact:true}).waitFor({state:'hidden'});
 assert.equal((await get('/inspections/'+fixture)).outcome,'Verified Non-Compliant');pass('optional confirmation notes, rejection reason, warning separate from verified correction');
 await go('inspect');await page.locator('input[type=file]').setInputFiles(path.join(output,'synthetic-smoke.png'));await field('Inspection notes (optional)').fill('اختبار عربي محفوظ — synthetic QA only');await button('Analyze image').click();await page.getByRole('heading',{name:tr('Photographic evidence'),exact:true}).waitFor({timeout:120000});await button('Save inspection').click();await field('Supervisor name').waitFor();assert.equal(await field('Supervisor name').inputValue(),'مشرف الاختبار');
 const realId=(await page.evaluate(()=>location.hash)).split('/')[1];assert.ok(realId);
 await button('Record a missed violation').click();await field('Manual finding evidence').fill('اختبار يدوي فقط عند البوابة');await button('Save manual finding').click();await button('Corrected now').waitFor();
 record=await get('/inspections/'+realId);assert.equal(record.outcome,'Verified Non-Compliant');assert.equal(record.violations[0].box,null);pass('real CPU upload, save, Arabic notes, remembered supervisor, manual finding without box');
 await go('settings');await field('Organization name').fill('QA Isolated Workspace');await button('Save settings').click();await page.getByText(tr('Settings saved. Historical inspection configurations are unchanged.'),{exact:true}).waitFor();
 await page.locator('.language-settings select').selectOption('ar');lang='ar';assert.equal(await page.locator('.topbar .language-selector select').inputValue(),'ar');await page.reload();await page.locator('main h1').waitFor();assert.equal(await page.locator('html').getAttribute('dir'),'rtl');pass('both language selectors, immediate switch, persistence after reload');
 const initialMetrics=await get('/dashboard');
 for(const language of ['en','ar']){
  await switchLanguage(language);
  for(const route of ['dashboard','inspect','violations','history','reports','settings','about']){
   await go(route);if(route==='dashboard')await page.locator('.operational-kpis').waitFor();
   const side=await page.locator('.sidebar').boundingBox();assert.ok(language==='ar'?side.x>1000:side.x===0);
   await shot(`${language}-${route}-desktop`);
   const text=await page.locator('main').innerText();fs.writeFileSync(path.join(output,`${language}-${route}-text.txt`),text);
   assert.ok(!text.includes('ui_')&&!text.includes('undefined')&&!text.includes('\ufffd'),'no untranslated keys or encoding damage');
   await page.setViewportSize({width:390,height:844});assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'no mobile overflow '+language+' '+route);await shot(`${language}-${route}-mobile`);await page.setViewportSize({width:1440,height:1050});
  }
  await go('reports');await field('From').fill('2099-01-01');await page.getByText(tr('No activity in this period'),{exact:true}).waitFor();assert.ok((await page.locator('main').innerText()).includes(tr('N/A')));await field('From').fill('');await page.locator('.trend-row').waitFor();const download=page.waitForEvent('download');await page.locator('.export-findings').click();await(await download).saveAs(path.join(output,language+'-export.csv'));const data=fs.readFileSync(path.join(output,language+'-export.csv'));assert.deepEqual([...data.subarray(0,3)],[239,187,191]);assert.ok(data.toString('utf8').includes('اختبار يدوي فقط عند البوابة'));
  if(language==='ar')assert.ok(data.toString('utf8').includes(tr('Review status')));
  await page.emulateMedia({media:'print'});await shot(language+'-report-print');await page.pdf({path:path.join(output,language+'-report.pdf'),format:'A4',printBackground:true});await page.emulateMedia({media:'screen'});
  await go('inspection/'+fixture);await page.locator('.annotated-svg').waitFor();for(const v of before.violations)assert.equal(Number(await page.locator(`g[data-finding-id="${v.id}"] rect`).first().getAttribute('x')),v.box[0]);await shot(language+'-evidence-desktop');
 }
 assert.deepEqual(await get('/dashboard'),initialMetrics);pass('seven pages desktop/mobile in EN and AR, unchanged metrics/boxes, BOM CSV, RTL printed reports');
 await go('history');await page.locator('input[type=search]').fill('اختبار عربي');await page.locator('tbody tr').first().waitFor();assert.equal(await page.locator('tbody tr').count(),1);pass('Arabic history search');
 await go('inspect');await page.locator('input[type=file]').setInputFiles(path.join(output,'synthetic-smoke.png'));await button('Analyze image').click();await page.getByRole('heading',{name:tr('Photographic evidence'),exact:true}).waitFor({timeout:120000});await button('Save inspection').click();await field('Supervisor name').waitFor();
 const arabicId=(await page.evaluate(()=>location.hash)).split('/')[1];
 await page.locator('.optional-verification summary').click();await field('Verification outcome').selectOption('Unable to Verify');await page.locator('.optional-verification input[type=checkbox]').check();await button('Save verification').click();await page.getByText(tr('Full-photograph verification recorded.'),{exact:true}).waitFor();assert.equal((await get('/inspections/'+arabicId)).verification_outcome,'Unable to Verify');pass('Arabic real inference and optional full-photograph verification');
 await go('dashboard');await page.setViewportSize({width:390,height:844});await button('Toggle navigation').click();assert.ok((await page.locator('.sidebar').boundingBox()).x>100);await page.locator('.sidebar a[href="#inspect"]').click();await page.locator('main h1').waitFor();assert.ok(!await page.locator('.sidebar').getAttribute('class').then(s=>s.includes('open')));pass('Arabic mobile navigation');
 assert.deepEqual(errors,[]);assert.deepEqual(external,[]);pass('no JavaScript errors and no external network/font dependencies');
 await context.storageState({path:path.join(output,'browser-language-state.json')});
 fs.writeFileSync(path.join(output,'mvp-browser-results.json'),JSON.stringify({passed:true,checks:results,errors,external,metrics:await get('/dashboard')},null,2));
}catch(e){await shot('mvp-browser-failure');console.error(e);process.exitCode=1;}finally{await browser.close()}
