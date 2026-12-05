// 回归测试：9 个型钢计算器页面
const { chromium } = require('playwright-core');
const PAGES = [
  ['h-beam-calculator', 'H型钢', 'scPreset'],
  ['i-beam-calculator', '工字钢', 'scPreset'],
  ['channel-calculator', '槽钢', 'scPreset'],
  ['angle-calculator', '角钢', 'scPreset'],
  ['cshape-calculator', 'C型钢', 'scPreset'],
  ['zshape-calculator', 'Z型钢', 'scPreset'],
  ['tube-calculator', '圆管', 'scPreset'],
  ['rect-tube-calculator', '矩形管', 'scPreset'],
  ['round-bar-calculator', '圆钢', 'scPreset'],
];
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const errors = [];
  let pass = 0, fail = 0;
  for (const [slug, zhName] of PAGES) {
    const ctx = await browser.newContext();
    const page = await ctx.newPage();
    page.on('pageerror', e => errors.push(slug + ': ' + e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push(slug + ' console: ' + m.text()); });
    await page.goto('http://127.0.0.1:8777/geometry/' + slug + '/', { waitUntil: 'networkidle' });
    await page.waitForTimeout(300);
    const st = await page.evaluate(() => {
      const fields = document.querySelectorAll('#scFields input');
      const rows = document.querySelectorAll('#scResult .sc-row');
      const svg = document.querySelector('#scSvg');
      const presets = document.querySelectorAll('#scPreset option');
      const views = Array.from(document.querySelectorAll('.view')).filter(v => getComputedStyle(v).display !== 'none').length;
      return {
        fields: fields.length, rows: rows.length,
        svgPaths: svg ? (svg.querySelectorAll('path,circle').length) : 0,
        svgTexts: svg ? svg.querySelectorAll('text').length : 0,
        presets: presets.length,
        visibleViews: views,
        firstRow: rows[0] ? rows[0].innerText.replace(/\s+/g, ' ') : '',
        areaValue: Array.from(rows).find(r => r.innerText.indexOf('面积') >= 0),
      };
    });
    // 选第一个下拉规格，确认结果变化
    const before = st.firstRow;
    await page.selectOption('#scPreset', { index: 1 });
    await page.waitForTimeout(200);
    const after = await page.evaluate(() => {
      const rows = document.querySelectorAll('#scResult .sc-row');
      return rows[0] ? rows[0].innerText.replace(/\s+/g, ' ') : '';
    });
    const ok = st.fields > 0 && st.rows >= 10 && st.svgPaths > 0 && st.svgTexts >= 2 && st.presets >= 5 && st.visibleViews === 0;
    if (ok) { pass++; console.log('PASS', slug.padEnd(24), zhName, '字段' + st.fields, '结果行' + st.rows, '图元' + st.svgPaths, '规格' + (st.presets - 1), '选中后结果变化=' + (before !== after)); }
    else { fail++; console.log('FAIL', slug, JSON.stringify(st)); }
    await ctx.close();
  }

  // 语言切换测试（用 H 型钢页）
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push('lang: ' + e.message));
  await page.goto('http://127.0.0.1:8777/geometry/h-beam-calculator/', { waitUntil: 'networkidle' });
  await page.selectOption('#langSelect', 'en');
  await page.waitForTimeout(500);
  const en = await page.evaluate(() => ({
    head: document.querySelector('.sc-head h2').textContent,
    resultHead: document.querySelector('#scResult .sc-gtitle').textContent,
    fieldLabel: document.querySelector('#scFields label').textContent,
    docVisible: getComputedStyle(document.querySelector('.doc-lang-en')).display,
  }));
  console.log('LANG-EN', JSON.stringify(en));
  if (en.head.indexOf('H-beam') >= 0 && en.resultHead.indexOf('Geometric') >= 0) { pass++; console.log('PASS 语言切换 EN'); }
  else { fail++; console.log('FAIL 语言切换 EN'); }
  await ctx.close();

  // 手动输入测试
  const ctx2 = await browser.newContext();
  const p2 = await ctx2.newPage();
  p2.on('pageerror', e => errors.push('input: ' + e.message));
  await p2.goto('http://127.0.0.1:8777/geometry/tube-calculator/', { waitUntil: 'networkidle' });
  await p2.selectOption('#langSelect', 'zh');
  await p2.fill('#in_D', '219');
  await p2.fill('#in_t', '8');
  await p2.waitForTimeout(300);
  const tube = await p2.evaluate(() => {
    const rows = Array.from(document.querySelectorAll('#scResult .sc-row'));
    const g = rows.find(r => r.innerText.indexOf('重量') >= 0);
    return g ? g.innerText.replace(/\s+/g, ' ') : '';
  });
  console.log('TUBE φ219×8 →', tube, '(理论约 41.6 kg/m)');
  if (tube && /4[01]\./.test(tube)) { pass++; console.log('PASS 手动输入 φ219×8'); }
  else { fail++; console.log('FAIL 手动输入 φ219×8'); }
  await ctx2.close();

  console.log('\n汇总:', pass, '通过,', fail, '失败');
  console.log('ERRORS:', errors.length ? errors.join(' | ') : 'none');
  await browser.close();
  process.exit(fail || errors.length ? 1 : 0);
})();
