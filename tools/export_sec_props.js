"use strict";
/* 批量调用 section-calc.js 同源截面引擎，输出标准规格的截面特性 JSON。
   用法：node tools/export_sec_props.js <input.json> <output.json>
*/
const fs = require('fs');
const vm = require('vm');
const path = require('path');
const ROOT = path.dirname(__dirname);
const src = fs.readFileSync(path.join(ROOT, 'section-calc.js'), 'utf8');
const ctx = {
  window: {},
  document: { body: { getAttribute: () => '' }, documentElement: { lang: 'zh-CN' }, querySelector: () => null },
  console: console,
  Math: Math,
  parseFloat: parseFloat,
  isFinite: isFinite
};
vm.createContext(ctx);
vm.runInContext(src, ctx);
const E = ctx.window.SecEngine;
const input = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = input.map(item => {
  try {
    const r = E.computeAll(item.type, item.p, 7850, item.rolled !== false);
    if (!r || !isFinite(r.A) || r.A <= 0) return null;
    return {
      id: item.id,
      A: r.A / 100,
      g: r.g,
      Ix: r.Ix / 1e4,
      Iy: r.Iy / 1e4,
      ix: r.ix / 10,
      iy: r.iy / 10,
      Wx: Math.max(r.WxT, r.WxB) / 1e3,
      Wy: Math.max(r.WyL, r.WyR) / 1e3,
      cx: r.cx0,
      cy: r.cy0,
      P: r.P * 1e-3
    };
  } catch (e) {
    return null;
  }
}).filter(Boolean);
fs.writeFileSync(process.argv[3], JSON.stringify(out), 'utf8');
console.log('computed', out.length, '/', input.length);
