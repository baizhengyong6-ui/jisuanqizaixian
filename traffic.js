/* 流量统计弹窗：优先显示百度统计真实数据（traffic-real.json），
   无真实数据时回退到本机 localStorage 记录。token 只在服务端取数，前端只读取静态 JSON。 */
(function(){
  'use strict';
  var KEY = 'sci-calc-traffic-v1';
  var MAX_DAYS = 90;
  var realData = null;          // 百度统计真实数据
  var realLoaded = false;
  var isZh = function(){ return (document.documentElement.lang || 'zh').indexOf('zh') === 0; };
  var txt = function(zh, en){ return isZh() ? zh : en; };

  /* ---------- 本机记录（对照用） ---------- */
  function record(){
    var entry = { t:Date.now(), p:location.pathname, r:document.referrer || '',
      lang:document.documentElement.lang || '',
      dev:/Mobi|Android|iPhone|iPad/i.test(navigator.userAgent) ? 'mobile' : 'desktop' };
    var list = [];
    try { list = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch(e){ list = []; }
    if (!Array.isArray(list)) list = [];
    list.push(entry);
    var cutoff = Date.now() - MAX_DAYS * 86400000;
    list = list.filter(function(x){ return x && x.t > cutoff; });
    if (list.length > 3000) list = list.slice(-3000);
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch(e){}
  }
  var ENGINES = /(google|baidu|bing|sogou|so\.com|360|yahoo|duckduckgo|yandex|ecosia)/i;
  function sourceOf(ref){
    if (!ref) return 'direct';
    try { var u = new URL(ref);
      if (u.hostname === location.hostname) return 'internal';
      if (ENGINES.test(u.hostname)) return 'search';
      return 'external';
    } catch(e){ return 'external'; }
  }
  var SOURCE_NAMES = {
    direct:['直接访问 / 书签','Direct / bookmark'], search:['搜索引擎','Search engine'],
    external:['外部网站','External site'], internal:['站内跳转','Internal link']
  };
  function dayKey(ts){ var d = new Date(ts);
    return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
  function labelOf(key){ var p = key.split('-'); return parseInt(p[1],10)+'/'+parseInt(p[2],10); }
  function localSummary(){
    var list = [];
    try { list = JSON.parse(localStorage.getItem(KEY) || '[]') || []; } catch(e){ list = []; }
    if (!Array.isArray(list)) list = [];
    var days = {}, sources = {direct:0,search:0,external:0,internal:0};
    list.forEach(function(x){ if(!x||!x.t) return;
      var k = dayKey(x.t); days[k] = (days[k]||0)+1;
      sources[sourceOf(x.r||'')]++;
    });
    var last5 = [], now = new Date(); now.setHours(0,0,0,0);
    for (var i=4;i>=0;i--){ var d = new Date(now.getTime()-i*86400000);
      var k = dayKey(d.getTime()); last5.push([labelOf(k), days[k]||0]); }
    return { total:list.length, last5:last5, sources:sources };
  }

  /* ---------- 加载真实数据 ---------- */
  function loadReal(){
    try {
      var xhr = new XMLHttpRequest();
      xhr.open('GET', '/traffic-real.json?cb=' + Date.now(), true);
      xhr.onreadystatechange = function(){
        if (xhr.readyState !== 4) return;
        realLoaded = true;
        if (xhr.status === 200){
          try {
            var d = JSON.parse(xhr.responseText);
            // 必须是百度统计产生、且在有效期内的数据才算真实
            if (d && d.provider === 'baidu-tongji' && d.total) realData = d;
          } catch(e){}
        }
        var m = document.getElementById('trafficModal');
        if (m){ var panel = m.querySelector('.tf-panel');
          if (panel){ panel.innerHTML = render(); bindPanel(m); } }
      };
      xhr.send();
    } catch(e){ realLoaded = true; }
  }

  /* ---------- 工具 ---------- */
  function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g, function(c){
    return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function num(v){ return (v==null||v==='')?'—':Number(v).toLocaleString(); }
  function barsOf(rows, unit){
    var max = Math.max.apply(null, rows.map(function(x){ return Number(x[1])||0; }).concat([1]));
    return rows.map(function(x){
      var n = Number(x[1])||0, pct = Math.round(n/max*100);
      return '<div class="tf-bar-row"><span class="tf-bar-label">'+esc(x[0])+'</span>'
        +'<div class="tf-bar-track"><div class="tf-bar-fill" style="width:'+pct+'%"></div></div>'
        +'<span class="tf-bar-num">'+num(n)+(unit||'')+'</span></div>';
    }).join('');
  }

  /* ---------- 真实数据渲染 ---------- */
  function renderReal(){
    var d = realData;
    var pv = (d.total && d.total.pv) || 0, uv = (d.total && d.total.uv) || 0;
    var daily = (d.daily||[]).map(function(x){
      var label = (x.date||'').replace(/^\d{4}\//,'');
      return [label || x.date, x.pv_count || 0];
    }).reverse();
    var dayBars = barsOf(daily);

    // 来源：百度返回 fields 通常 [来源维度, pv_count, visitor_count, ...]
    var srcRows = (d.sources||[]).map(function(x){
      return [x.name || x.source_name || '—', x.pv_count || 0];
    }).filter(function(x){ return x[0] !== '—' && x[0] !== ''; }).slice(0,8);
    var srcHtml = srcRows.length ? barsOf(srcRows) : '<p class="tf-empty">'+esc(txt('暂无来源数据','No source data'))+'</p>';

    var pageRows = (d.pages||[]).map(function(x){
      var name = x.name || x.page_path || '—';
      if (name.length > 48) name = name.slice(0,48)+'…';
      return '<li><span class="tf-page">'+esc(name)+'</span><span class="tf-bar-num">'+num(x.pv_count||0)+'</span></li>';
    }).slice(0,6).join('');

    var local = localSummary();
    return ''
      + '<div class="tf-head"><h2>'+esc(txt('网站访问统计','Website traffic'))+'</h2>'
      + '<button type="button" class="tf-close" aria-label="close">×</button></div>'
      + '<p class="tf-badge">'+esc(txt('数据来源：百度统计（全站真实访客）','Source: Baidu Tongji (real visitors)'))+'</p>'
      + '<p class="tf-notice">'+esc(txt(
          '统计区间：'+(d.start_date||'')+' 至 '+(d.end_date||'')+' · 数据更新于 '+(d.generated_at||'').replace('T',' ')+
          '。以下为全站所有访客的真实数据，非仅本机。',
          'Period: '+(d.start_date||'')+' to '+(d.end_date||'')+' · updated '+(d.generated_at||'').replace('T',' ')+
          '. Real data across all visitors, not just this device.'))+'</p>'
      + '<div class="tf-kpis">'
      + '<div class="tf-kpi"><b>'+num(pv)+'</b><span>'+esc(txt('浏览量 PV','Page views'))+'</span></div>'
      + '<div class="tf-kpi"><b>'+num(uv)+'</b><span>'+esc(txt('访客数 UV','Visitors'))+'</span></div>'
      + '<div class="tf-kpi"><b>'+num(daily.length)+'</b><span>'+esc(txt('统计天数','Days'))+'</span></div>'
      + '<div class="tf-kpi"><b>'+num(local.total)+'</b><span>'+esc(txt('本机访问（对照）','This device'))+'</span></div>'
      + '</div>'
      + '<h3>'+esc(txt('每日浏览量','Daily page views'))+'</h3><div class="tf-chart">'+dayBars+'</div>'
      + '<h3>'+esc(txt('访问来源','Traffic sources'))+'</h3><div class="tf-chart">'+srcHtml+'</div>'
      + '<h3>'+esc(txt('热门页面','Top pages'))+'</h3><ul class="tf-pages">'+(pageRows||'<li>'+esc(txt('暂无', 'None'))+'</li>')+'</ul>'
      + '<div class="tf-foot"><span>'+esc(txt('真实数据由百度统计采集 · 服务端定时更新','Collected by Baidu Tongji · refreshed server-side'))+'</span></div>';
  }

  /* ---------- 本机数据渲染（回退） ---------- */
  function renderLocal(){
    var s = localSummary();
    var srcTotal = s.sources.direct+s.sources.search+s.sources.external+s.sources.internal || 1;
    var srcRows = Object.keys(SOURCE_NAMES).map(function(k){
      var n = s.sources[k], pct = Math.round(n/srcTotal*100);
      return '<div class="tf-src-row"><span>'+esc(txt(SOURCE_NAMES[k][0],SOURCE_NAMES[k][1]))+'</span>'
        +'<div class="tf-bar-track"><div class="tf-bar-fill tf-src-'+k+'" style="width:'+pct+'%"></div></div>'
        +'<span class="tf-bar-num">'+n+' ('+pct+'%)</span></div>';
    }).join('');
    return ''
      + '<div class="tf-head"><h2>'+esc(txt('本机流量统计','Local traffic stats'))+'</h2>'
      + '<button type="button" class="tf-close" aria-label="close">×</button></div>'
      + '<p class="tf-notice">'+esc(txt(
          '真实统计尚未接入或暂未生成数据。当前显示本机记录（最多 90 天），不代表全站流量。',
          'Real analytics is not available yet. Showing this browser\'s records (up to 90 days), not site-wide traffic.'))+'</p>'
      + '<div class="tf-kpis">'
      + '<div class="tf-kpi"><b>'+s.total+'</b><span>'+esc(txt('本机访问次数','Local visits'))+'</span></div>'
      + '</div>'
      + '<h3>'+esc(txt('最近 5 天访问','Last 5 days'))+'</h3><div class="tf-chart">'+barsOf(s.last5)+'</div>'
      + '<h3>'+esc(txt('访问来源','Traffic sources'))+'</h3><div class="tf-chart">'+srcRows+'</div>'
      + '<div class="tf-foot"><button type="button" class="tf-clear">'+esc(txt('清空本机记录','Clear local data'))+'</button>'
      + '<span>'+esc(txt('数据仅存本机 · 不上传','Stored on this device only'))+'</span></div>';
  }

  function render(){ return realData ? renderReal() : renderLocal(); }

  /* ---------- 弹窗 ---------- */
  function bindPanel(wrap){
    var close = wrap.querySelector('.tf-close');
    if (close) close.addEventListener('click', function(){ wrap.remove(); });
    var clear = wrap.querySelector('.tf-clear');
    if (clear) clear.addEventListener('click', function(){
      if (window.confirm(txt('确定清空本机访问记录？此操作不可恢复。','Clear all local visit records? This cannot be undone.'))){
        try { localStorage.removeItem(KEY); } catch(e){}
        wrap.querySelector('.tf-panel').innerHTML = render(); bindPanel(wrap);
      }
    });
  }
  function openModal(){
    var old = document.getElementById('trafficModal');
    if (old) old.remove();
    var wrap = document.createElement('div');
    wrap.id = 'trafficModal'; wrap.className = 'tf-overlay';
    wrap.innerHTML = '<div class="tf-panel" role="dialog" aria-modal="true" aria-label="traffic stats">' + render() + '</div>';
    document.body.appendChild(wrap);
    wrap.addEventListener('click', function(e){ if (e.target === wrap) wrap.remove(); });
    bindPanel(wrap);
    if (!realLoaded) loadReal();   // 首次打开时异步取真实数据，回来自动刷新
    document.addEventListener('keydown', function escHandler(e){
      if (e.key === 'Escape'){ var m = document.getElementById('trafficModal'); if (m) m.remove();
        document.removeEventListener('keydown', escHandler); }
    });
  }
  function bindLink(){
    var a = document.getElementById('trafficLink');
    if (!a || a.dataset.bound) return;
    a.dataset.bound = '1';
    a.addEventListener('click', function(e){ e.preventDefault(); openModal(); });
  }

  record();
  loadReal();   // 页面加载时预取，点开即有真实数据
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bindLink);
  else bindLink();
})();
