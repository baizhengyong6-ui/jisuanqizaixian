"use strict";
/* 本轮任务书新功能回归测试（Playwright，需本地 8777 服务） */
const { chromium } = require('playwright-core');
const BASE = 'http://127.0.0.1:8777';
let pass = 0, fail = 0;
function ok(name, cond, info) {
  if (cond) { pass++; console.log('PASS', name, info || ''); }
  else { fail++; console.log('FAIL', name, info || ''); }
}
(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  const ctx = await browser.newContext({ locale: 'zh-CN' });
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push(e.message));

  // P0-1 简支梁四荷载
  await page.goto(BASE + '/engineering/', { waitUntil: 'domcontentloaded' });
  await page.selectOption('#beamType', 'udl');
  await page.fill('#beamQ', '10'); await page.fill('#beamL', '6');
  await page.click('#beamCalc');
  let txt = await page.locator('#beamResult').innerText();
  ok('P0-1 均布 RA=RB=30', txt.includes('30') && txt.includes('45'), txt.replace(/\n/g, ' | ').slice(0, 140));
  await page.selectOption('#beamType', 'point-mid');
  await page.fill('#beamP', '60');
  await page.click('#beamCalc');
  txt = await page.locator('#beamResult').innerText();
  ok('P0-1 跨中集中力 M=90', txt.includes('90'), txt.replace(/\n/g, ' | ').slice(0, 140));
  await page.selectOption('#beamType', 'point-pos');
  await page.fill('#beamA', '2');
  await page.click('#beamCalc');
  txt = await page.locator('#beamResult').innerText();
  ok('P0-1 任意位置集中力 RA=40/RB=20', txt.includes('40') && txt.includes('20'), txt.replace(/\n/g, ' | ').slice(0, 140));
  await page.selectOption('#beamType', 'udl-point');
  await page.click('#beamCalc');
  txt = await page.locator('#beamResult').innerText();
  ok('P0-1 组合荷载出反力', txt.includes('RA') && txt.includes('RB'), txt.replace(/\n/g, ' | ').slice(0, 140));

  // P1-1 轴压稳定 φ
  await page.fill('#stressN', '1000'); await page.fill('#stressA', '50');
  await page.fill('#stressL0', '6000'); await page.fill('#stressIx', '30');
  await page.click('#stressAxialCalc');
  txt = await page.locator('#stressAxialResult').innerText();
  ok('P1-1 轴压稳定输出 λ/φ', txt.includes('λ') && txt.includes('φ'), txt.replace(/\n/g, ' | ').slice(0, 180));

  // P1-2 移轴 + 镀锌
  await page.goto(BASE + '/geometry/h-beam-calculator/', { waitUntil: 'domcontentloaded' });
  const before = await page.locator('#scResult').innerText();
  await page.fill('#scShiftD', '100');
  const after = await page.locator('#scResult').innerText();
  ok('P1-2 移轴惯性矩出现', after.includes("I'x") && after.length > before.length, after.slice(-160).replace(/\n/g, ' | '));
  await page.goto(BASE + '/geometry/tube-calculator/', { waitUntil: 'domcontentloaded' });
  const tube = await page.locator('#scResult').innerText();
  ok('P1-2 镀锌系数提示出现', tube.includes('镀锌'), tube.slice(-140).replace(/\n/g, ' | '));

  // P0-2 三张型钢规格表表头/数据列对齐 + 重心/外表面积
  for (const slug of ['h-beam-size-list', 'hk-beam-size-list', 't-beam-size-list']) {
    await page.goto(BASE + '/geometry/' + slug + '/', { waitUntil: 'domcontentloaded' });
    const cols = await page.evaluate(() => {
      const t = document.querySelector('.steel-table');
      const h1 = t.querySelectorAll('thead tr')[0].querySelectorAll('th');
      const h2 = t.querySelectorAll('thead tr')[1].querySelectorAll('th');
      let span = 0;
      h1.forEach(th => span += (+th.getAttribute('colspan') || 1));
      let span2 = 0;
      h2.forEach(th => span2 += (+th.getAttribute('colspan') || 1));
      h1.forEach(th => { if ((+th.getAttribute('rowspan') || 1) > 1) span2 += 1; });
      const row = t.querySelector('tbody tr');
      return { span, span2, cells: row.children.length, head: t.querySelector('thead').innerText.replace(/\s+/g, ' ') };
    });
    ok('P0-2 ' + slug + ' 列对齐', cols.span === cols.cells && cols.span2 === cols.cells &&
       cols.head.includes('外表面积') && (cols.head.includes('重心')), JSON.stringify(cols));
  }
  // P2-2 规格表收藏与单位切换
  await page.click('#steelUnit');
  const dimAfter = await page.locator('.steel-table tbody tr:first-child td[data-mm="1"]').first().innerText();
  ok('P2-2 规格表单位切换 mm→cm', parseFloat(dimAfter) < 60, 'first dim=' + dimAfter);
  await page.click('.steel-table tbody tr:first-child .db-fav');
  await page.click('#steelFavOnly');
  const favRows = await page.locator('.steel-table tbody tr:visible').count();
  ok('P2-2 规格表收藏过滤', favRows === 1, 'visible=' + favRows);
  await page.reload({ waitUntil: 'domcontentloaded' });
  const favPersist = await page.locator('.steel-table tbody tr:first-child .db-fav').innerText();
  ok('P2-2 收藏刷新后保留', favPersist === '★', 'star=' + favPersist);

  // P0-3 钢材理论重量速查
  await page.goto(BASE + '/materials/steel-weight-lookup/', { waitUntil: 'domcontentloaded' });
  const cats = await page.locator('#wlCat option').count();
  const specs = await page.locator('#wlSpec option').count();
  await page.selectOption('#wlCat', 'bar_round');
  await page.selectOption('#wlSpec', '0');
  await page.fill('#wlLen', '10'); await page.fill('#wlQty', '5');
  const wl = await page.locator('#wlResult').innerText();
  ok('P0-3 速查覆盖 ≥6 类且每类 ≥10 规格', cats >= 6 && specs >= 10, 'cats=' + cats + ' specs=' + specs);
  ok('P0-3 总重计算', wl.includes('总重量') && wl.includes('折合吨数'), wl.replace(/\n/g, ' | ').slice(0, 180));

  // #55 大规模型材数据库
  await page.goto(BASE + '/materials/steel-database/', { waitUntil: 'domcontentloaded' });
  const dbInfo = await page.evaluate(() => ({ cats: window.STEEL_DB.cats.length, rows: window.STEEL_DB.rows.length }));
  const dbHeadCols = await page.evaluate(() => {
    const t = document.getElementById('dbTable');
    let s1 = 0; t.querySelectorAll('thead tr:first-child th').forEach(th => s1 += (+th.getAttribute('colspan') || 1));
    let s2 = 0; t.querySelectorAll('thead tr:nth-child(2) th').forEach(th => s2 += (+th.getAttribute('colspan') || 1));
    t.querySelectorAll('thead tr:first-child th').forEach(th => { if ((+th.getAttribute('rowspan') || 1) > 1) s2 += 1; });
    return { s1, s2, cells: t.querySelector('tbody tr').children.length };
  });
  ok('#55 数据库规模 25 类 / ≥3000 行', dbInfo.cats === 25 && dbInfo.rows >= 3000, JSON.stringify(dbInfo));
  ok('#55 数据库表头与数据列对齐', dbHeadCols.s1 === dbHeadCols.s2 && dbHeadCols.s1 === dbHeadCols.cells, JSON.stringify(dbHeadCols));
  await page.selectOption('#dbCat', 'tube_seamless');
  await page.fill('#dbSearch', 'φ159×6');
  const found = await page.locator('#dbBody tr:visible').count();
  ok('#55 数据库检索', found >= 1, 'found=' + found);
  await page.click('#dbUnit');
  ok('P2-2 数据库单位切换', (await page.locator('#dbUnit').innerText()).includes('cm'), '');
  await page.click('#dbBody tr:first-child .db-fav');
  await page.click('#dbFavOnly');
  ok('P2-2 数据库收藏过滤', await page.locator('#dbBody tr:visible').count() === 1, '');

  // P1-3 / P1-4 教学页
  for (const [slug, marker] of [['geometric-construction-analysis', 'W = 3m'], ['influence-line', 'a·b']]) {
    await page.goto(BASE + '/engineering/' + slug + '/', { waitUntil: 'domcontentloaded' });
    const body = await page.locator('body').innerText();
    const figs = await page.locator('.teach-fig svg').count();
    ok('P1-3/4 ' + slug, body.includes(marker) && figs >= 4, 'figs=' + figs);
  }

  // P2-3 导出计算书按钮与打印页眉
  await page.goto(BASE + '/engineering/stress-check/', { waitUntil: 'domcontentloaded' });
  await page.evaluate(() => { window.print = function(){ window.__printed = true; }; });
  await page.click('#printReportBtn');
  const printed = await page.evaluate(() => ({ called: !!window.__printed, header: !!document.getElementById('printHeader') }));
  ok('P2-3 导出计算书生成 A4 页眉', printed.called && printed.header, JSON.stringify(printed));

  // P2-4 常见错误 ≥3 条
  for (const slug of ['engineering/simply-supported-beam', 'engineering/stress-check',
                      'engineering/radius-of-gyration-calculator', 'geometry/h-beam-calculator',
                      'materials/steel-weight-lookup']) {
    await page.goto(BASE + '/' + slug + '/', { waitUntil: 'domcontentloaded' });
    const n = await page.locator('.tool-doc.doc-lang-zh .doc-mistakes li').count();
    ok('P2-4 ' + slug + ' 常见错误 ≥3', n >= 3, 'items=' + n);
  }

  // 入口链接：侧栏 + 分类页正文
  for (const slug of ['geometric-construction-analysis', 'influence-line']) {
    await page.goto(BASE + '/engineering/', { waitUntil: 'domcontentloaded' });
    const inNav = await page.locator('.nav a.nav-sub-item[href="/engineering/' + slug + '/"]').count();
    const inHub = await page.locator('.hub-links a[href="/engineering/' + slug + '/"]').count();
    ok('入口 /engineering/' + slug, inNav >= 1 && inHub >= 1, 'nav=' + inNav + ' hub=' + inHub);
  }
  for (const slug of ['steel-weight-lookup', 'steel-database']) {
    await page.goto(BASE + '/materials/', { waitUntil: 'domcontentloaded' });
    const inNav = await page.locator('.nav a.nav-sub-item[href="/materials/' + slug + '/"]').count();
    const inHub = await page.locator('.hub-links a[href="/materials/' + slug + '/"]').count();
    ok('入口 /materials/' + slug, inNav >= 1 && inHub >= 1, 'nav=' + inNav + ' hub=' + inHub);
  }
  const hubCount = await page.evaluate(() => document.querySelectorAll('.tool-doc.doc-lang-zh .hub-links a').length);
  ok('材料分类页工具入口数=4', hubCount === 4, 'links=' + hubCount);
  await page.goto(BASE + '/engineering/', { waitUntil: 'domcontentloaded' });
  const engHubCount = await page.evaluate(() => document.querySelectorAll('.tool-doc.doc-lang-zh .hub-links a').length);
  ok('工程分类页工具入口数=7', engHubCount === 7, 'links=' + engHubCount);

  // 全站 URL 200
  const sitemap = await (await page.request.get(BASE + '/sitemap.xml')).text();
  const urls = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1].replace('https://engcalculator.work', BASE));
  let bad = [];
  for (const u of urls) {
    const r = await page.request.get(u);
    if (r.status() !== 200) bad.push(u + ':' + r.status());
  }
  ok('全站 sitemap URL 可访问', bad.length === 0, 'urls=' + urls.length + ' bad=' + bad.join(','));

  ok('无 JS 运行时错误', errs.length === 0, errs.slice(0, 3).join(' | '));
  console.log('汇总:', pass + ' 通过,', fail + ' 失败');
  await browser.close();
  process.exit(fail ? 1 : 0);
})();
