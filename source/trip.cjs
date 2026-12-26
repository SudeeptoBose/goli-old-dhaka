// clicks every place on the overview, films the flight, checks the way back
const { chromium } = require('/opt/node-tools/node_modules/playwright'); const [,, size, out, names, touch] = process.argv, [w, h] = size.split('x').map(Number);
(async () => { const b = await chromium.launch({ channel: 'chromium', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: w, height: h } });
  p.on('pageerror', e => console.log('ERR', e.stack.slice(0, 400)));
  await p.goto('http://localhost:8140/?test=1'); await p.waitForFunction(() => document.documentElement.dataset.ready, null, { timeout: 90000 }); await p.waitForTimeout(800);
  const pump = n => p.evaluate(n => { for (let i = 0; i < n; i++) lab.step(.05); }, n), snap = async f => { await p.evaluate(() => { lab.draw(); lab.cloud.gl.finish(); }); await p.waitForTimeout(650); await p.evaluate(() => lab.draw()); await p.screenshot({ path: f, type: 'jpeg', quality: 84 }); };
  const state = () => p.evaluate(() => ({ u: +lab.S.u.toFixed(2), here: lab.S.here && lab.S.here.note, eye: lab.S.eye.map(v => Math.round(v)), says: [...document.querySelectorAll('.say:not(.off)')].map(e => e.innerText.slice(0, 18)), back: !document.getElementById('back').hidden }));
  await p.evaluate(() => { lab.S.sweep = 9; lab.set(18); }); await pump(60); await snap(`${out}-map.jpg`);
  for (const n of names.split(',')) { await p.locator(touch ? '.chip' : '.pin span', { hasText: n }).click({ timeout: 5000 }); await pump(48); await snap(`${out}-${n}-mid.jpg`); await pump(16); await snap(`${out}-${n}-late.jpg`); await pump(45); await snap(`${out}-${n}.jpg`); console.log(n, JSON.stringify(await state()));
    if (n === 'Armenian') await p.evaluate(() => scrollBy(0, -200)); else await p.click('#back'); await pump(130); console.log('  back', JSON.stringify(await state())); }
  await b.close(); })().catch(e => { console.log(e.message.slice(0, 600)); process.exit(1); });
