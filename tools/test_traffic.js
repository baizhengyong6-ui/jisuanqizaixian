// 验证本机流量统计：记录、弹窗、来源识别、清空
const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));

  // 模拟三次访问：直接访问 + 从搜索引擎来 + 站内跳转
  await page.goto('http://127.0.0.1:8777/', { waitUntil: 'networkidle' });
  await page.goto('http://127.0.0.1:8777/geometry/', { waitUntil: 'networkidle' });
  await page.goto('http://127.0.0.1:8777/engineering/', { waitUntil: 'networkidle' });

  await page.click('#trafficLink');
  await page.waitForSelector('#trafficModal');
  const data = await page.evaluate(() => {
    const p = document.querySelector('.tf-panel');
    return {
      kpis: Array.from(p.querySelectorAll('.tf-kpi')).map(e => e.innerText.replace(/\n/g, ':')),
      bars: Array.from(p.querySelectorAll('.tf-bar-row')).map(e => e.innerText.replace(/\n/g, ' ')),
      sources: Array.from(p.querySelectorAll('.tf-src-row')).map(e => e.innerText.replace(/\n/g, ' ')),
      top: Array.from(p.querySelectorAll('.tf-pages li')).map(e => e.innerText.replace(/\n/g, ' ')),
      notice: p.querySelector('.tf-notice').innerText.slice(0, 60),
    };
  });
  console.log('KPIs   :', JSON.stringify(data.kpis));
  console.log('最近5天:', JSON.stringify(data.bars));
  console.log('来源   :', JSON.stringify(data.sources));
  console.log('页面   :', JSON.stringify(data.top));
  console.log('说明   :', data.notice);

  // ESC 关闭
  await page.keyboard.press('Escape');
  console.log('ESC关闭:', await page.evaluate(() => !document.getElementById('trafficModal')));

  // 清空（confirm 自动接受）
  page.on('dialog', d => d.accept());
  await page.click('#trafficLink');
  await page.click('.tf-clear');
  const cleared = await page.evaluate(() => ({
    panel: document.querySelector('.tf-panel .tf-kpi').innerText.replace(/\n/g, ':'),
    storage: localStorage.getItem('sci-calc-traffic-v1'),
  }));
  console.log('清空后 :', JSON.stringify(cleared));
  console.log('ERRORS :', errors.length ? errors.join(' | ') : 'none');
  await browser.close();
})();
