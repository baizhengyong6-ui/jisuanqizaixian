/* 结构力学 · 截面回转半径与长细比计算器（GB 50017-2017）
   复用 section-calc.js 暴露的 SecEngine（与微信小程序同源），保证 A/I/i 一致。 */
(function(){
  'use strict';
  var E = window.SecEngine;
  var root = document.getElementById('radiusCalc');
  if(!E || !root) return;

  var TYPES = E.TYPES, NAME_EN = E.NAME_EN, computeAll = E.computeAll, fmt = E.fmt, num = E.num;
  var isZh = function(){ return (document.documentElement.lang||'zh').indexOf('zh')===0; };
  var $ = function(s,c){ return (c||document).querySelector(s); };
  var $$ = function(s,c){ return Array.prototype.slice.call((c||document).querySelectorAll(s)); };
  var t = function(zh,en){ return isZh()?zh:en; };

  // GB 50017-2017 表 7.4.6 / 7.4.7 容许长细比
  var CATS = [
    {k:'col',   zh:'受压构件 · 柱、桁架杆件',      en:'Compression · column / truss member', lam:150},
    {k:'brace', zh:'受压构件 · 一般支撑压杆',      en:'Compression · general bracing',         lam:200},
    {k:'low',   zh:'受压构件 · 内力≤承载力50%',    en:'Compression · force ≤ 50% capacity',    lam:200},
    {k:'span',  zh:'受压构件 · ≥60m桁架弦杆/端压杆', en:'Compression · ≥60m truss chord/end',   lam:120},
    {k:'ttr',   zh:'受拉构件 · 桁架杆件（静力）',   en:'Tension · truss member (static)',       lam:350},
    {k:'tbr',   zh:'受拉构件 · 吊车梁以下柱间支撑', en:'Tension · column bracing',              lam:300},
    {k:'toth',  zh:'受拉构件 · 其他拉杆、支撑、系杆', en:'Tension · other tie / bracing / rod',  lam:400},
    {k:'tdyn',  zh:'受拉构件 · 直接承受动力荷载',   en:'Tension · directly under dynamic load',  lam:250}
  ];

  var curType = 'h';
  var order = ['h','ibeam','channel','angle','cshape','zshape','tube','rect','bar'];
  var PARAM_EN={
    h:{h:'Depth h',b:'Flange width b',tw:'Web thickness tw',tf:'Flange thickness tf'},
    ibeam:{h:'Depth h',b:'Leg width b',tw:'Web thickness d',tf:'Mean leg thickness t'},
    channel:{h:'Depth h',b:'Leg width b',tw:'Web thickness d',tf:'Mean leg thickness t'},
    angle:{b1:'Horizontal leg b1',b2:'Vertical leg b2',t:'Leg thickness t'},
    cshape:{h:'Web depth h',b:'Flange width b',c:'Lip length c',t:'Wall thickness t'},
    zshape:{h:'Web depth h',b:'Flange width b',c:'Lip length c',t:'Wall thickness t'},
    tube:{D:'Outside diameter D',t:'Wall thickness t'},
    rect:{B:'Width B',H:'Height H',t:'Wall thickness t'},
    bar:{d:'Diameter d'}
  };

  // 切换默认计算长度，仅在用户未手动改动过时生效
  var L0_DEF = {
    angle: ['1500', '1500'],   // 单角钢多用于桁架腹杆/支撑，节点间距常 1.5m 左右
    _: ['6000', '3000']
  };
  function l0Defaults(k){ return L0_DEF[k] || L0_DEF._; }
  function setL0IfDefault(prevKey, newKey){
    var ex=$('#rgL0x',root), ey=$('#rgL0y',root);
    var pd=l0Defaults(prevKey), nd=l0Defaults(newKey);
    if(String(parseFloat(ex.value))===String(parseFloat(pd[0])) && String(parseFloat(ey.value))===String(parseFloat(pd[1]))){
      ex.value=nd[0]; ey.value=nd[1];
    }
  }

  function buildTypeTabs(){
    var box = $('#rgTypeTabs',root);
    box.innerHTML = order.map(function(k){
      var nm = isZh()?TYPES[k].name:NAME_EN[k];
      return '<button type="button" data-k="'+k+'" class="'+(k===curType?'active':'')+'">'+nm+'</button>';
    }).join('');
    $$('button',box).forEach(function(b){
      b.onclick=function(){
        var prev=curType;
        curType=b.dataset.k;
        setL0IfDefault(prev,curType);
        $('#rgPreset',root).value=''; buildTypeTabs(); buildForm(); recalc();
      };
    });
  }

  function buildForm(){
    var T = TYPES[curType];
    var sel = $('#rgPreset',root);
    sel.innerHTML = '<option value="">— '+t('选择常用规格','Select standard size')+' —</option>'+
      T.presets.map(function(pr,i){ return '<option value="'+i+'">'+pr[0]+'</option>'; }).join('');
    sel.onchange = function(){
      var pr=T.presets[+sel.value]; if(!pr) return;
      T.params.forEach(function(pa,j){ var el=$('#rg_'+pa[0],root); if(el) el.value=pr[j+1]; });
      recalc();
    };
    var fields = $('#rgFields',root);
    fields.innerHTML = T.params.map(function(pa,idx){
      var en = (PARAM_EN[curType] && PARAM_EN[curType][pa[0]]) || pa[0];
      var lbl = isZh()?pa[1]:en;
      return '<div class="sc-field"><label data-zh="'+pa[1]+'" data-en="'+en+'">'+lbl+' (mm)</label>'+
        '<input id="rg_'+pa[0]+'" type="number" step="any" min="0" value="'+T.def[idx]+'" inputmode="decimal"></div>';
    }).join('');
    $$('input',fields).forEach(function(el){ el.addEventListener('input',recalc); });
    var cat = $('#rgCat',root);
    cat.innerHTML = CATS.map(function(c){
      return '<option value="'+c.k+'" data-lam="'+c.lam+'">'+t(c.zh,c.en)+'（[λ]='+c.lam+'）</option>';
    }).join('');
    cat.onchange = recalc;
    var rolledRow = $('#rgRolledRow',root);
    if(rolledRow) rolledRow.style.display = T.canWeld?'inline-flex':'none';
  }

  function readParams(){
    var T=TYPES[curType], p={};
    for(var i=0;i<T.params.length;i++){ var k=T.params[i][0], v=parseFloat($('#rg_'+k,root).value);
      if(!isFinite(v)||v<=0) return null; p[k]=v; }
    if(curType==='tube'&&p.t>=p.D/2) return null;
    if(curType==='rect'&&2*p.t>=Math.min(p.B,p.H)) return null;
    if((curType==='cshape'||curType==='zshape')&&(p.t>=Math.min(p.b,p.c)||2*p.t>=p.h)) return null;
    if(curType==='angle'&&p.t>=Math.min(p.b1,p.b2)) return null;
    if((curType==='h'||curType==='ibeam')&&(p.tw>=p.b||2*p.tf>=p.h)) return null;
    if(curType==='channel'&&(p.tw>=p.b||2*p.tf>=p.h)) return null;
    return p;
  }
  function row(label,val,unit,cls){
    return '<div class="sc-row'+(cls?' '+cls:'')+'"><span>'+label+'</span><b>'+val+(unit?'<small>'+unit+'</small>':'')+'</b></div>';
  }
  function recalc(){
    var err=$('#rgErr',root); err.style.display='none';
    var p=readParams();
    var l0x=parseFloat($('#rgL0x',root).value), l0y=parseFloat($('#rgL0y',root).value);
    var lamInput=parseFloat($('#rgLam',root).value);
    if(!p || !isFinite(l0x) || l0x<=0 || !isFinite(l0y) || l0y<=0){
      err.textContent=t('参数无效：截面尺寸与计算长度须为正数，且尺寸关系合理。',
        'Invalid parameters: section sizes and effective lengths must be positive and consistent.');
      err.style.display='block'; $('#rgResult',root).innerHTML=''; $('#rgSvg',root).innerHTML=''; return;
    }
    var rolledEl=$('#rgRolled',root), rolled=rolledEl?rolledEl.checked:true;
    var r=computeAll(curType,p,7850,rolled);
    var ix=r.ix/10, iy=r.iy/10;             // mm → cm
    var isAngle = curType==='angle';
    // 角钢 Ixy≠0：最小回转半径在主轴 v 上（GB/T 706 表中的 i_min = i_v），不能用 min(ix,iy)
    var iu=r.iu/10, iv=r.iv/10, imin=iv;
    var lamx=l0x/r.ix, lamy=l0y/r.iy;
    var lamv = isAngle ? Math.max(l0x,l0y)/r.iv : 0;   // 单角钢绕最小主轴失稳，按最不利方向计
    var lammax=Math.max(lamx,lamy,lamv);
    var catSel=$('#rgCat',root);
    var opt=catSel.options[catSel.selectedIndex];
    var lamAllow = isFinite(lamInput)&&lamInput>0 ? lamInput : (opt?+opt.getAttribute('data-lam'):150);
    var ok = lammax <= lamAllow;
    var l0max = lamAllow * r.iv;             // 满足限值的最大计算长度（mm），沿最小回转半径方向

    var h='';
    h+='<div class="sc-gtitle">'+t('截面几何特性','Section properties')+'</div>';
    h+=row(t('截面面积 A','Area A'),fmt(r.A/100),'cm²');
    h+=row(t('惯性矩 Ix','Moment Ix'),fmt(r.Ix/1e4),'cm⁴');
    h+=row(t('惯性矩 Iy','Moment Iy'),fmt(r.Iy/1e4),'cm⁴');
    h+='<div class="sc-gtitle">'+t('回转半径 i = √(I/A)','Radius of gyration i = √(I/A)')+'</div>';
    h+=row(t('回转半径 ix','Radius ix'),fmt(ix),'cm','rg-hl');
    h+=row(t('回转半径 iy','Radius iy'),fmt(iy),'cm','rg-hl');
    if(isAngle){
      h+=row(t('回转半径 iu（主轴 u）','Radius iu (major u)'),fmt(iu),'cm');
      h+=row(t('最小回转半径 iv（主轴 v）','Min radius iv (minor v)'),fmt(iv),'cm','rg-hl');
    }else{
      h+=row(t('最小回转半径 imin','Minimum radius imin'),fmt(imin),'cm');
    }
    h+='<div class="sc-gtitle">'+t('长细比 λ = l₀ / i（GB 50017-2017）','Slenderness λ = l₀ / i (GB 50017-2017)')+'</div>';
    h+=row(t('长细比 λx','Slenderness λx'),fmt(lamx),'');
    h+=row(t('长细比 λy','Slenderness λy'),fmt(lamy),'');
    if(isAngle) h+=row(t('长细比 λv（绕主轴 v）','Slenderness λv (minor v)'),fmt(lamv),'');
    h+=row(t('最大长细比 λmax','Max slenderness λmax'),fmt(lammax),'','rg-hl');
    h+=row(t('容许长细比 [λ]','Allowable [λ]'),fmt(lamAllow),'');
    h+=row(t('允许的最大计算长度 l₀,max','Max effective length l₀,max'),fmt(l0max),'mm');
    h+='<div class="rg-verdict '+(ok?'ok':'bad')+'">'+(ok
        ? t('✓ 满足：λmax ≤ [λ]，长细比符合 GB 50017-2017 限值要求。','✓ OK: λmax ≤ [λ], slenderness meets GB 50017-2017 limit.')
        : t('✗ 超限提示：λmax='+fmt(lammax)+' > [λ]='+fmt(lamAllow)+'，长细比验算未通过（这是验算结论，不是程序错误）。'+
            '若保持截面，计算长度须 ≤ '+fmt(l0max)+' mm；或增大截面。',
            '✗ Over limit: λmax='+fmt(lammax)+' > [λ]='+fmt(lamAllow)+' — slenderness check not satisfied (a check result, not a program error). '+
            'Keep section and reduce effective length to ≤ '+fmt(l0max)+' mm, or enlarge the section.'))+'</div>';
    $('#rgResult',root).innerHTML=h;

    // 截面简图（复用引擎绘图数据，配色与型钢计算器一致）
    drawMini(r);
    window.__rgSummary = (isZh()?TYPES[curType].name:NAME_EN[curType])+' · '+
      t('回转半径','Radius of gyration')+'\n'+
      'A='+fmt(r.A/100)+' cm², ix='+fmt(ix)+' cm, iy='+fmt(iy)+' cm, imin='+fmt(imin)+' cm'+
      (isAngle?'（iu='+fmt(iu)+' cm, iv='+fmt(iv)+' cm）':'')+'\n'+
      'Ix='+fmt(r.Ix/1e4)+' cm⁴, Iy='+fmt(r.Iy/1e4)+' cm⁴\n'+
      'l0x='+num(l0x)+' mm, l0y='+num(l0y)+' mm\n'+
      'λx='+fmt(lamx)+', λy='+fmt(lamy)+(isAngle?', λv='+fmt(lamv):'')+', λmax='+fmt(lammax)+', [λ]='+fmt(lamAllow)+'\n'+
      'l0,max='+fmt(l0max)+' mm\n'+
      (ok?t('结论：满足规范限值','Verdict: meets limit'):t('结论：超过规范限值','Verdict: exceeds limit'));
  }

  function drawMini(r){
    var svg=$('#rgSvg',root), W=520,H=380;
    var bw=r.draw.bbox[0],bh=r.draw.bbox[1];
    var mL=22,mR=112,mT=46,mB=74;
    var s=Math.min((W-mL-mR)/bw,(H-mT-mB)/bh);
    var ox=mL+(W-mL-mR-bw*s)/2, oy=mT+(H-mT-mB-bh*s)/2;
    var X=function(x){return ox+x*s;}, Y=function(y){return oy+(bh-y)*s;};
    var steel='rgba(111,157,255,.28)', stroke='#7aa2ff', inner='';
    if(r.draw.kind==='tube'){
      var c=[X(bw/2),Y(bh/2)],r1=bw/2*s,r2=r1-r.draw.t*s;
      inner='<circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+r1+'" fill="'+steel+'" stroke="'+stroke+'" stroke-width="1.6"/>'+
            '<circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+r2+'" fill="rgba(11,16,27,.55)" stroke="'+stroke+'" stroke-width="1.6"/>';
    } else if(r.draw.kind==='circle'){
      inner='<circle cx="'+X(bw/2)+'" cy="'+Y(bh/2)+'" r="'+bw/2*s+'" fill="'+steel+'" stroke="'+stroke+'" stroke-width="1.6"/>';
    } else {
      var d=r.draw.loops.map(function(L){return 'M'+L.pts.map(function(pt){return X(pt[0]).toFixed(1)+','+Y(pt[1]).toFixed(1);}).join('L')+'Z';}).join(' ');
      inner='<path d="'+d+'" fill="'+steel+'" fill-rule="evenodd" stroke="'+stroke+'" stroke-width="1.6" stroke-linejoin="round"/>';
    }
    var ax1=Y(r.cy0),ax2=X(r.cx0);
    inner+='<line x1="'+(X(0)-8)+'" y1="'+ax1+'" x2="'+(X(bw)+8)+'" y2="'+ax1+'" stroke="#f87171" stroke-width="1" stroke-dasharray="5,4"/>'+
           '<line x1="'+ax2+'" y1="'+(Y(0)+8)+'" x2="'+ax2+'" y2="'+(Y(bh)-8)+'" stroke="#34d399" stroke-width="1" stroke-dasharray="5,4"/>'+
           '<text x="'+(X(bw)+11)+'" y="'+(ax1+4)+'" font-size="15" fill="#f87171" font-style="italic">x</text>'+
           '<text x="'+(ax2+6)+'" y="'+(Y(0)-4)+'" font-size="15" fill="#34d399" font-style="italic">y</text>';
    inner+='<text x="'+mL+'" y="'+(H-18)+'" font-size="12" fill="#64748b">'+t('虚线为形心轴 · ix 绕 y 轴，iy 绕 x 轴','Dashed = centroidal axes · ix about y, iy about x')+'</text>';
    svg.setAttribute('viewBox','0 0 '+W+' '+H);
    svg.innerHTML=inner;
  }

  function applyLangUI(){
    $$('[data-zh][data-en]',root).forEach(function(el){ el.textContent=isZh()?el.getAttribute('data-zh'):el.getAttribute('data-en'); });
    buildTypeTabs(); buildForm(); recalc();
  }
  window.radiusCalcRelang=applyLangUI;

  // 绑定固定控件
  ['#rgL0x','#rgL0y','#rgLam'].forEach(function(sel){ var el=$(sel,root); if(el) el.addEventListener('input',recalc); });
  var rb=$('#rgRolled',root); if(rb) rb.addEventListener('change',recalc);
  var cp=$('#rgCopy',root); if(cp) cp.onclick=function(){
    if(!window.__rgSummary) return;
    (navigator.clipboard?navigator.clipboard.writeText(window.__rgSummary):Promise.reject())
      .then(function(){ cp.textContent=t('已复制 ✓','Copied ✓'); setTimeout(function(){ cp.textContent=t('复制结果','Copy results'); },1200); }).catch(function(){});
  };

  buildTypeTabs(); buildForm(); recalc();
  var mo=new MutationObserver(function(){ var l=document.documentElement.lang; if(l!==window.__rgLastLang){window.__rgLastLang=l;applyLangUI();}});
  mo.observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  window.__rgLastLang=document.documentElement.lang;
})();
