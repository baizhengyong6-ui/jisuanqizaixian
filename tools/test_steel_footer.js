// 验证三个型钢页页脚乱码修复 + 语言切换
const { chromium } = require('playwright-core');
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  for (const slug of ['h-beam-size-list', 'hk-beam-size-list', 't-beam-size-list']) {
    await page.goto('http://127.0.0.1:8777/geometry/' + slug + '/', { waitUntil: 'networkidle' });
    const footerVisible = await page.evaluate(() => {
      const sec = document.querySelector('.seo-content');
      return sec ? sec.innerText.includes('鑫垚设计') && !sec.innerText.includes('data-zh=') : false;
    });
    const zhTitle = await page.title();
    console.log(slug, '| 页脚含鑫垚设计且无乱码:', footerVisible, '| title:', zhTitle.slice(0, 40));
    await page.selectOption('#langSelect', 'en');
    const en = await page.evaluate(() => {
      const sec = document.querySelector('.seo-content');
      return {
        title: document.title,
        lang: document.documentElement.lang,
        noAttrs: !sec.innerText.includes('data-en='),
        note: (document.querySelector('.steel-note') || {}).innerText,
        h1: (document.querySelector('.doc-lang-en h1') || {}).innerText
      };
    });
    console.log('  EN:', JSON.stringify(en).slice(0, 360));
  }
  console.log('ERRORS:', errors.length ? errors.join(' | ') : 'none');
  await browser.close();
})();
