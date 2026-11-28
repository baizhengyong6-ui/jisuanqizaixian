// 验证流量弹窗两条路径：无真实数据→本机；有真实数据→百度统计
const { chromium } = require('playwright-core');
const fs = require('fs');
const REAL = 'scientific-calculator/traffic-real.json';
const backup = fs.readFileSync(REAL, 'utf8');

(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const errors = [];
  const run = async (label) => {
    const ctx = await browser.newContext();
    const page = await ctx.newPage();
    page.on('pageerror', e => errors.push(label + ': ' + e.message));
    await page.goto('http://127.0.0.1:8777/', { waitUntil: 'networkidle' });
    await page.click('#trafficLink');
    await page.waitForTimeout(900);
    const r = await page.evaluate(() => {
      const p = document.querySelector('.tf-panel');
      return {
        title: p.querySelector('.tf-head h2').textContent,
        badge: p.querySelector('.tf-badge') ? p.querySelector('.tf-badge').textContent : null,
        kpis: Array.from(p.querySelectorAll('.tf-kpi')).map(e => e.innerText.replace(/\n/g, ':')),
        h3: Array.from(p.querySelectorAll('h3')).map(e => e.textContent),
      };
    });
    console.log(label, JSON.stringify(r));
    await ctx.close();
  };

  // 路径1：占位（无真实数据）
  await run('NO-REAL ');

  // 路径2：模拟真实数据
  fs.writeFileSync(REAL, JSON.stringify({
    provider: 'baidu-tongji', site_id: '12345', start_date: '20261124', end_date: '20261128',
    generated_at: '2026-11-28T23:59:00',
    total: { pv: 1234, uv: 567 },
    daily: [
      { date: '2026/11/24', pv_count: 210 }, { date: '2026/11/25', pv_count: 240 },
      { date: '2026/11/26', pv_count: 180 }, { date: '2026/11/27', pv_count: 300 },
      { date: '2026/11/28', pv_count: 304 },
    ],
    sources: [
      { name: '直接访问', pv_count: 600 }, { name: '搜索引擎', pv_count: 400 },
      { name: '外部链接', pv_count: 234 },
    ],
    pages: [{ name: '/', pv_count: 800 }, { name: '/geometry/h-beam-size-list/', pv_count: 100 }],
  }, null, 2));
  await run('REAL    ');

  fs.writeFileSync(REAL, backup);
  console.log('ERRORS:', errors.length ? errors.join(' | ') : 'none');
  await browser.close();
})();
