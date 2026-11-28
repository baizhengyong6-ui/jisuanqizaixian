// 只读探测：用本机 Chrome 登录态访问 EdgeOne 控制台统计页
const { chromium } = require('playwright-core');
const PROFILE = 'C:\\Users\\b\\AppData\\Local\\Google\\Chrome\\User Data';
(async () => {
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    channel: 'chrome',
    headless: true,
    args: ['--no-first-run', '--no-default-browser-check'],
  });
  const page = ctx.pages()[0] || await ctx.newPage();
  const urls = [
    'https://console.cloud.tencent.com/edgeone/pages/project/makers-4dgd6e8upqs9/analytics',
    'https://console.cloud.tencent.com/edgeone/pages/project/makers-4dgd6e8upqs9',
  ];
  for (const url of urls) {
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
      await page.waitForTimeout(6000);
      console.log('URL:', page.url());
      const text = await page.evaluate(() => document.body.innerText.slice(0, 900));
      console.log('TEXT:', text.replace(/\s+/g, ' ').slice(0, 700));
      console.log('---');
    } catch (e) { console.log('ERR', url, e.message.slice(0, 120)); }
  }
  await ctx.close();
})();
