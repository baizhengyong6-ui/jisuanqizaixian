/* 国标型材大数据库：分类/关键词检索、收藏、单位切换、CSV 导出、分页渲染 */
(function(){
  var DB=window.STEEL_DB;
  var root=document.getElementById('steelDb');
  if(!DB||!root)return;
  var catEl=document.getElementById('dbCat'), qEl=document.getElementById('dbSearch'),
      head=document.getElementById('dbHead'), body=document.getElementById('dbBody'), cnt=document.getElementById('dbCount'),
      favOnly=document.getElementById('dbFavOnly'), unitBtn=document.getElementById('dbUnit'),
      massSel=document.getElementById('dbMass'), moreBtn=document.getElementById('dbMore'),
      csvBtn=document.getElementById('dbCsv'), printBtn=document.getElementById('dbPrint');
  var FAV_KEY='engcalc_steel_favs_v1';
  var favs={};
  try{ favs=JSON.parse(localStorage.getItem(FAV_KEY)||'{}'); }catch(e){ favs={}; }
  var cm=false, shown=160, current=[];
  var zh=function(){return (document.documentElement.lang||'zh-CN').indexOf('zh')===0;};
  var t=function(z,e){return zh()?z:e;};
  var esc=function(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');};
  var catName={}; DB.cats.forEach(function(c){catName[c.k]=c;});
  var favKey=function(r){return r[0]+'|'+r[1]+'|'+r[2];};
  function dimText(s){
    return cm?s.replace(/(\d+(?:\.\d+)?)/g,function(m){return (parseFloat(m)/10).toFixed(2).replace(/\.?0+$/,'');}):s;
  }
  function weightVal(r){
    var g=parseFloat(r[5]); if(!isFinite(g))return '';
    var u=massSel?massSel.value:'kg';
    if(u==='t')return (g/1000).toFixed(3);
    if(u==='12m')return (g*12).toFixed(1);
    return r[5];
  }
  function headHTML(){
    var g=function(z,e,span){return '<th colspan="'+span+'" data-zh="'+z+'" data-en="'+e+'">'+t(z,e)+'</th>';};
    var s=function(z,e){return '<th rowspan="2" data-zh="'+z+'" data-en="'+e+'">'+t(z,e)+'</th>';};
    var r1=s('型号','Model')+g('规格尺寸','Dimensions',1)+s('执行标准','Standard')+
      g('截面几何特性（cm² / cm⁴ / cm）','Section properties (cm² / cm⁴ / cm)',8)+
      s('单位重量','Unit weight')+s('外表面积 m²/m','Surface m²/m')+s('来源','Source')+s('收藏','Fav');
    var p=['规格尺寸','A 截面面积','Ix','Iy','ix','iy','Wx','Wy','Cx/Cy'];
    var pe=['Dimensions','A Area','Ix','Iy','ix','iy','Wx','Wy','Cx/Cy'];
    var r2=p.map(function(x,i){return '<th data-zh="'+x+'" data-en="'+pe[i]+'">'+t(x,pe[i])+'</th>';}).join('');
    return '<thead><tr class="grp">'+r1+'</tr><tr>'+r2+'</tr></thead>';
  }
  function rowHTML(r){
    var c=catName[r[0]], key=favKey(r), fav=!!favs[key];
    var cxcy=(r[13]||'')+(r[14]?(' / '+r[14]):'');
    var unitLbl=massSel?(massSel.value==='t'?'t/m':(massSel.value==='12m'?'kg/12m':r[6])):r[6];
    return '<tr'+(fav?' class="is-fav"':'')+' data-key="'+esc(key)+'">'+
      '<td class="db-model">'+esc(r[1])+'</td>'+
      '<td class="db-dim">'+esc(dimText(r[2]))+'</td>'+
      '<td class="db-std">'+esc(r[3])+'</td>'+
      '<td>'+esc(r[4])+'</td><td>'+esc(r[7])+'</td><td>'+esc(r[8])+'</td>'+
      '<td>'+esc(r[9])+'</td><td>'+esc(r[10])+'</td><td>'+esc(r[11])+'</td><td>'+esc(r[12])+'</td>'+
      '<td>'+esc(cxcy)+'</td>'+
      '<td class="db-g"><b>'+esc(weightVal(r))+'</b> <small>'+esc(unitLbl)+'</small></td>'+
      '<td>'+esc(r[15])+'</td>'+
      '<td>'+esc(r[16]===0?t('标准表','Standard table'):t('理论计算','Calculated'))+'</td>'+
      '<td><button type="button" class="db-fav" aria-label="favorite" title="'+t('收藏','Favorite')+'">'+(fav?'★':'☆')+'</button></td>'+
      '</tr>';
  }
  function apply(){
    var q=(qEl.value||'').trim().toLowerCase(), ck=catEl.value, fo=favOnly&&favOnly.checked;
    current=DB.rows.filter(function(r){
      if(ck&&r[0]!==ck)return false;
      if(fo&&!favs[favKey(r)])return false;
      if(q){
        var hay=(r[1]+' '+r[2]+' '+r[3]+' '+(catName[r[0]]?catName[r[0]].zh:'')+' '+(catName[r[0]]?catName[r[0]].en:'')).toLowerCase();
        if(hay.indexOf(q)<0)return false;
      }
      return true;
    });
    shown=160;
    render();
  }
  function render(){
    body.innerHTML=current.slice(0,shown).map(rowHTML).join('');
    if(cnt)cnt.textContent=t('显示 '+Math.min(shown,current.length)+' / '+current.length+' 行（全库 '+DB.rows.length+' 行）',
                             'Showing '+Math.min(shown,current.length)+' / '+current.length+' rows (total '+DB.rows.length+')');
    if(moreBtn)moreBtn.style.display=(current.length>shown)?'inline-flex':'none';
    body.querySelectorAll('.db-fav').forEach(function(b){
      b.onclick=function(){
        var tr=b.closest('tr'), k=tr.getAttribute('data-key');
        if(favs[k]){delete favs[k];b.textContent='☆';tr.classList.remove('is-fav');}
        else{favs[k]=1;b.textContent='★';tr.classList.add('is-fav');}
        try{localStorage.setItem(FAV_KEY,JSON.stringify(favs));}catch(e){}
        if(favOnly&&favOnly.checked)apply();
      };
    });
  }
  // 初始化分类下拉
  var opts='<option value="">'+t('全部 25 类','All 25 categories')+'</option>'+
    DB.cats.map(function(c){return '<option value="'+c.k+'">'+t(c.zh+'（'+c.n+'）',c.en+' ('+c.n+')')+'</option>';}).join('');
  catEl.innerHTML=opts;
  catEl.addEventListener('change',apply);
  qEl.addEventListener('input',apply);
  if(favOnly)favOnly.addEventListener('change',apply);
  if(unitBtn)unitBtn.addEventListener('click',function(){
    cm=!cm;
    unitBtn.textContent=cm?t('单位：cm / kg','Units: cm / kg'):t('单位：mm / kg','Units: mm / kg');
    render();
  });
  if(massSel)massSel.addEventListener('change',render);
  if(moreBtn)moreBtn.addEventListener('click',function(){shown+=200;render();});
  if(csvBtn)csvBtn.addEventListener('click',function(){
    var rows=[['Model','Dimensions','Standard','A(cm2)','Unit weight','Ix','Iy','ix','iy','Wx','Wy','Cx/Cy','Surface']];
    current.forEach(function(r){rows.push([r[1],r[2],r[3],r[4],r[5]+r[6],r[7],r[8],r[9],r[10],r[11],r[12],(r[13]||'')+'/'+(r[14]||''),r[15]]);});
    var csv='\ufeff'+rows.map(function(a){return a.map(function(v){return '"'+String(v).replace(/"/g,'""')+'"';}).join(',');}).join('\r\n');
    var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
    a.download='steel-database.csv';a.click();setTimeout(function(){URL.revokeObjectURL(a.href);},1000);
  });
  if(printBtn)printBtn.addEventListener('click',function(){window.print();});
  head.innerHTML=headHTML();
  apply();
  // 语言切换后刷新动态表头/计数
  var lastLang=document.documentElement.lang;
  new MutationObserver(function(){
    var l=document.documentElement.lang;
    if(l!==lastLang){lastLang=l;
      head.innerHTML=headHTML();
      catEl.innerHTML='<option value="">'+t('全部 25 类','All 25 categories')+'</option>'+
        DB.cats.map(function(c){return '<option value="'+c.k+'">'+t(c.zh+'（'+c.n+'）',c.en+' ('+c.n+')')+'</option>';}).join('');
      catEl.value=catEl.value||'';
      if(unitBtn)unitBtn.textContent=cm?t('单位：cm / kg','Units: cm / kg'):t('单位：mm / kg','Units: mm / kg');
      render();
    }
  }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
})();
