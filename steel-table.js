/* 型钢数据表筛选：关键字过滤 + △基准规格过滤 + ★收藏 + mm/cm 单位切换 + 计数 */
(function(){
  var input=document.getElementById('steelFilter');
  var mark=document.getElementById('steelMarkOnly');
  var favOnly=document.getElementById('steelFavOnly');
  var unitBtn=document.getElementById('steelUnit');
  var count=document.getElementById('steelCount');
  var tbody=document.getElementById('steelBody');
  if(!input||!tbody) return;
  var rows=Array.prototype.slice.call(tbody.querySelectorAll('tr'));
  var total=rows.length;
  var FAV_KEY='engcalc_steel_favs_v1';
  var favs={};
  try{ favs=JSON.parse(localStorage.getItem(FAV_KEY)||'{}'); }catch(e){ favs={}; }
  var mmCells=Array.prototype.slice.call(tbody.querySelectorAll('td[data-mm="1"]'));
  var origMm=mmCells.map(function(td){return td.textContent;});
  var origTexts=rows.map(function(tr){return tr.textContent.toLowerCase();});
  var cmMode=false;
  var zh=function(){return (document.documentElement.lang||'zh-CN').indexOf('zh')===0;};
  var t=function(z,e){return zh()?z:e;};
  function paintFavs(){
    rows.forEach(function(tr){
      var k=tr.getAttribute('data-fav-key'), b=tr.querySelector('.db-fav');
      if(b){b.textContent=favs[k]?'★':'☆';tr.classList.toggle('is-fav',!!favs[k]);}
    });
  }
  function applyUnit(){
    mmCells.forEach(function(td,i){
      var s=(origMm[i]||'').trim();
      if(cmMode&&s){
        // 仅转换纯数字尺寸，含符号/范围的文本保持原样
        td.textContent=/^\d+(?:\.\d+)?$/.test(s)?(parseFloat(s)/10).toFixed(2).replace(/\.?0+$/,''):s;
      }else td.textContent=s;
    });
    if(unitBtn)unitBtn.textContent=cmMode?t('单位 cm/kg','Units cm/kg'):t('单位 mm/kg','Units mm/kg');
  }
  function update(){
    var q=(input.value||'').trim().toLowerCase();
    var mo=mark&&mark.checked, fo=favOnly&&favOnly.checked;
    var n=0;
    rows.forEach(function(tr,i){
      var text=origTexts[i];
      var hit=(!q||text.indexOf(q)>=0)&&(!mo||tr.getAttribute('data-mark')==='1')&&(!fo||favs[tr.getAttribute('data-fav-key')]);
      tr.style.display=hit?'':'none';
      if(hit)n++;
    });
    if(count)count.textContent=zh?('显示 '+n+' / '+total+' 行'):('Showing '+n+' / '+total+' rows');
  }
  input.addEventListener('input',update);
  if(mark)mark.addEventListener('change',update);
  if(favOnly)favOnly.addEventListener('change',update);
  if(unitBtn)unitBtn.addEventListener('click',function(){cmMode=!cmMode;applyUnit();update();});
  tbody.addEventListener('click',function(ev){
    var b=ev.target.closest('.db-fav'); if(!b)return;
    var k=b.getAttribute('data-fav'); if(!k)return;
    if(favs[k])delete favs[k]; else favs[k]=1;
    try{localStorage.setItem(FAV_KEY,JSON.stringify(favs));}catch(e){}
    paintFavs(); update();
  });
  paintFavs();
  var lastLang=document.documentElement.lang;
  new MutationObserver(function(){
    var l=document.documentElement.lang;
    if(l!==lastLang){lastLang=l;applyUnit();update();}
  }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
})();
