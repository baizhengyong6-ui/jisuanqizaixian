// 回归测试：回转半径计算器 + 侧栏按钮尺寸 + 计算器内部按钮统一
const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const errors = [];
  let pass = 0, fail = 0;
  const check = (name, ok, detail) => {
    if (ok) { pass++; console.log('PASS', name, detail || ''); }
    else { fail++; console.log('FAIL', name, detail || ''); }
  };

  // ---- 回转半径计算器功能 ----
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  await page.goto('http://127.0.0.1:8777/engineering/radius-of-gyration-calculator/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(400);
  let st = await page.evaluate(() => ({
    types: document.querySelectorAll('#rgTypeTabs button').length,
    presets: document.querySelectorAll('#rgPreset option').length - 1,
    fields: document.querySelectorAll('#rgFields input').length,
    l0x: document.querySelector('#rgL0x') ? document.querySelector('#rgL0x').value : null,
    l0y: document.querySelector('#rgL0y') ? document.querySelector('#rgL0y').value : null,
    cats: document.querySelectorAll('#rgCat option').length,
    rows: document.querySelectorAll('#rgResult .sc-row').length,
    verdict: document.querySelector('.rg-verdict') ? document.querySelector('.rg-verdict').textContent.trim() : '',
    svg: document.querySelectorAll('#rgSvg path,#rgSvg circle').length,
    visibleViews: Array.from(document.querySelectorAll('.view')).filter(v => getComputedStyle(v).display !== 'none').length,
  }));
  check('回转半径页加载', st.types === 9 && st.fields === 4 && st.cats === 8 && st.rows >= 10 && st.svg > 0 && st.visibleViews === 0, JSON.stringify(st));
  check('回转半径 默认判定满足', st.verdict.indexOf('满足') >= 0 && st.verdict.indexOf('不满足') < 0, st.verdict.slice(0, 60));

  // 角钢：切类型自动套用 1.5m 默认计算长度；最小回转半径取主轴 v（GB/T 706 的 i_min）
  await page.click('#rgTypeTabs button[data-k="angle"]');
  await page.waitForTimeout(250);
  let ag = await page.evaluate(() => ({
    l0x: document.querySelector('#rgL0x').value, l0y: document.querySelector('#rgL0y').value,
    verdict: document.querySelector('.rg-verdict').className,
    rows: Array.from(document.querySelectorAll('#rgResult .sc-row')).map(r => r.innerText.replace(/\s+/g, ' ')),
    txt: document.querySelector('.rg-verdict').textContent.trim(),
  }));
  const ivRow = ag.rows.find(r => r.indexOf('iv') >= 0);
  const lamvRow = ag.rows.find(r => r.indexOf('λv') >= 0);
  check('角钢切换后默认计算长度 1500', ag.l0x === '1500' && ag.l0y === '1500', ag.l0x + '/' + ag.l0y);
  check('角钢默认规格判定满足(不再一点就红)', ag.verdict.indexOf('ok') >= 0, ag.txt.slice(0, 50));
  check('角钢最小回转半径取主轴 iv≈1.35cm', /iv/.test(ivRow || '') && /1\.3[45]/.test(ivRow || ''), ivRow);
  check('角钢长细比含 λv 且为控制值', /λv/.test(lamvRow || '') && /11[01]\./.test(lamvRow || ''), lamvRow);

  await page.selectOption('#rgPreset', '∠70×7');
  await page.waitForTimeout(200);
  const a70 = await page.evaluate(() => ({
    verdict: document.querySelector('.rg-verdict').className,
    iv: ([...document.querySelectorAll('#rgResult .sc-row')].map(r => r.innerText.replace(/\s+/g, ' ')).find(r => r.indexOf('iv') >= 0) || ''),
  }));
  check('∠70×7 主轴 iv=1.360cm 判定满足', a70.verdict.indexOf('ok') >= 0 && /1\.360/.test(a70.iv), a70.iv);

  await page.selectOption('#rgPreset', '∠40×4');
  await page.waitForTimeout(200);
  const a40 = await page.evaluate(() => ({
    verdict: document.querySelector('.rg-verdict').className,
    txt: document.querySelector('.rg-verdict').textContent.trim(),
  }));
  check('∠40×4 真实超限给出提示与最大计算长度', a40.verdict.indexOf('bad') >= 0 && a40.txt.indexOf('超限提示') >= 0 && /\d+\s*mm/.test(a40.txt), a40.txt.slice(0, 80));

  // 切回 H 型钢，计算长度自动恢复 6000/3000
  await page.click('#rgTypeTabs button[data-k="h"]');
  await page.waitForTimeout(200);
  const back = await page.evaluate(() => ({ l0x: document.querySelector('#rgL0x').value, l0y: document.querySelector('#rgL0y').value }));
  check('切回其它截面恢复默认计算长度 6000/3000', back.l0x === '6000' && back.l0y === '3000', back.l0x + '/' + back.l0y);
  await page.click('#rgTypeTabs button[data-k="bar"]');
  await page.waitForTimeout(200);

  // 切到圆钢，用 φ25，l0=1000 → λ=1000/6.25=160 > 150 → 不满足
  await page.evaluate(() => {
    Array.from(document.querySelectorAll('#rgTypeTabs button')).find(b => b.dataset.k === 'bar').click();
  });
  await page.waitForTimeout(200);
  await page.selectOption('#rgPreset', { label: 'φ25' });
  await page.fill('#rgL0x', '1000');
  await page.fill('#rgL0y', '1000');
  await page.waitForTimeout(300);
  st = await page.evaluate(() => ({
    rows: Array.from(document.querySelectorAll('#rgResult .sc-row')).map(r => r.innerText.replace(/\s+/g, ' ')),
    verdict: document.querySelector('.rg-verdict').className,
    txt: document.querySelector('.rg-verdict').textContent.trim(),
  }));
  const lamRow = st.rows.find(r => r.indexOf('λmax') >= 0);
  check('圆钢φ25 长细比 λ=160', lamRow && /160/.test(lamRow), lamRow);
  check('超限判定为不满足', st.verdict.indexOf('bad') >= 0, st.txt.slice(0, 60));

  // 自定义 [λ]=200 → 满足
  await page.fill('#rgLam', '200');
  await page.waitForTimeout(250);
  st = await page.evaluate(() => ({
    verdict: document.querySelector('.rg-verdict').className,
    txt: document.querySelector('.rg-verdict').textContent.trim(),
  }));
  check('自定义[λ]=200 判定为满足', st.verdict.indexOf('ok') >= 0, st.txt.slice(0, 60));

  // 英文切换
  await page.selectOption('#langSelect', 'en');
  await page.waitForTimeout(600);
  const en = await page.evaluate(() => ({
    tab: document.querySelector('#rgTypeTabs button').textContent,
    resultHead: document.querySelector('#rgResult .sc-gtitle').textContent,
    verdict: document.querySelector('.rg-verdict').textContent.trim(),
  }));
  check('英文切换', en.resultHead.indexOf('Section properties') >= 0, JSON.stringify(en).slice(0, 120));
  await ctx.close();

  // ---- 侧栏按钮尺寸（上组统一、下组统一）----
  const ctx2 = await browser.newContext();
  const p2 = await ctx2.newPage();
  await p2.goto('http://127.0.0.1:8777/geometry/h-beam-calculator/', { waitUntil: 'networkidle' });
  await p2.waitForTimeout(300);
  const nav = await p2.evaluate(() => {
    const up = Array.from(document.querySelectorAll('.nav-item')).map(a => { const r = a.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.left) }; });
    const dn = Array.from(document.querySelectorAll('.nav-sub-item')).map(a => { const r = a.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.left) }; });
    return { up, dn };
  });
  const upH = new Set(nav.up.map(x => x.h)), upW = new Set(nav.up.map(x => x.w));
  const dnH = new Set(nav.dn.map(x => x.h)), dnW = new Set(nav.dn.map(x => x.w)), dnX = new Set(nav.dn.map(x => x.x));
  check('上组4按钮等宽等高', nav.up.length === 4 && upH.size === 1 && upW.size === 1, 'h=' + [...upH] + ' w=' + [...upW]);
  check('下组按钮等宽等高左对齐', dnH.size === 1 && dnW.size === 1 && dnX.size === 1, 'h=' + [...dnH] + ' w=' + [...dnW] + ' x=' + [...dnX] + ' n=' + nav.dn.length);
  check('下组按钮尺寸合理(28~44px,上组已缩小)', [...dnH][0] >= 28 && [...dnH][0] <= 44 && [...upH][0] <= 52, 'nav-sub h=' + [...dnH] + ' vs nav-item h=' + [...upH]);
  await ctx2.close();

  // ---- 计算器内部按钮统一 ----
  const ctx3 = await browser.newContext();
  const p3 = await ctx3.newPage();
  await p3.goto('http://127.0.0.1:8777/geometry/h-beam-calculator/', { waitUntil: 'networkidle' });
  await p3.waitForTimeout(300);
  const btn = await p3.evaluate(() => {
    const btns = Array.from(document.querySelectorAll('.sc-toolbar button')).map(b => { const r = b.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.top) }; });
    const ctrls = Array.from(document.querySelectorAll('.sc-toolbar select, .sc-toolbar input[type=number]')).map(b => Math.round(b.getBoundingClientRect().height));
    return { btns, ctrls };
  });
  const bH = new Set(btn.btns.map(x => x.h)), bW = new Set(btn.btns.map(x => x.w));
  check('工具栏按钮等宽等高', bH.size === 1 && bW.size === 1 && btn.btns.length === 2, JSON.stringify(btn.btns));
  check('工具栏按钮与输入框同高', btn.ctrls.every(h => h === [...bH][0]), 'ctrlH=' + btn.ctrls + ' btnH=' + [...bH]);
  await ctx3.close();

  console.log('\n汇总:', pass, '通过,', fail, '失败');
  console.log('ERRORS:', errors.length ? errors.join(' | ') : 'none');
  await browser.close();
  process.exit(fail ? 1 : 0);
})();
