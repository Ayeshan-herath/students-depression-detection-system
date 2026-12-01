// Uses the existing browser runtime; no project dependency installation.
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs = require('node:fs');
const assert = require('node:assert/strict');

(async () => {
  fs.mkdirSync('output/ui', {recursive:true});
  const browser = await chromium.launch({headless:true, executablePath:process.env.BROWSER_EXECUTABLE || (process.platform === 'win32' ? 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe' : undefined)});
  try {
    const context = await browser.newContext({viewport:{width:1600,height:1200}, deviceScaleFactor:1});
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.goto(process.env.FRONTEND_URL || 'http://127.0.0.1:8020', {waitUntil:'networkidle'});
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.locator('#completion-count').textContent(), '0 of 11');
    assert.equal(await page.locator('input,select').count(), 11);
    await page.screenshot({path:'output/ui/mindscope-empty.png', fullPage:true});
    await page.getByRole('button', {name:'Load demo profile'}).click();
    assert.equal(await page.locator('#completion-count').textContent(), '11 of 11');
    await page.getByRole('button', {name:'Generate prediction'}).click();
    await page.locator('#result').waitFor({state:'visible'});
    assert.match(await page.locator('#label').textContent(), /^(Yes|No)$/);
    assert.match(await page.locator('#score').textContent(), /^\d+\.\d%$/);
    await page.waitForTimeout(700);
    await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    await page.getByRole('button', {name:'Copy research result'}).click();
    assert.match(await page.evaluate(() => navigator.clipboard.readText()), /not a diagnosis/);
    await page.locator('#copy-text').evaluate(el => el.textContent = 'Copy research result');
    await page.screenshot({path:'output/ui/mindscope-desktop.png',fullPage:true});
    await page.locator('input[name="Age"]').fill('23');
    assert.equal(await page.locator('#result').isHidden(),true);
    await page.getByRole('button', {name:'Reset',exact:true}).click();
    await page.waitForTimeout(50);
    assert.equal(await page.locator('#completion-count').textContent(), '0 of 11');
    await page.getByRole('button', {name:'Generate prediction'}).click();
    await page.locator('#error').waitFor({state:'visible'});
    assert.match(await page.locator('#error').textContent(), /at least one/);
    await page.getByRole('button', {name:'Load demo profile'}).click();
    await page.locator('input[name="Age"]').fill('');
    await page.getByRole('button', {name:'Generate prediction'}).click();
    await page.locator('#result').waitFor({state:'visible'});
    assert.match(await page.locator('#warning-list').textContent(), /imputation/);
    await page.locator('.context-card a').click();
    assert.equal(await page.locator('#methodology').evaluate(el => el.open),true);
    await page.locator('#methodology summary').click();
    await page.setViewportSize({width:390,height:844});
    await page.getByRole('button', {name:'Load demo profile'}).click();
    await page.getByRole('button', {name:'Generate prediction'}).click();
    await page.locator('#result').waitFor({state:'visible'});
    await page.waitForTimeout(700);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth),true);
    assert.equal(await page.locator('.skip-link').evaluate(el => getComputedStyle(el).clipPath), 'inset(50%)');
    await page.screenshot({path:'output/ui/mindscope-mobile.png',fullPage:true});
    assert.deepEqual(errors,[]);
    console.log('PASS: desktop/mobile layout, live prediction, blank input error, missing-value warnings, result invalidation, reset, completion count and methodology interaction.');
  } finally {
    await browser.close();
  }
})().catch(error => {console.error(error);process.exitCode=1;});
