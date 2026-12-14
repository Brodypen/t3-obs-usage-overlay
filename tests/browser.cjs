// Run with Node 22+, puppeteer-core and Google Chrome.
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const puppeteer = require('puppeteer-core');

(async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'T3 test '));
  for (const name of ['overlay.html','settings.html']) fs.copyFileSync(name, path.join(dir, name));
  const url = name => pathToFileURL(path.join(dir,name)).href;
  const browser = await puppeteer.launch({executablePath: process.env.CHROME ||
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.setViewport({width:1150,height:920});
    await page.goto(url('settings.html'));
    await page.waitForFunction(() => document.querySelector('iframe').src.includes('demo=1'));
    const sample = () => page.frames().find(f => f.url().includes('demo=1'));
    await sample().waitForSelector('b');
    assert.match(await sample().evaluate(() => document.body.innerText), /67%/);
    for (const value of ['mint','remaining','codex']) {
      await page.click('input[value="'+value+'"] + span');
    }
    await page.click('input[name=compact][value="1"] + span');
    await page.click('input[name=timers]');
    await page.waitForFunction(() => document.querySelector('iframe').src.includes('timers=1'));
    const cdp = await page.createCDPSession();
    await cdp.send('Page.setDownloadBehavior',{behavior:'allow',downloadPath:dir});
    await page.click('button[type=submit]');
    const config = path.join(dir,'settings.js');
    for(let i=0;!fs.existsSync(config) && i<60;i++) await new Promise(r=>setTimeout(r,50));
    assert.ok(fs.existsSync(config));
    const now = Math.floor(Date.now()/1000);
    fs.writeFileSync(path.join(dir,'usage.js'),'window.usage='+JSON.stringify([{},
      {checked:now-1200, session:[91.3,now+3600],weekly:[0,now-10]}]));
    await page.setViewport({width:520,height:166});
    await page.goto(url('overlay.html'));
    await page.waitForSelector('[data-alert]',{timeout:3000});
    const text = await page.evaluate(()=>document.body.innerText);
    for (const part of ['8.7%', 'Codex', '↻', 'Partial data', 'Stale', '—']) assert.ok(text.includes(part),text);
    assert.doesNotMatch(text,/Claude|Sample data/);
    assert.equal(await page.evaluate(()=>document.body.className),'mint compact');
    for(const compact of [0,1]) {
      const height = compact ? 166 : 240;
      await page.setViewport({width:520,height});
      await page.goto(url('overlay.html')+'?demo=1&provider=both&compact='+compact);
      const fits = await page.evaluate(()=>{
        render([0,1].map(()=>({session:[0.1,3599],weekly:[100,600000]})),100);
        return [...document.querySelectorAll('main,section,section>div,footer')].every(el=>
          el.getBoundingClientRect().bottom<=innerHeight && el.scrollWidth<=el.clientWidth+1);
      });
      assert.ok(fits,'overflow at '+height);
    }
    assert.deepEqual(errors,[]);
    console.log('Studio preview, settings download, compact and standard layouts, reset and usage states passed');
  } finally {
    await browser.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
})().catch(e=>{console.error(e);process.exitCode=1});
