"use strict";
/* ================= 引擎：与微信小程序版 utils/sections.js 同源 ================= */
const H_PRESETS=[["HW100×100×6×8",100,100,6,8],["HW125×125×6.5×9",125,125,6.5,9],["HW150×150×7×10",150,150,7,10],["HW175×175×7.5×11",175,175,7.5,11],["HW200×200×8×12",200,200,8,12],["HW250×250×9×14",250,250,9,14],["HW300×300×10×15",300,300,10,15],["HW350×350×12×19",350,350,12,19],["HW400×400×13×21",400,400,13,21],["HM150×100×6×9",150,100,6,9],["HM200×150×6×9",200,150,6,9],["HM250×175×7×11",250,175,7,11],["HM300×200×8×12",300,200,8,12],["HM350×250×9×14",350,250,9,14],["HM400×300×10×16",400,300,10,16],["HM450×300×11×18",450,300,11,18],["HM600×300×12×20",600,300,12,20],["HN150×75×5×7",150,75,5,7],["HN175×90×5×8",175,90,5,8],["HN200×100×5.5×8",200,100,5.5,8],["HN250×125×6×9",250,125,6,9],["HN300×150×6.5×9",300,150,6.5,9],["HN350×175×7×11",350,175,7,11],["HN400×150×8×13",400,150,8,13],["HN400×200×8×13",400,200,8,13],["HN450×200×9×14",450,200,9,14],["HN500×200×10×16",500,200,10,16],["HN600×200×11×17",600,200,11,17],["HN700×300×13×24",700,300,13,24],["HN800×300×14×26",800,300,14,26]];
const I_PRESETS=[["I10",100,68,4.5,7.6],["I12.6",126,74,5,8.4],["I14",140,80,5.5,9.1],["I16",160,88,6,9.9],["I18",180,94,6.5,10.7],["I20a",200,100,7,11.4],["I20b",200,102,9,11.4],["I22a",220,110,7.5,12.3],["I24a",240,116,8,13],["I25a",250,116,8,13],["I25b",250,118,10,13],["I28a",280,122,8.5,13.7],["I32a",320,130,9.5,15],["I36a",360,136,10,15.8],["I40a",400,142,10.5,16.5],["I45a",450,150,11.5,18],["I50a",500,158,12,20]];
const CH_PRESETS=[["[10",100,48,5.3,8.5],["[12.6",126,53,5.5,9],["[14a",140,58,6,9.5],["[16a",160,63,6.5,10],["[18a",180,68,7,10.5],["[20a",200,73,7,11],["[22a",220,77,7,11.5],["[25a",250,78,7,12],["[25b",250,80,9,12],["[28a",280,82,7.5,12.5],["[32a",320,88,8,14],["[36a",360,96,9,16],["[40a",400,100,10.5,18]];
const A_PRESETS=[["∠40×4",40,40,4],["∠45×5",45,45,5],["∠50×5",50,50,5],["∠56×5",56,56,5],["∠63×6",63,63,6],["∠70×7",70,70,7],["∠75×8",75,75,8],["∠80×8",80,80,8],["∠90×8",90,90,8],["∠100×10",100,100,10],["∠110×10",110,110,10],["∠125×12",125,125,12],["∠140×14",140,140,14],["∠160×16",160,160,16],["∠100×63×8",100,63,8],["∠125×80×8",125,80,8],["∠140×90×10",140,90,10],["∠160×100×10",160,100,10],["∠180×110×12",180,110,12],["∠200×125×12",200,125,12]];
const C_PRESETS=[["C140×50×20×2.0",140,50,20,2.0],["C160×60×20×2.0",160,60,20,2.0],["C160×60×20×2.5",160,60,20,2.5],["C180×60×20×2.5",180,60,20,2.5],["C180×70×20×2.5",180,70,20,2.5],["C200×60×20×2.5",200,60,20,2.5],["C200×70×20×2.5",200,70,20,2.5],["C220×75×20×2.5",220,75,20,2.5],["C250×75×20×2.5",250,75,20,2.5],["C250×80×20×3.0",250,80,20,3.0]];
const Z_PRESETS=[["Z160×60×20×2.0",160,60,20,2.0],["Z180×70×20×2.5",180,70,20,2.5],["Z200×70×20×2.5",200,70,20,2.5],["Z220×75×20×2.5",220,75,20,2.5],["Z250×80×20×3.0",250,80,20,3.0]];
const T_PRESETS=[["φ48×3.5（脚手架）",48,3.5],["φ60×3.5",60,3.5],["φ76×4",76,4],["φ89×4",89,4],["φ108×4",108,4],["φ114×4",114,4],["φ133×4",133,4],["φ159×6",159,6],["φ168×6",168,6],["φ219×6",219,6],["φ219×8",219,8],["φ273×8",273,8],["φ325×8",325,8],["φ377×10",377,10],["φ426×10",426,10]];
const B_PRESETS=[["φ12",12],["φ16",16],["φ20",20],["φ25",25],["φ28",28],["φ32",32],["φ40",40],["φ50",50],["φ60",60],["φ75",75],["φ90",90],["φ100",100]];
const R_PRESETS=[["□50×30×3",50,30,3],["□60×40×3",60,40,3],["□80×40×4",80,40,4],["□80×60×4",80,60,4],["□100×50×4",100,50,4],["□100×60×5",100,60,5],["□120×60×4",120,60,4],["□120×80×4",120,80,4],["□150×100×5",150,100,5],["□160×80×5",160,80,5],["□200×100×6",200,100,6],["□200×100×8",200,100,8],["□100×100×4",100,100,4],["□150×150×6",150,150,6],["□200×200×8",200,200,8],["□250×150×8",250,150,8],["□300×200×10",300,200,10]];
const TYPES={
  h:{name:"H型钢",params:[["h","截面高度 h"],["b","翼缘宽度 b"],["tw","腹板厚度 tw"],["tf","翼缘厚度 tf"]],presets:H_PRESETS,def:[300,150,6.5,9],canWeld:true},
  ibeam:{name:"工字钢",params:[["h","截面高度 h"],["b","翼缘宽度 b"],["tw","腹板厚度 d"],["tf","翼缘平均厚度 t"]],presets:I_PRESETS,def:[200,100,7,11.4]},
  channel:{name:"槽钢",params:[["h","截面高度 h"],["b","翼缘宽度 b"],["tw","腹板厚度 t"],["tf","翼缘平均厚度 tf"]],presets:CH_PRESETS,def:[200,73,7,11]},
  angle:{name:"角钢",params:[["b1","肢1宽度 b1（水平肢）"],["b2","肢2宽度 b2（竖直肢）"],["t","肢厚 t"]],presets:A_PRESETS,def:[100,63,8]},
  cshape:{name:"C型钢",params:[["h","截面高度 h（腹板）"],["b","翼缘宽度 b"],["c","卷边长度 c"],["t","壁厚 t"]],presets:C_PRESETS,def:[200,70,20,2.5]},
  zshape:{name:"Z型钢",params:[["h","截面高度 h（腹板）"],["b","单侧翼缘宽度 b"],["c","卷边长度 c"],["t","壁厚 t"]],presets:Z_PRESETS,def:[200,70,20,2.5]},
  tube:{name:"圆管",params:[["D","外径 D"],["t","壁厚 t"]],presets:T_PRESETS,def:[159,6]},
  bar:{name:"圆钢",params:[["d","直径 d"]],presets:B_PRESETS,def:[25]},
  rect:{name:"矩形管",params:[["B","宽度 B"],["H","高度 H"],["t","壁厚 t"]],presets:R_PRESETS,def:[100,50,4]}
};
const TAB_ORDER=["h","ibeam","channel","angle","cshape","zshape","tube","rect","bar"];

function loopRaw(pts){
  const n=pts.length;let A=0,Qx=0,Qy=0,Ixo=0,Iyo=0,Ixyo=0,P=0;
  for(let i=0;i<n;i++){const p1=pts[i],p2=pts[(i+1)%n];
    const C=p1[0]*p2[1]-p2[0]*p1[1];
    A+=C;Qx+=(p1[1]+p2[1])*C;Qy+=(p1[0]+p2[0])*C;
    Ixo+=(p1[1]*p1[1]+p1[1]*p2[1]+p2[1]*p2[1])*C;
    Iyo+=(p1[0]*p1[0]+p1[0]*p2[0]+p2[0]*p2[0])*C;
    Ixyo+=(p1[0]*p2[1]+2*p1[0]*p1[1]+2*p2[0]*p2[1]+p2[0]*p1[1])*C;
    P+=Math.hypot(p2[0]-p1[0],p2[1]-p1[1]);}
  A/=2;Qx/=6;Qy/=6;Ixo/=12;Iyo/=12;Ixyo/=24;
  const cx=Qy/A,cy=Qx/A;
  return {A:Math.abs(A),cx,cy,P,Ixc:Math.abs(Ixo-A*cy*cy),Iyc:Math.abs(Iyo-A*cx*cx),Ixyc:Ixyo-A*cx*cy};
}
function ccw(pts){let A=0;const n=pts.length;
  for(let i=0;i<n;i++){const p1=pts[i],p2=pts[(i+1)%n];A+=p1[0]*p2[1]-p2[0]*p1[1];}
  return A<0?pts.slice().reverse():pts;}
function autoRadii(pts,rIn,rOut){
  let A2=0;const n=pts.length;
  for(let i=0;i<n;i++){const p1=pts[i],p2=pts[(i+1)%n];A2+=p1[0]*p2[1]-p2[0]*p1[1];}
  const s=A2>0?1:-1;
  return pts.map((V,i)=>{
    const P=pts[(i-1+n)%n],Nx=pts[(i+1)%n];
    const cr=(V[0]-P[0])*(Nx[1]-V[1])-(V[1]-P[1])*(Nx[0]-V[0]);
    return (cr*s<0)?rIn:rOut;});
}
function filletPts(pts,radii,seg){
  seg=seg||8;
  if(radii.every(r=>!r))return pts;
  const out=[];const n=pts.length;
  for(let i=0;i<n;i++){
    const V=pts[i],P=pts[(i-1+n)%n],Nx=pts[(i+1)%n],R=radii[i];
    const ax=P[0]-V[0],ay=P[1]-V[1],bx=Nx[0]-V[0],by=Nx[1]-V[1];
    const la=Math.hypot(ax,ay),lb=Math.hypot(bx,by);
    if(!R||la<1e-9||lb<1e-9){out.push(V);continue;}
    const cosT=(ax*bx+ay*by)/(la*lb);
    const th=Math.acos(Math.min(1,Math.max(-1,cosT)));
    if(th<0.05||th>Math.PI-0.05){out.push(V);continue;}
    const t=Math.min(R/Math.tan(th/2),0.48*la,0.48*lb);
    const T1=[V[0]+ax/la*t,V[1]+ay/la*t],T2=[V[0]+bx/lb*t,V[1]+by/lb*t];
    const k=4/3*Math.tan((Math.PI-th)/4);
    const C1=[T1[0]+k*(V[0]-T1[0]),T1[1]+k*(V[1]-T1[1])],C2=[T2[0]+k*(V[0]-T2[0]),T2[1]+k*(V[1]-T2[1])];
    out.push(T1);
    for(let s2=1;s2<seg;s2++){const u=s2/seg,w0=(1-u)**3,w1=3*(1-u)**2*u,w2=3*(1-u)*u*u,w3=u*u*u;
      out.push([w0*T1[0]+w1*C1[0]+w2*C2[0]+w3*T2[0],w0*T1[1]+w1*C1[1]+w2*C2[1]+w3*T2[1]]);}
    out.push(T2);
  }
  return out;
}
function loopsProps(loops){
  let A=0,Qx=0,Qy=0,Ixo=0,Iyo=0,Ixyo=0,P=0;
  for(const L of loops){const pr=loopRaw(L.pts),s=L.hole?-1:1;
    A+=s*pr.A;Qx+=s*pr.A*pr.cy;Qy+=s*pr.A*pr.cx;
    Ixo+=s*(pr.Ixc+pr.A*pr.cy*pr.cy);
    Iyo+=s*(pr.Iyc+pr.A*pr.cx*pr.cx);
    Ixyo+=s*(pr.Ixyc+pr.A*pr.cx*pr.cy);
    if(!L.hole)P+=pr.P;}
  const cx=Qy/A,cy=Qx/A;
  return {A:Math.abs(A),cx,cy,P,Ix:Math.abs(Ixo-A*cy*cy),Iy:Math.abs(Iyo-A*cx*cx),Ixy:Ixyo-A*cx*cy};
}
function clipHalf(pts,f){
  const out=[];const n=pts.length;
  for(let i=0;i<n;i++){const a=pts[i],b=pts[(i+1)%n],da=f(a),db=f(b);
    if(da>=0)out.push(a);
    if((da>=0)!==(db>=0)){const t=da/(da-db);out.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);}}
  return out;
}
function firstMoment(pts,axis){
  let Q=0,A=0;const n=pts.length;
  for(let i=0;i<n;i++){const p1=pts[i],p2=pts[(i+1)%n];
    const C=p1[0]*p2[1]-p2[0]*p1[1];A+=C/2;
    Q+=(axis==='y'?(p1[1]+p2[1]):(p1[0]+p2[0]))*C/6;}
  return {Q,A};
}
function halfStaticMoment(loops,cx,cy,axis){
  const f1=axis==='y'?(p=>p[1]-cy):(p=>p[0]-cx);
  const f2=axis==='y'?(p=>cy-p[1]):(p=>cx-p[0]);
  let best=0;
  for(const f of [f1,f2]){let Q=0,empty=true;
    for(const L of loops){const reg=clipHalf(L.pts,f);
      if(reg.length<3)continue;empty=false;
      const r=firstMoment(reg,axis);
      Q+=(L.hole?-1:1)*(r.Q-Math.abs(r.A)*(axis==='y'?cy:cx));}
    if(!empty)best=Math.max(best,Math.abs(Q));}
  return best;
}
function shapeLoops(type,p,rolled){
  if(type==='h'||type==='ibeam'){
    const h=p.h,b=p.b,tw=p.tw,tf=p.tf;
    const x1=(b-tw)/2,x2=(b+tw)/2;
    const pts=[[0,h],[b,h],[b,h-tf],[x2,h-tf],[x2,tf],[b,tf],[b,0],[0,0],[0,tf],[x1,tf],[x1,h-tf],[0,h-tf]];
    const fillet=type==='h'?!!rolled:true;
    const radii=fillet?autoRadii(pts,1.4*tf,tf/2):pts.map(()=>0);
    return [{pts,radii,hole:false}];
  }
  if(type==='channel'){
    const h=p.h,b=p.b,tw=p.tw,tf=p.tf;
    const pts=[[0,0],[0,h],[b,h],[b,h-tf],[tw,h-tf],[tw,tf],[b,tf],[b,0]];
    return [{pts,radii:autoRadii(pts,1.1*tf,tf/2),hole:false}];
  }
  if(type==='angle'){
    const b1=p.b1,b2=p.b2,t=p.t;
    const pts=[[0,0],[b1,0],[b1,t],[t,t],[t,b2],[0,b2]];
    return [{pts,radii:autoRadii(pts,1.2*t,t/2),hole:false}];
  }
  if(type==='cshape'||type==='zshape'){
    const h=p.h,b=p.b,c=p.c,t=p.t;let pts;
    if(type==='cshape'){
      pts=[[0,0],[0,h],[b,h],[b,h-c],[b-t,h-c],[b-t,h-t],[t,h-t],[t,t],[b-t,t],[b-t,c],[b,c],[b,0]];
    }else{
      pts=[[t,h],[t,t],[b-t,t],[b-t,c],[b,c],[b,0],[0,0],[0,h-t],[-b+t,h-t],[-b+t,h-c],[-b,h-c],[-b,h]].map(q=>[q[0]+b,q[1]]);
    }
    return [{pts,radii:autoRadii(pts,2*t,t),hole:false}];
  }
  if(type==='rect'){
    const B=p.B,H=p.H,t=p.t;
    const ro=Math.min(2*t,B/4,H/4);
    const ri=Math.max(Math.min(ro-t,Math.min(B,H)/2-t-0.5),0);
    const out=[[0,0],[B,0],[B,H],[0,H]];
    const inn=[[t,t],[B-t,t],[B-t,H-t],[t,H-t]];
    return [{pts:out,radii:autoRadii(out,0,ro),hole:false},{pts:inn,radii:autoRadii(inn,0,ri),hole:true}];
  }
}
function num(v){return Number(v.toFixed(1)).toString();}
function buildDims(type,p,bw,bh){
  const d1=bh*0.09,d2=d1*2.1;const dims=[];
  const botName={h:'b',ibeam:'b',channel:'b',angle:'b1',cshape:'b',zshape:'2b',rect:'B'}[type];
  const sideName={h:'h',ibeam:'h',channel:'h',angle:'b2',cshape:'h',zshape:'h',rect:'H'}[type];
  if(botName)dims.push({x1:0,y1:-d1,x2:bw,y2:-d1,label:botName+"="+num(bw),tx:bw/2,ty:-d1-bh*0.03,align:'mid'});
  if(sideName)dims.push({x1:bw+d1,y1:0,x2:bw+d1,y2:bh,label:sideName+"="+num(bh),tx:bw+d1+bh*0.03,ty:bh*0.5,align:'left'});
  if(type==='h'||type==='ibeam'||type==='channel'){
    const x1=(p.b-p.tw)/2,x2=(p.b+p.tw)/2;
    dims.push({x1:x1,y1:bh+d1,x2:x2,y2:bh+d1,label:"tw="+num(p.tw),tx:(x1+x2)/2,ty:bh+d1+bh*0.05,align:'mid'});
    dims.push({x1:bw+d2,y1:bh-p.tf,x2:bw+d2,y2:bh,label:"tf="+num(p.tf),tx:bw+d2+bh*0.03,ty:bh-p.tf/2,align:'left'});
  }
  if(type==='cshape')dims.push({x1:bw+d2,y1:bh-p.c,x2:bw+d2,y2:bh,label:"c="+num(p.c),tx:bw+d2+bh*0.03,ty:bh-p.c/2,align:'left'});
  if(type==='tube'||type==='bar'){
    const D=type==='tube'?p.D:p.d;
    dims.push({x1:0,y1:-d1,x2:D,y2:-d1,label:"D="+num(D),tx:D/2,ty:-d1-bh*0.03,align:'mid'});
  }
  return dims;
}
function pack(type,p,m,rho,draw,dims){
  return {A:m.A,Ix:m.Ix,Iy:m.Iy,P:m.P,g:m.A*rho*1e-6,
    ix:Math.sqrt(m.Ix/m.A),iy:Math.sqrt(m.Iy/m.A),
    Ixy:m.Ixy||0,Iu:m.Iu||m.Ix,Iv:m.Iv||m.Iy,
    iu:Math.sqrt((m.Iu||m.Ix)/m.A),iv:Math.sqrt((m.Iv||m.Iy)/m.A),imin:Math.sqrt((m.Iv||Math.min(m.Ix,m.Iy))/m.A),
    WxT:m.WxT,WxB:m.WxB,WyR:m.WyR,WyL:m.WyL,Sx:m.Sx,Sy:m.Sy,cx0:m.cx0,cy0:m.cy0,r:m.r,draw,dims};
}
function computeAll(type,p,rho,rolled){
  if(type==='tube'){
    const D=p.D,di=D-2*p.t;
    const A=Math.PI/4*(D*D-di*di),I=Math.PI/64*(D**4-di**4);
    return pack(type,p,{A,Ix:I,Iy:I,P:Math.PI*D,cx0:D/2,cy0:D/2,WxT:2*I/D,WxB:2*I/D,WyR:2*I/D,WyL:2*I/D,Sx:(D**3-di**3)/12,Sy:(D**3-di**3)/12,r:0},rho,
      {kind:'tube',D,t:p.t,cy:D/2,cx:D/2,bbox:[D,D]},buildDims(type,p,D,D));
  }
  if(type==='bar'){
    const d=p.d,A=Math.PI/4*d*d,I=Math.PI/64*d**4;
    return pack(type,p,{A,Ix:I,Iy:I,P:Math.PI*d,cx0:d/2,cy0:d/2,WxT:2*I/d,WxB:2*I/d,WyR:2*I/d,WyL:2*I/d,Sx:d**3/12,Sy:d**3/12,r:0},rho,
      {kind:'circle',d,cy:d/2,cx:d/2,bbox:[d,d]},buildDims(type,p,d,d));
  }
  const raw=shapeLoops(type,p,rolled);
  const loops=raw.map(L=>({pts:ccw(filletPts(L.pts,L.radii)),hole:L.hole}));
  const pr=loopsProps(loops);
  let bw=0,bh=0;
  for(const q of loops[0].pts){bw=Math.max(bw,q[0]);bh=Math.max(bh,q[1]);}
  const yTop=bh-pr.cy,yBot=pr.cy,xL=pr.cx,xR=bw-pr.cx;
  const rMax=Math.max(...raw[0].radii,0);
  // 主轴惯性矩（用于角钢等 Ixy≠0 的截面取真正的最小回转半径）
  const Iavg=(pr.Ix+pr.Iy)/2, Irad=Math.sqrt(((pr.Ix-pr.Iy)/2)**2+pr.Ixy*pr.Ixy);
  const Iu=Iavg+Irad, Iv=Math.max(Iavg-Irad,1e-9);
  return pack(type,p,{A:pr.A,Ix:pr.Ix,Iy:pr.Iy,Ixy:pr.Ixy,Iu,Iv,P:pr.P,cx0:pr.cx,cy0:pr.cy,
    WxT:pr.Ix/yTop,WxB:pr.Ix/yBot,WyR:pr.Iy/xR,WyL:pr.Iy/xL,
    Sx:halfStaticMoment(loops,pr.cx,pr.cy,'y'),Sy:halfStaticMoment(loops,pr.cx,pr.cy,'x'),r:rMax},rho,
    {kind:'poly',loops,cx:pr.cx,cy:pr.cy,bbox:[bw,bh]},buildDims(type,p,bw,bh));
}
function fmt(v){
  if(!isFinite(v))return "—";
  const a=Math.abs(v);
  const d=a>=1000?0:a>=100?1:a>=10?2:a>=1?3:4;
  return v.toFixed(d);
}
/* 暴露引擎给回转半径计算器等其他页面复用（与小程序同源，避免两套公式） */
window.SecEngine = { TYPES: TYPES, computeAll: computeAll, fmt: fmt, num: num,
  NAME_EN: {h:'H-beam',ibeam:'I-beam',channel:'Channel',angle:'Angle',cshape:'C-channel',zshape:'Z-purlin',tube:'Round tube',rect:'Rectangular tube',bar:'Round bar'} };


/* ================= 多页 UI（按 body[data-section] 显示单一截面，双语，深色主题） ================= */
(function(){
  var TYPE=(document.body.getAttribute('data-section')||'h').trim();
  if(!TYPES[TYPE]) return;
  var isZh=function(){return (document.documentElement.lang||'zh').indexOf('zh')===0;};
  var LBL={
    preset:{zh:'常用规格（国标）',en:'Common standard sizes'},
    rho:{zh:'钢材密度 ρ',en:'Steel density ρ'},
    rolled:{zh:'计入轧制圆角',en:'Include rolling fillets'},
    reset:{zh:'重置',en:'Reset'},
    copy:{zh:'复制结果',en:'Copy results'},
    copied:{zh:'已复制 ✓',en:'Copied ✓'},
    invalid:{zh:'参数无效：请检查各尺寸为正数，且壁厚/腹板厚度小于对应宽度的一半。',en:'Invalid parameters: sizes must be positive and wall/web thickness smaller than half the corresponding width.'},
    geo:{zh:'几何特性',en:'Geometric properties'},
    phys:{zh:'物理特性',en:'Physical properties'},
    Ix:{zh:'惯性矩 Ix',en:"Moment of inertia Ix"},Iy:{zh:'惯性矩 Iy',en:"Moment of inertia Iy"},
    Wx:{zh:'截面抵抗矩 Wx',en:'Section modulus Wx'},WxT:{zh:'抵抗矩 Wx（上边缘）',en:'Wx (top fiber)'},WxB:{zh:'抵抗矩 Wx（下边缘）',en:'Wx (bottom fiber)'},
    Wy:{zh:'截面抵抗矩 Wy',en:'Section modulus Wy'},WyR:{zh:'抵抗矩 Wy（右边缘）',en:'Wy (right fiber)'},WyL:{zh:'抵抗矩 Wy（左边缘）',en:'Wy (left fiber)'},
    ix:{zh:'回转半径 ix',en:'Radius of gyration ix'},iy:{zh:'回转半径 iy',en:'Radius of gyration iy'},
    Sx:{zh:'静矩 Sx（半截面）',en:'First moment Sx (half section)'},Sy:{zh:'静矩 Sy（半截面）',en:'First moment Sy (half section)'},
    cx:{zh:'形心位置（距左边缘）',en:'Centroid from left edge'},cy:{zh:'形心位置（距下边缘）',en:'Centroid from bottom edge'},
    A:{zh:'截面面积 A',en:'Cross-sectional area A'},g:{zh:'理论重量',en:'Theoretical weight'},
    P:{zh:'每米外表面积',en:'Surface area per meter'},
    shift:{zh:'移轴惯性矩（平行轴定理）',en:'Shifted inertia (parallel axis)'},
    shiftD:{zh:'移轴距离 d (mm)',en:'Shift distance d (mm)'},
    Ixs:{zh:"I'x = Ix + A·d²",en:"I'x = Ix + A·d²"},
    Iys:{zh:"I'y = Iy + A·d²",en:"I'y = Iy + A·d²"},
    galvan:{zh:'镀锌层重量系数',en:'Galvanizing weight factor'},
    galvanNote:{zh:'镀锌钢管按锌层级别 A/B/C 取系数：A≈1.03、B≈1.06、C≈1.09（GB/T 3091—2015、GB/T 8162—2018 附录），实际以镀层重量为准。',en:'Galvanized steel tube factor by coating grade A/B/C: ≈1.03/1.06/1.09 (GB/T 3091-2015, GB/T 8162-2018 appendix); actual coating weight governs.'},
    note:{zh:'静矩 Sx、Sy 取过形心轴切开后的较大半截面（用于剪切验算 τ=VS/(I·t)）。',en:'Sx and Sy use the larger half-section cut through the centroidal axis (for shear check τ=VS/(I·t)).'},
    unit:{zh:'钢密度可改，默认 7850 kg/m³。截面图按实际轧制圆角绘制并标注主要尺寸；形心 x/y 轴以虚线标出。',en:'Density is editable (default 7850 kg/m³). The diagram shows rolling fillets, main dimensions and centroidal x/y axes.'}
  };
  function t(k){var e=LBL[k];if(!e)return k;return isZh()?e.zh:e.en;}
  var $=function(s,c){return (c||document).querySelector(s);};
  var sc=$('#sectionCalc');
  if(!sc) return;
  var T=TYPES[TYPE];
  var NAME_EN={h:'H-beam',ibeam:'I-beam',channel:'Channel',angle:'Angle',cshape:'C-channel',zshape:'Z-purlin',tube:'Round tube',rect:'Rectangular tube',bar:'Round bar'};
  // 参数英文标签：按 截面类型 → 参数键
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
  function paramEn(key){ return (PARAM_EN[TYPE]&&PARAM_EN[TYPE][key])||key; }

  function buildForm(){
    var wrap=$('#scFields',sc);
    var sel=$('#scPreset',sc);
    sel.innerHTML='<option value="">— '+(isZh()?'选择常用规格':'Select a standard size')+' —</option>'+
      T.presets.map(function(pr,i){return '<option value="'+i+'">'+pr[0]+'</option>';}).join('');
    sel.onchange=function(){
      var pr=T.presets[+sel.value]; if(!pr) return;
      T.params.forEach(function(pa,j){var el=$('#in_'+pa[0],sc); if(el) el.value=pr[j+1];});
      recalc();
    };
    var weldRow=$('#scWeldRow',sc);
    if(weldRow) weldRow.style.display=T.canWeld?'flex':'none';
    wrap.innerHTML=T.params.map(function(pa,idx){
      var lbl=isZh()?pa[1]:paramEn(pa[0]);
      return '<div class="sc-field"><label for="in_'+pa[0]+'" data-zh="'+pa[1]+'" data-en="'+paramEn(pa[0])+'">'+lbl+' (mm)</label>'+
        '<input id="in_'+pa[0]+'" type="number" step="any" min="0" value="'+T.def[idx]+'" inputmode="decimal"></div>';
    }).join('');
    T.params.forEach(function(pa){ $('#in_'+pa[0],sc).addEventListener('input',recalc); });
    $('#scRho',sc).addEventListener('input',recalc);
    var rolled=$('#scRolled',sc); if(rolled) rolled.addEventListener('change',recalc);
    var rst=$('#scReset',sc); if(rst) rst.onclick=function(){
      sel.value=''; T.params.forEach(function(pa,i){$('#in_'+pa[0],sc).value=T.def[i];});
      $('#scRho',sc).value=7850;
      var dEl=$('#scShiftD',sc); if(dEl) dEl.value='';
      recalc();
    };
    var cp=$('#scCopy',sc); if(cp) cp.onclick=function(){
      if(!window.__secSummary)return;
      (navigator.clipboard?navigator.clipboard.writeText(window.__secSummary):Promise.reject())
        .then(function(){cp.textContent=t('copied');setTimeout(function(){cp.textContent=t('copy');},1200);}).catch(function(){});
    };
  }

  function same(a,b){return Math.abs(a-b)/Math.max(Math.abs(a),Math.abs(b))<0.005;}
  function readParams(){
    var p={};
    for(var i=0;i<T.params.length;i++){var k=T.params[i][0];var v=parseFloat($('#in_'+k,sc).value);
      if(!isFinite(v)||v<=0)return null; p[k]=v;}
    if(TYPE==='tube'&&p.t>=p.D/2)return null;
    if(TYPE==='rect'&&2*p.t>=Math.min(p.B,p.H))return null;
    if((TYPE==='cshape'||TYPE==='zshape')&&(p.t>=Math.min(p.b,p.c)||2*p.t>=p.h))return null;
    if(TYPE==='angle'&&p.t>=Math.min(p.b1,p.b2))return null;
    if((TYPE==='h'||TYPE==='ibeam')&&(p.tw>=p.b||2*p.tf>=p.h))return null;
    if(TYPE==='channel'&&(p.tw>=p.b||2*p.tf>=p.h))return null;
    return p;
  }
  function row(label,val,unit){
    return '<div class="sc-row"><span>'+label+'</span><b>'+val+'<small>'+unit+'</small></b></div>';
  }
  function recalc(){
    var err=$('#scErr',sc); err.style.display='none';
    var p=readParams();
    var rho=parseFloat($('#scRho',sc).value)||7850;
    var rolledEl=$('#scRolled',sc); var rolled=rolledEl?rolledEl.checked:true;
    if(!p){ err.textContent=t('invalid'); err.style.display='block';
      $('#scResult',sc).innerHTML=''; $('#scSvg',sc).innerHTML=''; return; }
    var r=computeAll(TYPE,p,rho,rolled);
    var h='';
    h+='<div class="sc-gtitle">'+t('geo')+'</div>';
    h+=row(t('Ix'),fmt(r.Ix/1e4),'cm⁴')+row(t('Iy'),fmt(r.Iy/1e4),'cm⁴');
    if(same(r.WxT,r.WxB)) h+=row(t('Wx'),fmt(r.WxT/1e3),'cm³');
    else { h+=row(t('WxT'),fmt(r.WxT/1e3),'cm³')+row(t('WxB'),fmt(r.WxB/1e3),'cm³'); }
    if(same(r.WyL,r.WyR)) h+=row(t('Wy'),fmt(r.WyR/1e3),'cm³');
    else { h+=row(t('WyR'),fmt(r.WyR/1e3),'cm³')+row(t('WyL'),fmt(r.WyL/1e3),'cm³'); }
    h+=row(t('ix'),fmt(r.ix/10),'cm')+row(t('iy'),fmt(r.iy/10),'cm');
    h+=row(t('Sx'),fmt(r.Sx/1e3),'cm³')+row(t('Sy'),fmt(r.Sy/1e3),'cm³');
    h+=row(t('cy'),fmt(r.cy0),'mm')+row(t('cx'),fmt(r.cx0),'mm');
    h+='<div class="sc-gtitle">'+t('phys')+'</div>';
    h+=row(t('A'),fmt(r.A/100),'cm²')+row(t('g'),fmt(r.g),'kg/m')+row(t('P'),fmt(r.P*1e-3),'m²/m');
    // 移轴惯性矩（平行轴定理）：d 由结果面板scShiftD输入，>0 时输出
    var dEl=$('#scShiftD',sc); var d=dEl?(parseFloat(dEl.value)||0):0;
    if(d>0){
      h+='<div class="sc-gtitle">'+t('shift')+'</div>';
      h+=row(t('Ixs'),fmt((r.Ix+r.A*d*d)/1e4),'cm⁴')+row(t('Iys'),fmt((r.Iy+r.A*d*d)/1e4),'cm⁴');
    }
    // 圆管/矩形管：镀锌层重量系数提示
    if(TYPE==='tube'||TYPE==='rect'){
      h+='<div class="sc-gtitle">'+t('galvan')+'</div>';
      h+='<p class="sc-note" style="margin:0 0 2px;">'+t('galvanNote')+'</p>';
    }
    h+='<p class="sc-note">'+t('note')+'</p>';
    $('#scResult',sc).innerHTML=h;
    var capParams=T.params.map(function(pa){return pa[0]+'='+num(p[pa[0]]);}).join('  ');
    var cap=(r.r>0?(' ｜ r≈'+num(r.r)+' mm'):'');
    window.__secSummary=(isZh()?T.name:(NAME_EN[TYPE]||TYPE))+'（'+capParams+'）\n'+
      'A = '+fmt(r.A/100)+' cm², g = '+fmt(r.g)+' kg/m\n'+
      'Ix = '+fmt(r.Ix/1e4)+' cm⁴, Iy = '+fmt(r.Iy/1e4)+' cm⁴\n'+
      'Wx = '+fmt(Math.min(r.WxT,r.WxB)/1e3)+'~'+fmt(Math.max(r.WxT,r.WxB)/1e3)+' cm³\n'+
      'ix = '+fmt(r.ix/10)+' cm, iy = '+fmt(r.iy/10)+' cm\n'+
      'Sx = '+fmt(r.Sx/1e3)+' cm³, Sy = '+fmt(r.Sy/1e3)+' cm³';
    drawSec(r,capParams,cap);
  }

  function drawSec(r,capParams,cap){
    var svg=$('#scSvg',sc), W=520,H=400;
    var bw=r.draw.bbox[0],bh=r.draw.bbox[1];
    var mL=22,mR=112,mT=46,mB=74;
    var s=Math.min((W-mL-mR)/bw,(H-mT-mB)/bh);
    var ox=mL+(W-mL-mR-bw*s)/2, oy=mT+(H-mT-mB-bh*s)/2;
    var X=function(x){return ox+x*s;}, Y=function(y){return oy+(bh-y)*s;};
    var steel='rgba(111,157,255,.28)', stroke='#7aa2ff', dim='#94a3b8';
    var inner='';
    if(r.draw.kind==='tube'){
      var c=[X(bw/2),Y(bh/2)],r1=bw/2*s,r2=r1-r.draw.t*s;
      inner+='<circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+r1+'" fill="'+steel+'" stroke="'+stroke+'" stroke-width="1.6"/>'+
             '<circle cx="'+c[0]+'" cy="'+c[1]+'" r="'+r2+'" fill="rgba(11,16,27,.55)" stroke="'+stroke+'" stroke-width="1.6"/>';
    } else if(r.draw.kind==='circle'){
      inner+='<circle cx="'+X(bw/2)+'" cy="'+Y(bh/2)+'" r="'+bw/2*s+'" fill="'+steel+'" stroke="'+stroke+'" stroke-width="1.6"/>';
    } else {
      var d=r.draw.loops.map(function(L){return 'M'+L.pts.map(function(pt){return X(pt[0]).toFixed(1)+','+Y(pt[1]).toFixed(1);}).join('L')+'Z';}).join(' ');
      inner+='<path d="'+d+'" fill="'+steel+'" fill-rule="evenodd" stroke="'+stroke+'" stroke-width="1.6" stroke-linejoin="round"/>';
    }
    var ax1=Y(r.cy0),ax2=X(r.cx0);
    inner+='<line x1="'+(X(0)-8)+'" y1="'+ax1+'" x2="'+(X(bw)+8)+'" y2="'+ax1+'" stroke="#f87171" stroke-width="1" stroke-dasharray="5,4"/>'+
           '<line x1="'+ax2+'" y1="'+(Y(0)+8)+'" x2="'+ax2+'" y2="'+(Y(bh)-8)+'" stroke="#34d399" stroke-width="1" stroke-dasharray="5,4"/>'+
           '<text x="'+(X(bw)+11)+'" y="'+(ax1+4)+'" font-size="15" fill="#f87171" font-style="italic">x</text>'+
           '<text x="'+(ax2+6)+'" y="'+(Y(0)-4)+'" font-size="15" fill="#34d399" font-style="italic">y</text>'+
           '<circle cx="'+ax2+'" cy="'+ax1+'" r="2.6" fill="#e2e8f0"/>';
    for(var i=0;i<r.dims.length;i++){
      var dm=r.dims[i],x1=X(dm.x1),y1=Y(dm.y1),x2=X(dm.x2),y2=Y(dm.y2),tx=X(dm.tx),ty=Y(dm.ty);
      var wTxt=dm.label.length*7.2+10;
      inner+='<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+dim+'" stroke-width="1"/>'+
             '<circle cx="'+x1+'" cy="'+y1+'" r="1.8" fill="'+dim+'"/><circle cx="'+x2+'" cy="'+y2+'" r="1.8" fill="'+dim+'"/>';
      var bx=dm.align==='mid'?tx-wTxt/2:tx;
      inner+='<rect x="'+bx+'" y="'+(ty-10)+'" width="'+wTxt+'" height="17" fill="rgba(19,24,38,.9)" rx="3"/>'+
             '<text x="'+(dm.align==='mid'?tx:tx+3)+'" y="'+(ty+4)+'" font-size="12" fill="#cbd5e1" text-anchor="'+(dm.align==='mid'?'middle':'start')+'">'+dm.label+'</text>';
    }
    inner+='<text x="'+mL+'" y="'+(H-36)+'" font-size="13" fill="#94a3b8">'+capParams+'</text>'+
           '<text x="'+mL+'" y="'+(H-16)+'" font-size="12" fill="#64748b">'+cap+'</text>';
    svg.setAttribute('viewBox','0 0 '+W+' '+H);
    svg.innerHTML=inner;
  }

  function applyLangUI(){
    document.querySelectorAll('[data-zh][data-en]',sc).forEach(function(el){
      el.textContent = isZh()?el.getAttribute('data-zh'):el.getAttribute('data-en');
    });
    var cp=$('#scCopy',sc); if(cp) cp.textContent=t('copy');
    $('#scNote',sc).textContent=t('unit');
    buildForm(); recalc();
  }
  window.secCalcRelang=applyLangUI;

  buildForm(); recalc();
  var shiftEl=$('#scShiftD',sc); if(shiftEl) shiftEl.addEventListener('input',recalc);
  $('#scNote',sc).textContent=t('unit');
  // 跟随站点语言切换
  var mo=new MutationObserver(function(){ var l=document.documentElement.lang; if(l!==window.__scLastLang){window.__scLastLang=l;applyLangUI();}});
  mo.observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
  window.__scLastLang=document.documentElement.lang;
})();
