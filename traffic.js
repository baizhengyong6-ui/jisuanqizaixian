/* 本机流量统计：记录当前浏览器对本站的访问，点页脚「流量统计」查看。
   数据仅存于 localStorage，不上传服务器，不代表全站真实访问量。 */
(function(){
  'use strict';
  var KEY = 'sci-calc-traffic-v1';
  var MAX_DAYS = 90;
  var isZh = function(){ return (document.documentElement.lang || 'zh').indexOf('zh') === 0; };
  var txt = function(zh, en){ return isZh() ? zh : en; };

  /* ---------- 记录一次访问 ---------- */
  function record(){
    var entry = {
      t: Date.now(),
      p: location.pathname,
      r: document.referrer || '',
      lang: document.documentElement.lang || '',
      dev: /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? 'mobile' : 'desktop'
    };
    var list = [];
    try { list = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch(e){ list = []; }
    if (!Array.isArray(list)) list = [];
    list.push(entry);
    // 只保留最近 MAX_DAYS 天
    var cutoff = Date.now() - MAX_DAYS * 86400000;
    list = list.filter(function(x){ return x && x.t > cutoff; });
    if (list.length > 3000) list = list.slice(-3000);
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch(e){}
  }

  /* ---------- 来源分类 ---------- */
  var ENGINES = /(google|baidu|bing|sogou|so\.com|360|yahoo|duckduckgo|yandex|ecosia)/i;
  function sourceOf(ref){
    if (!ref) return 'direct';
    try {
      var u = new URL(ref);
      if (u.hostname === location.hostname) return 'internal';
      if (ENGINES.test(u.hostname)) return 'search';
      return 'external';
    } catch(e){ return 'external'; }
  }
  var SOURCE_NAMES = {
    direct:   ['直接访问 / 书签', 'Direct / bookmark'],
    search:   ['搜索引擎', 'Search engine'],
    external: ['外部网站', 'External site'],
    internal: ['站内跳转', 'Internal link']
  };

  /* ---------- 日期工具（本地时区） ---------- */
  function dayKey(ts){
    var d = new Date(ts);
    return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0');
  }
  function labelOf(key){
    var p = key.split('-');
    return parseInt(p[1],10) + '/' + parseInt(p[2],10);
  }

  /* ---------- 统计汇总 ---------- */
  function summary(){
    var list = [];
    try { list = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch(e){ list = []; }
    if (!Array.isArray(list)) list = [];
    var days = {}, sources = {direct:0, search:0, external:0, internal:0}, pages = {};
    list.forEach(function(x){
      if (!x || !x.t) return;
      var k = dayKey(x.t);
      days[k] = (days[k] || 0) + 1;
      sources[sourceOf(x.r || '')]++;
      pages[x.p || '/'] = (pages[x.p || '/'] || 0) + 1;
    });
    var topPages = Object.keys(pages).map(function(k){ return [k, pages[k]]; })
      .sort(function(a,b){ return b[1] - a[1]; }).slice(0, 6);
    var last5 = [], now = new Date();
    now.setHours(0,0,0,0);
    for (var i = 4; i >= 0; i--){
      var d = new Date(now.getTime() - i * 86400000);
      var k = d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0');
      last5.push([labelOf(k), days[k] || 0]);
    }
    var mobile = list.filter(function(x){ return x.dev === 'mobile'; }).length;
    return { total: list.length, last5: last5, sources: sources, topPages: topPages,
             desktop: list.length - mobile, mobile: mobile, first: list.length ? list[0].t : 0 };
  }

  /* ---------- 弹窗 ---------- */
  function esc(s){ return String(s).replace(/[&<>"']/g, function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];
  }); }

  function render(){
    var s = summary();
    var max = Math.max.apply(null, s.last5.map(function(x){ return x[1]; }).concat([1]));
    var bars = s.last5.map(function(x){
      var pct = Math.round(x[1] / max * 100);
      return '<div class="tf-bar-row"><span class="tf-bar-label">' + esc(x[0]) + '</span>'
        + '<div class="tf-bar-track"><div class="tf-bar-fill" style="width:' + pct + '%"></div></div>'
        + '<span class="tf-bar-num">' + x[1] + '</span></div>';
    }).join('');

    var srcTotal = s.sources.direct + s.sources.search + s.sources.external + s.sources.internal || 1;
    var srcRows = Object.keys(SOURCE_NAMES).map(function(k){
      var n = s.sources[k], pct = Math.round(n / srcTotal * 100);
      return '<div class="tf-src-row"><span>' + esc(txt(SOURCE_NAMES[k][0], SOURCE_NAMES[k][1])) + '</span>'
        + '<div class="tf-bar-track"><div class="tf-bar-fill tf-src-' + k + '" style="width:' + pct + '%"></div></div>'
        + '<span class="tf-bar-num">' + n + ' (' + pct + '%)</span></div>';
    }).join('');

    var pageRows = s.topPages.length ? s.topPages.map(function(x){
      return '<li><span class="tf-page">' + esc(x[0]) + '</span><span class="tf-bar-num">' + x[1] + '</span></li>';
    }).join('') : '<li>' + esc(txt('暂无记录', 'No records yet')) + '</li>';

    var dateText = s.first ? new Date(s.first).toLocaleDateString() : '—';
    return ''
      + '<div class="tf-head"><h2>' + esc(txt('本机流量统计', 'Local traffic stats')) + '</h2>'
      + '<button type="button" class="tf-close" aria-label="close">×</button></div>'
      + '<p class="tf-notice">' + esc(txt(
          '说明：本统计仅记录当前浏览器访问本网站的记录，数据保存在本机（最多 90 天），不代表网站全部访客的真实流量。',
          'Note: these stats only cover visits from this browser. Data is stored locally (up to 90 days) and does not represent traffic from all visitors.'))
      + '</p>'
      + '<div class="tf-kpis">'
      + '<div class="tf-kpi"><b>' + s.total + '</b><span>' + esc(txt('总访问次数', 'Total visits')) + '</span></div>'
      + '<div class="tf-kpi"><b>' + s.desktop + '</b><span>' + esc(txt('电脑端', 'Desktop')) + '</span></div>'
      + '<div class="tf-kpi"><b>' + s.mobile + '</b><span>' + esc(txt('手机端', 'Mobile')) + '</span></div>'
      + '<div class="tf-kpi"><b>' + esc(dateText) + '</b><span>' + esc(txt('首次记录', 'First record')) + '</span></div>'
      + '</div>'
      + '<h3>' + esc(txt('最近 5 天访问', 'Last 5 days')) + '</h3><div class="tf-chart">' + bars + '</div>'
      + '<h3>' + esc(txt('访问来源', 'Traffic sources')) + '</h3><div class="tf-chart">' + srcRows + '</div>'
      + '<h3>' + esc(txt('常看页面', 'Top pages')) + '</h3><ul class="tf-pages">' + pageRows + '</ul>'
      + '<div class="tf-foot"><button type="button" class="tf-clear">' + esc(txt('清空本机记录', 'Clear local data')) + '</button>'
      + '<span>' + esc(txt('数据仅存本机 · 不上传', 'Stored on this device only')) + '</span></div>';
  }

  function openModal(){
    var old = document.getElementById('trafficModal');
    if (old) old.remove();
    var wrap = document.createElement('div');
    wrap.id = 'trafficModal';
    wrap.className = 'tf-overlay';
    wrap.innerHTML = '<div class="tf-panel" role="dialog" aria-modal="true" aria-label="traffic stats">' + render() + '</div>';
    document.body.appendChild(wrap);
    wrap.addEventListener('click', function(e){ if (e.target === wrap) wrap.remove(); });
    function bindPanel(){
      wrap.querySelector('.tf-close').addEventListener('click', function(){ wrap.remove(); });
      wrap.querySelector('.tf-clear').addEventListener('click', function(){
        if (window.confirm(txt('确定清空本机访问记录？此操作不可恢复。', 'Clear all local visit records? This cannot be undone.'))){
          try { localStorage.removeItem(KEY); } catch(e){}
          wrap.querySelector('.tf-panel').innerHTML = render();
          bindPanel();
        }
      });
    }
    bindPanel();
    document.addEventListener('keydown', function escHandler(e){
      if (e.key === 'Escape'){ var m = document.getElementById('trafficModal'); if (m) m.remove();
        document.removeEventListener('keydown', escHandler); }
    });
  }

  /* ---------- 页脚入口 ---------- */
  function bindLink(){
    var a = document.getElementById('trafficLink');
    if (!a || a.dataset.bound) return;
    a.dataset.bound = '1';
    a.addEventListener('click', function(e){ e.preventDefault(); openModal(); });
  }

  record();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bindLink);
  else bindLink();
})();
