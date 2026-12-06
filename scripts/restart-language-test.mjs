import {createRequire} from 'node:module';
import path from 'node:path';
import assert from 'node:assert/strict';
const require=createRequire(import.meta.url);
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
const base=process.env.SAFESITE_TEST_URL;assert.equal(new URL(base).port,'8001');
const browser=await chromium.launch({channel:'msedge',headless:true,args:['--disable-gpu']});
try{
 const context=await browser.newContext({storageState:path.resolve(import.meta.dirname,'../test-artifacts/browser-language-state.json')});
 const page=await context.newPage();await page.goto(base);await page.locator('.operational-kpis').waitFor();
 assert.equal(await page.locator('html').getAttribute('dir'),'rtl');assert.equal(await page.locator('.topbar select').inputValue(),'ar');
 console.log('PASS saved browser language survives actual application restart');
}finally{await browser.close()}
