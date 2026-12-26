// node shot.cjs WxH prefix "u,u,..." : pictures of the walk at those points
const { chromium } = require('/opt/node-tools/node_modules/playwright'); const [,, size, out, list, sw] = process.argv, [w, h] = size.split('x').map(Number);
(async () => { const b = await chromium.launch({ channel: 'chromium', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }); const p = await b.newPage({ viewport: { width: w, height: h } });
  p.on('console', m => console.log(m.type(), m.text().slice(0, 600))); p.on('pageerror', e => console.log('ERR', e.stack.slice(0, 500)));
  await p.goto('http://localhost:8140/?test=1'); await p.waitForFunction(() => document.documentElement.dataset.ready, null, { timeout: 90000 }); await p.waitForTimeout(1500);
  for (const u of list.split(',').map(Number)) { await p.evaluate(([u, sw]) => { const L = lab; L.S.sweep = sw === undefined ? 9 : +sw; for (let i = 0; i < 40; i++) { L.set(u); L.step(sw === undefined ? .05 : 0); } L.S.turn = L.S.nod = 0; L.set(u); L.step(.0001); L.draw(); L.cloud.gl.finish(); }, [u, sw]); await p.waitForTimeout(700); await p.evaluate(() => lab.draw()); await p.screenshot({ path: `${out}-${u}.jpg`, type: 'jpeg', quality: 86 }); }
  await b.close(); })().catch(e => { console.log(e.message); process.exit(1); });
