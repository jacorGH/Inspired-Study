// First run: do what a new user does. Download everything through the real buttons, then keep the profile.
const { open, log, S } = require('./bench'), fs = require('fs');
(async () => {
  const profile = S + '/seeded'; fs.rmSync(profile, { recursive: true, force: true });
  const { ctx, page } = await open({ profile });
  await page.waitForSelector('#readBody .verse'); console.log('first page:', await page.textContent('#readChapterTitle'), await page.locator('#readBody .verse').count(), 'verses');
  await page.tap('#menuBtn');
  const press = async (sel, done, name) => { const t = Date.now(); await page.locator(sel).scrollIntoViewIfNeeded(); await page.tap(sel); await page.waitForFunction(done, null, { timeout: 240000 }); console.log(name, ((Date.now() - t) / 1000).toFixed(1) + 's', '|', await page.textContent('#toast')); };
  await press('#trcards [data-tr="KJV"]', () => /Re-download/.test(document.querySelector('[data-tr="KJV"]')?.textContent || ''), 'KJV');
  await press('#trcards [data-tr="WEB"]', () => /Re-download|Retry/.test(document.querySelector('[data-tr="WEB"]')?.textContent || ''), 'WEB');
  await press('#trcards [data-tr="RV1909"]', () => /Re-download|Retry/.test(document.querySelector('[data-tr="RV1909"]')?.textContent || ''), 'RV1909');
  await press('#strongsCards [data-lang="greek"]', () => /Re-download/.test(document.querySelector('#strongsCards [data-lang="greek"]')?.textContent || ''), 'Greek');
  await press('#strongsCards [data-lang="hebrew"]', () => /Re-download/.test(document.querySelector('#strongsCards [data-lang="hebrew"]')?.textContent || ''), 'Hebrew');
  await press('[data-tagged="KJV"]', () => /Re-download/.test(document.querySelector('[data-tagged="KJV"]')?.textContent || ''), 'tagged KJV');
  console.log('cards:', (await page.locator('#concordanceCard').innerText()).replace(/\n+/g, ' | '));
  await page.waitForFunction(() => /Rebuild/.test(document.querySelector('#concordanceCard').innerText), null, { timeout: 120000 });
  console.log('word index built itself:', (await page.locator('#concordanceCard').innerText()).replace(/\n+/g, ' | '));
  await press('#xrefDlBtn', () => /Re-download/.test(document.querySelector('#xrefDlBtn')?.textContent || ''), 'cross-references');
  await press('#navesCards button', () => /Re-download/.test(document.querySelector('#navesCards button')?.textContent || ''), "Nave's");
  for (const tr of ['KJV', 'WEB', 'RV1909']) console.log(tr, (await page.locator(`.trcard:has([data-tr="${tr}"]) .trcard-status`).innerText()));
  await ctx.close();
  console.log('missing:', [...new Set(log.missing)].slice(0, 10), 'errors:', log.errors.slice(0, 10));
})().catch((e) => { console.error(e); console.log(log.errors, log.missing.slice(0, 5)); process.exit(1); });
