/* 钢材理论重量速查：规格 + 长度/根数 → 单重、总重、吨数、单位换算 */
(function(){
  var D=window.WEIGHT_LOOKUP, root=document.getElementById('weightLookup');
  if(!D||!root)return;
  var catEl=document.getElementById('wlCat'), specEl=document.getElementById('wlSpec'),
      lenEl=document.getElementById('wlLen'), qtyEl=document.getElementById('wlQty'),
      rhoEl=document.getElementById('wlRho'), out=document.getElementById('wlResult'),
      copyBtn=document.getElementById('wlCopy');
  var zh=function(){return (document.documentElement.lang||'zh-CN').indexOf('zh')===0;};
  var t=function(z,e){return zh()?z:e;};
  var esc=function(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');};
  var catName={}; D.cats.forEach(function(c){catName[c.k]=c;});
  var lastSummary='';
  function fillSpecs(keep){
    var list=D.rows.filter(function(r){return r[0]===catEl.value;});
    specEl.innerHTML=list.map(function(r,i){return '<option value="'+i+'">'+esc(r[1])+' — '+esc(r[2])+'（'+r[5]+' kg/m）</option>';}).join('');
    if(keep&&list[keep])specEl.value=String(keep);
    calc();
  }
  function fmt(v,d){
    if(!isFinite(v))return '—';
    return v.toLocaleString(zh()?'zh-CN':'en-US',{maximumFractionDigits:d,minimumFractionDigits:0});
  }
  function calc(){
    var list=D.rows.filter(function(r){return r[0]===catEl.value;});
    var r=list[+specEl.value]||list[0]; if(!r)return;
    var L=parseFloat(lenEl.value)||0, n=parseFloat(qtyEl.value)||1, rho=parseFloat(rhoEl.value)||7850;
    var g=parseFloat(r[5])*rho/7850; // kg/m，密度可按实际牌号微调
    var total=g*L*n, ton=total/1000;
    var std=catName[r[0]]?catName[r[0]].std:r[3];
    var rows=[
      [t('规格型号','Model'),r[1]],
      [t('公称尺寸 (mm)','Nominal size (mm)'),r[2]],
      [t('执行标准','Standard'),std],
      [t('理论单重','Theoretical unit weight'),fmt(g,3)+' kg/m'],
      [t('总长度','Total length'),fmt(L*n,3)+' m'],
      [t('总重量','Total weight'),fmt(total,2)+' kg'],
      [t('折合吨数','Tonnes'),fmt(ton,4)+' t'],
      [t('折合市斤','Jin (0.5 kg)'),fmt(total*2,2)+' 市斤'],
      [t('折合磅','Pounds (lb)'),fmt(total*2.20462,2)+' lb']
    ];
    out.innerHTML=rows.map(function(x){return '<div class="sc-row"><span>'+esc(x[0])+'</span><b>'+esc(x[1])+'</b></div>';}).join('');
    lastSummary=(zh()?'钢材重量速查':'Steel weight lookup')+' | '+r[1]+' ('+r[2]+') | '+std+'\n'+
      'g = '+fmt(g,3)+' kg/m, L = '+fmt(L*n,3)+' m\n'+
      'Total = '+fmt(total,2)+' kg = '+fmt(ton,4)+' t';
  }
  catEl.innerHTML=D.cats.map(function(c){return '<option value="'+c.k+'">'+t(c.zh,c.en)+'</option>';}).join('');
  catEl.addEventListener('change',function(){fillSpecs(0);});
  specEl.addEventListener('change',calc);
  [lenEl,qtyEl,rhoEl].forEach(function(el){if(el)el.addEventListener('input',calc);});
  if(copyBtn)copyBtn.addEventListener('click',function(){
    (navigator.clipboard?navigator.clipboard.writeText(lastSummary):Promise.reject())
      .then(function(){copyBtn.textContent=t('已复制 ✓','Copied ✓');setTimeout(function(){copyBtn.textContent=t('复制结果','Copy results');},1200);})
      .catch(function(){});
  });
  fillSpecs(0);
  var lastLang=document.documentElement.lang;
  new MutationObserver(function(){
    var l=document.documentElement.lang;
    if(l!==lastLang){lastLang=l;
      var ck=catEl.value, si=specEl.value;
      catEl.innerHTML=D.cats.map(function(c){return '<option value="'+c.k+'">'+t(c.zh,c.en)+'</option>';}).join('');
      catEl.value=ck; fillSpecs(+si||0);
    }
  }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
})();
