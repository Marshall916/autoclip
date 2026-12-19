const W=1920,H=1080,cv=document.getElementById('c');let g=cv.getContext('2d');
// يوتيوب شورتس: لوحة عمودية 1080×1920 ونافذة كاميرا على نفس العالم (1920×1080) مع سماء وأرض ممتدتين
let VERT=false,VW=W,VH=H,VTOP=0,VBOT=H,VL=0,VR=W;
function setFormat(story){const v=story.format==='shorts';if(v!==VERT||cv.width!==(v?1080:W)){VERT=v;VW=v?1080:W;VH=v?1920:H;cv.width=VW;cv.height=VH;for(const k in BL)delete BL[k];PAPER=null}}
 // g يتبدل مؤقتاً للرسم في لوحة جانبية (blurred)
// مواضع الوجوه والأغراض على الشاشة في آخر إطار: يقرؤها review.py ليكتشف شخصية خارج الإطار أو غرضاً يغطي وجهاً
let LAYOUT={faces:[],props:[],feet:[],bubbles:[],hands:[]},CUR_WHO=null,IN_PROPS=false;   // IN_PROPS: أغراض القصة فقط، لا زينة الخلفية (فوانيس السوق)
let NOWC=false;const TAU=Math.PI*2, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), ease=t=>{t=clamp(t);return t*t*(3-2*t)};
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const el=(x,y,rx,ry,fill,rot=0)=>{g.beginPath();g.ellipse(x,y,rx,ry,rot,0,TAU);g.fillStyle=fill;g.fill()};
const rad=(x,y,r,a,b)=>{const q=g.createRadialGradient(x-r*.3,y-r*.4,r*.1,x,y,r*1.15);q.addColorStop(0,a);q.addColorStop(1,b);return q};
// التدرّجات تُحسب في فضاء OKLab (culori، MIT): الإضاءة تتغير بانتظام إدراكي فلا تظهر خطوط، والوسط أصفى من
// الرمادي الباهت الذي يعطيه الخلط العادي في sRGB. (OKLCH يلفّ الدرجة اللونية فيمرّ أزرق السماء بالأخضر في طريقه
// إلى برتقالي الأفق، فاخترنا الخط المستقيم في OKLab)
const GRAD={};
function gradStops(a,b){const key=a+'|'+b;if(GRAD[key]!==undefined)return GRAD[key];let out=null;
 try{if(typeof culori!=='undefined'){const f=culori.interpolate([a,b],'oklab');out=[];for(let i=0;i<=8;i++){const c=culori.clampChroma(f(i/8),'oklch');out.push(culori.formatRgb(c))}}}catch(e){out=null}
 return GRAD[key]=out}
const lin=(y0,y1,a,b)=>{const q=g.createLinearGradient(0,y0,0,y1),st=gradStops(a,b);
 if(st)st.forEach((c,i)=>q.addColorStop(i/(st.length-1),c));else{q.addColorStop(0,a);q.addColorStop(1,b)}return q};
const glow=(x,y,r,c)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(1,'rgba(255,255,255,0)');el(x,y,r,r,q)};

let PAN=0;const wrapX=(x,sh)=>{const P=W+600;return(((x-sh+300)%P)+P)%P-300};
const SKY={day:['#49b6f5','#d9f4ff'],sunset:['#6a5acd','#ffb37a'],night:['#0b1445','#3d4c9e'],dawn:['#8fc7ff','#ffe3c2']};
function hill(base,amp,freq,ph,c1,c2,sh=0){g.beginPath();g.moveTo(-300,H+300);for(let x=-300;x<=W+300;x+=20)g.lineTo(x,base+Math.sin((x+sh)*freq+ph)*amp);g.lineTo(W+300,H+300);g.fillStyle=lin(base-amp,H,c1,c2);g.fill()}
// ---- غيوم CL-4 (MIT، github.com/tunnabri-ops/CL-4): ضوضاء كسرية بالتواء، وإضاءة حجمية رخيصة (حافة فضية نحو الشمس).
// تُرسم مرة واحدة في نسيج بثلث الدقة وتُظلَّل بثلاث درجات مسطحة (أسلوب كرتوني) بحافة ناعمة، ثم تنجرف ببطء.
const CLSKY={cache:{},X0:-700,Y0:-600,WW:3320,HH:1200,RES:2,
 P:{noon:{seed:'hay-noon',coverage:.38,softness:.12,scale:2.6,squash:2.2,octaves:3,lit:[255,255,255],mid:[241,247,255],shade:[214,231,250]}}};
function skyTex(key){if(CLSKY.cache[key])return CLSKY.cache[key];const P=CLSKY.P[key];
 const w=Math.round(CLSKY.WW/CLSKY.RES),h=Math.round(CLSKY.HH/CLSKY.RES),c=document.createElement('canvas');c.width=w;c.height=h;
 const x=c.getContext('2d'),im=x.createImageData(w,h),seed=CL4.hashSeed(P.seed),asp=CLSKY.WW/CLSKY.HH;
 // كثافة منتفخة مستديرة من ضوضاء CL4.fbm (بلا طيّ ولا التواء: كتل قطنية لا خيوط)، ممطوطة أفقياً كغيوم الرسوم
 const dens=(u,v)=>{const n=CL4.fbm(u*asp*P.scale,v*P.scale*P.squash,P.octaves,seed);return clamp((n-(1-P.coverage))/P.softness)};
 for(let py=0;py<h;py++){const v=py/(h-1),wy=CLSKY.Y0+v*CLSKY.HH,fade=1-clamp((wy-220)/260);if(fade<=0)continue;  // تخف قرب الأفق خلف رؤوس الشخصيات
  for(let px=0;px<w;px++){const u=px/(w-1),d=dens(u,v);if(d<.02)continue;
   const up=dens(u,v-.035),L=clamp(.6+(d-up)*2.2);   // الحافة العليا مضاءة والسفلى مظللة (إضاءة CL-4 من جهة الشمس، مبسطة)
   const C=L>.62?P.lit:L>.45?P.mid:P.shade,k=(py*w+px)*4;im.data[k]=C[0];im.data[k+1]=C[1];im.data[k+2]=C[2];im.data[k+3]=clamp(d*1.6)*235*fade}}
 x.putImageData(im,0,0);return CLSKY.cache[key]=c}
function skyCL4(t,key='noon'){if(typeof CL4==='undefined'||NOWC||!CLSKY.P[key])return false;
 const T=skyTex(key),R=CLSKY.RES,ox=CLSKY.X0-t*9+PAN*.15,oy=CLSKY.Y0;   // ننسخ الجزء الظاهر فقط
 const x0=Math.max(VL-20,ox),x1=Math.min(VR+20,ox+CLSKY.WW),y0=Math.max(VTOP-20,oy),y1=Math.min(VBOT,oy+CLSKY.HH);if(x1<=x0||y1<=y0)return true;
 g.save();g.imageSmoothingQuality='low';g.drawImage(T,(x0-ox)/R,(y0-oy)/R,(x1-x0)/R,(y1-y0)/R,x0,y0,x1-x0,y1-y0);g.restore();return true}
window.CLSKY=CLSKY;window.skyTex=skyTex;   // للاختبار والمقارنة
function cloud(x,y,s,a){g.save();g.globalAlpha=a;for(const [dx,dy,r] of [[0,0,60],[65,-28,75],[140,0,58],[70,18,70]])el(x+dx*s,y+dy*s,r*s,r*s*.8,'#fff');g.restore()}
function tree(x,y,s,leaf,t){g.fillStyle='#7a4a2b';g.fillRect(x-18*s,y-150*s,36*s,160*s);const sw=Math.sin(t*1.3+x)*6*s;
 for(const [dx,dy,r] of [[-65,-170,75],[65,-170,75],[0,-240,100],[0,-160,85]])el(x+dx*s+sw,y+dy*s,r*s,r*s,rad(x+dx*s+sw,y+dy*s,r*s,leaf[0],leaf[1]))}
// ---------- الحديقة (الإصدار 2): حديقة الحيّ بطبقات بسيطة مسطحة نحو الكاميرا وأرض واسعة للتمثيل
// سماء هادئة، بيوت الحيّ بعيدة في الضباب، صف أشجار مستديرة بظل مسطح، سياج خشبي، عشب واسع وممر نحو العمق.
const PARK={
 day:{sky:['#7cc6f0','#dff3fb'],sun:['#fff6c4','#ffd95a'],cloud:'#ffffff',cloudS:'#d2e5f6',house:['#cfe2e6','#b5ced8','#a2bfcc'],win:'#a9c3cf',hill:'#b4ddb0',
  tree:['#63bd63','#449f57','#93d77c'],trunk:'#8d5d3e',fence:['#fff6e6','#e4d2b3','#b89a74'],lawn:['#8fd16c','#9ad978','#84c862'],path:['#f4dcae','#e5c58f'],flower:['#ff8fb8','#ffe066','#ffffff','#c7a2ff']},
 dawn:{sky:['#9fc3ef','#ffe4c8'],sun:['#fff1d6','#ffc27a'],cloud:'#fff7f0',cloudS:'#f3d3cf',house:['#d9dbe6','#c3c6d8','#b0b4cc'],win:'#b8bccf',hill:'#b9d8b2',
  tree:['#6bb866','#4b9a5b','#9fd585'],trunk:'#8d5d3e',fence:['#fff1e6','#e8d0b8','#b89a74'],lawn:['#94cf72','#9fd77e','#88c467'],path:['#f6dcb4','#e6c495'],flower:['#ff8fb8','#ffe066','#ffffff','#c7a2ff']},
 sunset:{sky:['#8b72d3','#ffbe8f'],sun:['#fff0c8','#ff9a5a'],cloud:'#ffe3d6',cloudS:'#d9a7c4',house:['#c9a9c8','#b593b8','#a382ab'],win:'#ffd28a',hill:'#a9b58a',
  tree:['#6f9d55','#557f48','#a3bd6a'],trunk:'#7a4a33',fence:['#ffe3c9','#e6b997','#a97a5a'],lawn:['#9bb85e','#a6c268','#8fac55'],path:['#f2c99a','#dfae7c'],flower:['#ff8fb8','#ffd166','#fff1e0','#c7a2ff']},
 night:{sky:['#121d55','#3a4c96'],sun:['#fffbe6','#e9dc9c'],cloud:'#5a6aa8',cloudS:'#43528c',house:['#2b3a72','#26336a','#202c60'],win:'#ffd36b',hill:'#22495c',
  tree:['#24695e','#1a5049','#2f7d6c'],trunk:'#3e3048',fence:['#a7aed0','#8890b8','#5c6390'],lawn:['#2f6a58','#33715e','#2a604f'],path:['#7e86a8','#6b7398'],flower:['#d78fb8','#e9d27a','#cfd6f0','#a99be0']}};
// ---------- حديقة «حيّ الأصدقاء» v2: طبقات عمق، حيّ عربي بتفاصيل، ألعاب الحديقة، حياة صغيرة (فراشات/طيور/يراعات)
// كل لون يمر عبر T() فيأخذ صبغة وقت اليوم (فجر/غروب/ليل) بشكل متسق
let TINT=null;const TC={},hexRGB=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const TINTS={dawn:['#ffcfb0',.14],sunset:['#9a5f9e',.3],night:['#16205a',.64]};
function T(c){if(!TINT)return c;const k=c+TINT[0];if(TC[k])return TC[k];const a=hexRGB(c),b=hexRGB(TINT[0]);return TC[k]='rgb('+a.map((v,i)=>Math.round(v+(b[i]-v)*TINT[1])).join(',')+')'}
const blob=(list,s=1,x=0,y=0)=>{const p=new Path2D();for(const [dx,dy,rx,ry] of list)p.addPath(ell2(x+dx*s,y+dy*s,rx*s,(ry??rx*.9)*s));return p};
function shadeFill(p,c1,c2,ox,oy){g.fillStyle=c2;g.fill(p);g.save();g.clip(p);g.fillStyle=c1;g.fill(xf(p,new DOMMatrix().translate(ox,oy)));g.restore()}
function cloud2(x,y,s,P){const q=new Path2D();q.moveTo(x-110*s,y);for(const [dx,r] of [[-70,46],[-15,66],[50,54],[95,38]])q.arc(x+dx*s,y-r*s*.55,r*s,Math.PI*.95,Math.PI*2.05);q.lineTo(x+125*s,y);q.closePath();
 g.fillStyle=P.cloud;g.fill(q);g.save();g.clip(q);g.fillStyle=P.cloudS;g.fillRect(x-200*s,y-22*s,400*s,40*s);g.restore()}
function ptree(x,y,s,P,t,i){const sw=Math.sin(t*1.1+i)*4*s;g.fillStyle=P.trunk;g.beginPath();g.roundRect(x-13*s,y-120*s,26*s,124*s,8*s);g.fill();
 g.strokeStyle=P.trunk;g.lineWidth=9*s;g.lineCap='round';g.beginPath();g.moveTo(x,y-90*s);g.lineTo(x+30*s+sw,y-140*s);g.stroke();
 const cl=blob([[-58,-150,62],[58,-150,62],[0,-205,82],[0,-140,70]],s,x+sw,y);shadeFill(cl,P.tree[0],P.tree[1],-16*s,-14*s);
 g.save();g.clip(cl);for(const [dx,dy] of [[-40,-215],[-70,-165],[10,-250],[45,-180]])el(x+dx*s+sw,y+dy*s,14*s,10*s,P.tree[2],-.4);g.restore()}
function cypress(x,y,s,P,t,i){const sw=Math.sin(t*1.3+i)*3*s;g.fillStyle=P.trunk;g.fillRect(x-6*s,y-30*s,12*s,32*s);
 const p=new Path2D();p.moveTo(x,y-250*s);p.bezierCurveTo(x+46*s+sw,y-190*s,x+44*s,y-60*s,x,y-24*s);p.bezierCurveTo(x-44*s,y-60*s,x-46*s+sw,y-190*s,x,y-250*s);
 shadeFill(p,P.tree[1],P.tree[0],-10*s,0)}
function dpalm(x,y,s,P,t,i){const sw=Math.sin(t*.9+i)*.05,top=[x+24*s,y-250*s];
 g.strokeStyle=P.trunk;g.lineCap='round';g.lineWidth=18*s;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x-6*s,y-140*s,top[0],top[1]);g.stroke();
 g.strokeStyle='rgba(0,0,0,.12)';g.lineWidth=3*s;for(let k=1;k<9;k++){const u=k/9,px=(1-u)*(1-u)*x+2*u*(1-u)*(x-6*s)+u*u*top[0],py=(1-u)*(1-u)*y+2*u*(1-u)*(y-140*s)+u*u*top[1];g.beginPath();g.moveTo(px-8*s,py);g.lineTo(px+8*s,py-3*s);g.stroke()}
 for(let k=0;k<7;k++){const a=-Math.PI/2+(k-3)*.48+sw,L=(k===3?92:110)*s,ex=top[0]+Math.cos(a)*L,ey=top[1]+Math.sin(a)*L*.7+Math.abs(k-3)*14*s;
  const f=new Path2D();f.moveTo(top[0],top[1]);f.quadraticCurveTo((top[0]+ex)/2+Math.cos(a-1.2)*22*s,(top[1]+ey)/2-26*s,ex,ey);f.quadraticCurveTo((top[0]+ex)/2,(top[1]+ey)/2-4*s,top[0],top[1]);
  g.fillStyle=k%2?P.tree[1]:P.tree[0];g.fill(f)}
 for(const k of [-1,1])el(top[0]+k*9*s,top[1]+12*s,8*s,10*s,T('#b8742e'))}
function bush(x,y,s,P,fl){const b=blob([[-40,-30,42],[10,-48,52],[55,-28,40]],s,x,y);shadeFill(b,P.tree[0],P.tree[1],-10*s,-12*s);
 if(fl)for(let k=0;k<7;k++){const fx=x+(rnd(k+x)*170-85)*s,fy=y-(15+rnd(k+y)*60)*s;for(let j=0;j<5;j++){const a=j*TAU/5;el(fx+Math.cos(a)*6*s,fy+Math.sin(a)*6*s,5*s,5*s,P.flower[k%4])}el(fx,fy,3.5*s,3.5*s,'#ffb300')}}
// بيت عربي بسيط بمستوى مسطح نحو الكاميرا: جدار، حافة سطح، نوافذ مقوّسة بمصاريع، باب، شرفة، قبة أو خزان ماء
const WALLS=['#f6e7cf','#f3d9c4','#e9e2d0','#dfe8ea','#f5dfd0'],SHUT=['#6fa8a6','#c97d5d','#7b8fc4','#d9a441'];
function house2(x,y,w,h,k,night,P){const wall=T(WALLS[k%5]),trim=T('#fffaf2'),sh=T(SHUT[k%4]);
 g.fillStyle=wall;g.fillRect(x,y-h,w,h);g.fillStyle='rgba(70,50,90,.1)';g.fillRect(x+w-12,y-h,12,h);
 g.fillStyle=trim;g.fillRect(x-6,y-h-12,w+12,13);if(k%3===0)for(let j=4;j<w-8;j+=24)g.fillRect(x+j,y-h-24,12,13);
 if(k%5===1){g.fillStyle=T(k%2?'#7fc4c9':'#f2c46d');g.beginPath();g.ellipse(x+w/2,y-h-12,w*.24,w*.24,0,Math.PI,TAU);g.fill();g.fillRect(x+w/2-2.5,y-h-12-w*.24-16,5,16);el(x+w/2,y-h-12-w*.24-18,5,5,T('#f2c46d'))}
 if(k%4===2){g.fillStyle=T('#cfd6da');g.beginPath();g.roundRect(x+w*.62,y-h-46,34,34,6);g.fill();g.fillStyle=T('#b4bec4');g.fillRect(x+w*.62,y-h-24,34,4)}
 if(k%6===4){g.fillStyle=T('#b36b4a');g.fillRect(x+12,y-h-30,20,18);bushTop(x+22,y-h-30,P)}
 const floors=h>120?2:1,n=Math.max(1,Math.floor((w-24)/52)),gap=(w-n*24)/(n+1);
 for(let f=0;f<floors;f++)for(let j=0;j<n;j++){const wx=x+gap+j*(24+gap),wy=y-h+24+f*62,lit=night&&rnd(j+k*7+f*3)>.3;
  if(f===floors-1&&k%2===0&&j===Math.floor(n/2)&&floors>0&&h>60&&f>0)continue;
  g.fillStyle=sh;g.fillRect(wx-10,wy+2,8,30);g.fillRect(wx+26,wy+2,8,30);
  g.fillStyle=trim;g.beginPath();g.roundRect(wx-3,wy-3,30,38,[15,15,3,3]);g.fill();
  g.fillStyle=lit?P.win:T('#9fc0d0');g.beginPath();g.roundRect(wx,wy,24,32,[12,12,2,2]);g.fill();
  if(lit)glow(wx+12,wy+16,40,'rgba(255,210,120,.35)');else{g.fillStyle='rgba(255,255,255,.35)';g.fillRect(wx+4,wy+6,4,18)}
  g.fillStyle=trim;g.fillRect(wx-5,wy+33,34,5)}
 if(k%2===0){const dx=x+w/2-16;g.fillStyle=T('#9a6a4a');g.beginPath();g.roundRect(dx,y-52,32,52,[16,16,0,0]);g.fill();el(dx+24,y-26,3,3,T('#f2c46d'))}
 if(k%4===3&&floors===2){g.fillStyle=trim;g.fillRect(x+gap-14,y-h+62+24,60,6);g.strokeStyle=trim;g.lineWidth=3;for(let j=0;j<6;j++){g.beginPath();g.moveTo(x+gap-12+j*11,y-h+86+6);g.lineTo(x+gap-12+j*11,y-h+86+22);g.stroke()}g.fillRect(x+gap-14,y-h+86+20,60,4)}}
function bushTop(x,y,P){for(const [dx,dy,r] of [[-8,-4,10],[6,-8,11],[0,-14,9]])el(x+dx,y+dy,r,r,P.tree[1])}
// مصباح حديقة بفانوس
function lamp(x,y,s,night,t){const c=T('#3e4a5c');g.fillStyle=c;g.fillRect(x-5*s,y-190*s,10*s,190*s);g.fillRect(x-14*s,y-10*s,28*s,10*s);
 g.beginPath();g.moveTo(x-20*s,y-196*s);g.lineTo(x+20*s,y-196*s);g.lineTo(x+13*s,y-238*s);g.lineTo(x-13*s,y-238*s);g.closePath();g.fill();
 g.fillStyle=night?'#ffe7a0':T('#fff4d6');g.fillRect(x-10*s,y-232*s,20*s,30*s);g.fillStyle=c;g.beginPath();g.moveTo(x-22*s,y-238*s);g.lineTo(x,y-258*s);g.lineTo(x+22*s,y-238*s);g.closePath();g.fill();
 if(night)glow(x,y-217*s,110*s,'rgba(255,220,130,.45)')}
// زحليقة وأرجوحة ومقعد بألوان هادئة
function slide(x,y,s){const f=T('#7fa7c9'),c=T('#f0a68a'),d=T('#d98c72');g.lineCap='round';
 g.strokeStyle=f;g.lineWidth=9*s;for(const dx of [-70,-30]){g.beginPath();g.moveTo(x+dx*s,y);g.lineTo(x+dx*s,y-170*s);g.stroke()}
 g.lineWidth=5*s;for(let k=1;k<6;k++){g.beginPath();g.moveTo(x-70*s,y-k*28*s);g.lineTo(x-30*s,y-k*28*s);g.stroke()}
 g.fillStyle=f;g.fillRect(x-78*s,y-176*s,56*s,12*s);
 const ch=new Path2D();ch.moveTo(x-26*s,y-176*s);ch.bezierCurveTo(x+40*s,y-150*s,x+40*s,y-20*s,x+120*s,y-12*s);ch.lineTo(x+122*s,y+2*s);ch.bezierCurveTo(x+24*s,y-8*s,x+24*s,y-138*s,x-26*s,y-160*s);ch.closePath();
 g.fillStyle=c;g.fill(ch);g.strokeStyle=d;g.lineWidth=5*s;g.stroke(ch)}
function swing(x,y,s,t){const f=T('#e6b35a'),r=T('#8b6a55'),seat=T('#d9776b');g.strokeStyle=f;g.lineCap='round';g.lineWidth=10*s;
 for(const dx of [-120,120]){g.beginPath();g.moveTo(x+dx*s-30*s,y);g.lineTo(x+dx*s,y-200*s);g.lineTo(x+dx*s+30*s,y);g.stroke()}
 g.beginPath();g.moveTo(x-124*s,y-200*s);g.lineTo(x+124*s,y-200*s);g.stroke();
 for(const [dx,ph] of [[-55,0],[55,1.7]]){const a=Math.sin(t*1.6+ph)*.18,L=150*s,sx=x+dx*s,ex=sx+Math.sin(a)*L,ey=y-200*s+Math.cos(a)*L;
  g.strokeStyle=r;g.lineWidth=3*s;for(const o of [-18,18]){g.beginPath();g.moveTo(sx+o*s,y-200*s);g.lineTo(ex+o*s,ey);g.stroke()}g.fillStyle=seat;g.beginPath();g.roundRect(ex-24*s,ey-3*s,48*s,10*s,4*s);g.fill()}}
function bench(x,y,s){const w=T('#c58b5e'),d=T('#9c6a45'),m=T('#4a5568');g.fillStyle=m;g.fillRect(x-80*s,y-40*s,8*s,40*s);g.fillRect(x+72*s,y-40*s,8*s,40*s);
 for(const [yy,hh] of [[-44,10],[-58,10],[-86,10],[-100,10]]){g.fillStyle=w;g.beginPath();g.roundRect(x-96*s,y+yy*s,192*s,hh*s,4*s);g.fill()}
 g.fillStyle=d;g.fillRect(x-80*s,y-104*s,8*s,50*s);g.fillRect(x+72*s,y-104*s,8*s,50*s)}
// كائنات صغيرة تعطي الحياة: فراشات، طيور بعيدة، يراعات ليلية
function butterfly(x,y,s,t,c){const f=Math.abs(Math.sin(t*14))*.6+.4;g.save();g.translate(x,y);g.scale(s,s);
 for(const sx of [-1,1]){el(sx*9*f,-4,10*f,8,c,sx*.4);el(sx*7*f,6,7*f,6,c,-sx*.3)}el(0,0,2,7,'#4a3a5a');g.restore()}
function bird(x,y,s,t,c){const f=Math.sin(t*8)*6;g.strokeStyle=c;g.lineWidth=3;g.lineCap='round';g.beginPath();g.moveTo(x-14*s,y-f*s);g.quadraticCurveTo(x-6*s,y-8*s,x,y);g.quadraticCurveTo(x+6*s,y-8*s,x+14*s,y-f*s);g.stroke()}
function park(bg,t){const P=PARK[bg]||PARK.day,night=bg==='night',HZ=770;TINT=TINTS[bg]||null;
 g.fillStyle=lin(0,HZ,P.sky[0],P.sky[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
 if(night){for(let i=0;i<120;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*(1+rnd(i+9)*2)+i));el(rnd(i)*W,rnd(i+500)*520,1.4+rnd(i+3)*2.2,1.4+rnd(i+3)*2.2,'#fff')}g.globalAlpha=1;
  const mx=VERT?VR-190:1560,my=VERT?VTOP+260:180;glow(mx,my,240,'rgba(255,250,210,.35)');g.save();const cr=new Path2D();cr.rect(-3000,-3000,W+6000,H+6000);cr.arc(mx+32,my-22,74,0,TAU);g.clip(cr,'evenodd');el(mx,my,80,80,P.sun[0]);g.restore()}
 else{const sx=VERT?VR-190:1560,sy=bg==='sunset'?470:VERT?VTOP+(bg==='dawn'?420:260):bg==='dawn'?330:170;glow(sx,sy,330,'rgba(255,240,170,.55)');el(sx,sy,88,88,P.sun[1]);el(sx,sy,74,74,P.sun[0]);
  if(VERT)for(let i=0;i<4;i++)cloud(VL+((rnd(i+60)*(VR-VL)+t*(6+i*2))%(VR-VL+300))-150,VTOP+120+i*(-VTOP-60)/4+rnd(i+61)*60,.8+rnd(i+62)*.6,.9)}
 if(VERT&&night)for(let i=0;i<70;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*(1+rnd(i+90)*2)+i));el(VL+rnd(i+91)*(VR-VL),VTOP+rnd(i+92)*(-VTOP),1.4+rnd(i+93)*2.2,1.4+rnd(i+93)*2.2,'#fff')}g.globalAlpha=1;
 // سحب: طبقة منخفضة ممتدة قرب الأفق + سحب منتفخة تنساب ببطء
 g.globalAlpha=.4;for(let i=0;i<6;i++)cloud2(wrapX(i*430+rnd(i+20)*120,PAN*.05+t*3),520+rnd(i+21)*30,1.5,P);g.globalAlpha=1;
 for(let i=0;i<4;i++)cloud2(((rnd(i)*2300+t*(8+i*3))%2500)-300,140+rnd(i+7)*200,.75+rnd(i+2)*.5,P);
 if(!night)for(let i=0;i<5;i++){const bx=((rnd(i+3)*1800+t*(40+i*6))%2300)-200,by=230+rnd(i+11)*160+Math.sin(t+i)*10;bird(bx,by,.8+rnd(i)*.4,t+i,T('#56607a'))}
 // الأفق البعيد: صورة ظلية للمدينة بمئذنة وقباب، في ضباب الجو
 const far=T(night?'#33427e':'#c9dbe6');g.fillStyle=far;
 for(let k=0;k<14;k++){const x=wrapX(k*180+rnd(k+300)*60,PAN*.08),w=110+rnd(k+310)*90,h=60+rnd(k+320)*70;g.fillRect(x,640-h,w,h+20);if(k%4===1){g.beginPath();g.ellipse(x+w/2,640-h,w*.22,w*.22,0,Math.PI,TAU);g.fill()}}
 {const mx=wrapX(1180,PAN*.08);g.fillRect(mx-14,470,28,180);g.fillRect(mx-22,520,44,10);g.fillRect(mx-18,470,36,8);g.beginPath();g.ellipse(mx,470,14,22,0,Math.PI,TAU);g.fill();g.fillRect(mx-1.5,438,3,12)}
 g.fillStyle=P.hill;g.beginPath();g.moveTo(-300,HZ);for(let x=-300;x<=W+300;x+=30)g.lineTo(x,630+Math.sin((x+PAN*.1)*.0035+1)*20);g.lineTo(W+300,HZ);g.fill();
 // بيوت الحيّ بتفاصيلها
 for(let k=0;k<13;k++){const w=120+rnd(k+30)*80,h=80+rnd(k+60)*80,x=wrapX(k*195+rnd(k)*30,PAN*.15);house2(x,712,w,h,k,night,P)}
 g.fillStyle=lin(540,720,'rgba(255,255,255,0)',night?'rgba(40,60,120,.32)':'rgba(255,255,255,.32)');g.fillRect(-300,520,W+600,200);
 // صف الأشجار المتنوع وسياج نباتي متصل
 for(let k=0;k<10;k++){const x=wrapX(k*240+rnd(k+3)*60,PAN*.3),sc=.6+rnd(k+5)*.18;([ptree,cypress,ptree,dpalm][k%4])(x,742,[1,1,1,1.25][k%4]*sc,P,t,k)}
 const hedge=new Path2D();for(let x=-330;x<W+330;x+=58)hedge.addPath(ell2(wrapX(x,PAN*.35),746,44,30));hedge.rect(-300,746,W+600,30);shadeFill(hedge,P.tree[0],P.tree[1],-6,-10);
 // العشب: بقع لونية واسعة، خطوط قصّ هادئة، وخصل عشب صغيرة تتسع مع العمق
 g.fillStyle=P.lawn[0];g.fillRect(-300,HZ-6,W+600,Math.max(H,VBOT)-HZ+330);
 for(let k=0,y=HZ;y<Math.max(H,VBOT)+40;k++){const hh=10+k*k*2.2;if(k%2){g.globalAlpha=.6;g.fillStyle=P.lawn[1];g.fillRect(-300,y,W+600,hh);g.globalAlpha=1}y+=hh}
 for(let k=0;k<7;k++){const x=wrapX(rnd(k+150)*W,PAN*.7),y=820+rnd(k+160)*200;g.globalAlpha=.35;el(x,y,160+rnd(k)*120,26+rnd(k)*16,P.lawn[2]);g.globalAlpha=1}
 g.strokeStyle=P.lawn[2];g.lineCap='round';for(let k=0;k<170;k++){const u=rnd(k+600),y=HZ+12+u*u*(H-HZ),x=wrapX(rnd(k+700)*W,PAN*(.4+u*.6)),sz=3+u*12;g.lineWidth=1.5+u*2.5;
  g.beginPath();g.moveTo(x-sz*.6,y-sz);g.lineTo(x,y);g.lineTo(x+sz*.6,y-sz);g.moveTo(x,y);g.lineTo(x+sz*.1,y-sz*1.25);g.stroke()}
 // مصابيح الحديقة خلف السياج
 for(const lx of [260,760,1160,1660])lamp(wrapX(lx,PAN*.45),790,.9,night||bg==='sunset',t);
 // سياج خشبي مسطح نحو الكاميرا، وبوابة في الوسط
 const fy=780;g.fillStyle=P.fence[1];g.fillRect(-300,fy-70,W+600,12);g.fillRect(-300,fy-32,W+600,12);
 for(let x=-300+((-PAN*.5)%46+46)%46;x<W+300;x+=46){if(Math.abs(x-W/2+PAN*.5)<80)continue;g.fillStyle=P.fence[0];g.beginPath();g.moveTo(x,fy);g.lineTo(x,fy-82);g.lineTo(x+13,fy-96);g.lineTo(x+26,fy-82);g.lineTo(x+26,fy);g.closePath();g.fill();
  g.fillStyle=P.fence[1];g.fillRect(x+18,fy-84,8,84)}
 for(const sx of [-1,1]){const gx=W/2-PAN*.5+sx*96;g.fillStyle=P.fence[0];g.fillRect(gx-14,fy-112,28,112);g.fillStyle=P.fence[1];g.fillRect(gx+6,fy-112,8,112);g.fillStyle=P.fence[0];g.fillRect(gx-19,fy-122,38,10);g.beginPath();g.moveTo(gx-15,fy-122);g.lineTo(gx,fy-138);g.lineTo(gx+15,fy-122);g.closePath();g.fill();el(gx,fy-141,6,6,P.fence[2])}
 g.fillStyle='rgba(40,30,80,.12)';g.fillRect(-300,fy,W+600,8);
 // أحواض زهور عند أسفل السياج
 for(const fx of [180,470,1430,1720])bush(wrapX(fx,PAN*.5),fy+26,.55,P,true);
 // ألعاب الحديقة ومقعد
 slide(wrapX(380,PAN*.55),850,.85);swing(wrapX(1530,PAN*.55),858,.8,t);bench(wrapX(1180,PAN*.55),842,.7);
 // ممر رملي نحو العمق بحافة من الحصى
 const vx=W/2-PAN*.6,pth=new Path2D();pth.moveTo(vx-60,fy+2);pth.bezierCurveTo(vx-100,880,vx-300,960,vx-520,H+40);pth.lineTo(vx+520,H+40);pth.bezierCurveTo(vx+300,960,vx+100,880,vx+60,fy+2);pth.closePath();
 g.fillStyle=P.path[0];g.fill(pth);
 for(let k=0;k<26;k++){const u=rnd(k+90),yy=fy+20+u*u*300,xx=vx+(rnd(k+40)-.5)*(90+u*760);el(xx,yy,3+u*8,2+u*4,P.path[1])}
 const bz=(a,b,c,d,u)=>(1-u)**3*a+3*(1-u)**2*u*b+3*(1-u)*u*u*c+u**3*d;
 for(const sx of [-1,1])for(let k=0;k<=22;k++){const u=k/22,px=bz(vx+sx*60,vx+sx*100,vx+sx*300,vx+sx*520,u),py=bz(fy+2,880,960,H+40,u),r=4+u*u*14;
  el(px,py,r*1.4,r,k%2?T('#e9dcc6'):T('#d8c6a8'))}
 // الشورتس: الأرض تمتد تحت حافة العالم، فيمتد الممر والحصى والعشب معها
 if(VERT&&VBOT>H+40){const e=VBOT-H+60,ext=new Path2D();ext.moveTo(vx-520,H+38);ext.lineTo(vx-520-e*.9,H+40+e);ext.lineTo(vx+520+e*.9,H+40+e);ext.lineTo(vx+520,H+38);ext.closePath();g.fillStyle=P.path[0];g.fill(ext);
  for(let k=0;k<18;k++){const u=rnd(k+930);el(vx+(rnd(k+931)-.5)*(1000+u*e*1.6),H+60+u*e,8+u*6,4+u*3,P.path[1])}
  for(const sx of [-1,1])for(let k=1;k<=Math.ceil(e/34);k++){const yy=H+40+k*34,r=18;el(vx+sx*(520+(yy-H-40)*.9),yy,r*1.4,r,k%2?T('#e9dcc6'):T('#d8c6a8'))}
  g.strokeStyle=P.lawn[2];g.lineCap='round';for(const [x,y] of scatter(950,VL,H+50,VR-VL,e,80,60)){const side=Math.abs(x-vx)>520+(y-H-40)*.9;if(!side)continue;g.lineWidth=4;g.beginPath();g.moveTo(x-8,y);g.lineTo(x-12,y-22);g.moveTo(x,y);g.lineTo(x,y-28);g.moveTo(x+8,y);g.lineTo(x+13,y-20);g.stroke()}
  for(const [k,[x,y]] of scatter(970,VL,H+70,VR-VL,e*.8,150,24).entries()){if(Math.abs(x-vx)<560+(y-H-40)*.9)continue;for(let j=0;j<5;j++)el(x+Math.cos(j*1.257)*9,y+Math.sin(j*1.257)*9,7,7,['#ff7aa2','#ffd23f','#fff','#b48cff'][k%4]);el(x,y,5,5,'#ffcf33')}}
 // التأطير الأمامي: شجرة كبيرة يسار، شجيرات مزهرة، وأزهار متناثرة
 el(wrapX(140,PAN*.8),905,150,26,'rgba(30,60,40,.16)');ptree(wrapX(120,PAN*.8),900,1.35,P,t,40);
 el(wrapX(1760,PAN*.8),935,120,18,'rgba(30,60,40,.14)');bush(wrapX(1760,PAN*.8),930,1.1,P,true);bush(wrapX(330,PAN*.8),955,.8,P,true);
 for(let k=0;k<6;k++){const x=wrapX([520,700,1240,1420,980,860][k],PAN*.9),y=[1000,1050,990,1040,1065,975][k];if(Math.abs(x-vx)<150)continue;
  for(let j=0;j<5;j++){const a=j*TAU/5+Math.sin(t+k)*.15;el(x+Math.cos(a)*9,y+Math.sin(a)*9,7,7,P.flower[k%4])}el(x,y,5,5,'#ffb300')}
 if(night){for(let i=0;i<14;i++){const fx=wrapX(rnd(i+800)*W+Math.sin(t*.7+i)*40,PAN*.7),fy2=780+rnd(i+820)*220+Math.sin(t*1.1+i*2)*20,a=.4+.6*Math.abs(Math.sin(t*2+i));glow(fx,fy2,18,'rgba(255,240,140,'+(.6*a)+')');el(fx,fy2,3,3,'rgba(255,250,200,'+a+')')}}
 else for(let i=0;i<3;i++){const bx=wrapX(300+i*620+Math.sin(t*.6+i)*120,PAN*.7),by=760+i*40+Math.sin(t*1.3+i*2)*40;butterfly(bx,by,1.5,t+i,['#ff9ec7','#ffd166','#a9c8ff'][i])}
 // ضوء الشمس الدافئ من جهة الشمس
 if(!night){g.save();g.globalCompositeOperation='soft-light';const lg=g.createRadialGradient(VERT?VR-190:1560,VERT?VTOP+260:200,50,VERT?VR-190:1560,VERT?VTOP+260:200,1500);lg.addColorStop(0,bg==='sunset'?'rgba(255,150,80,.55)':'rgba(255,235,170,.45)');lg.addColorStop(1,'rgba(255,235,170,0)');g.fillStyle=lg;g.fillRect(-3000,-3000,W+6000,H+6000);g.restore()}
 TINT=null}
function background(bg,t){
 if(NEWBG[bg]){NEWBG[bg](t);return}
 if(PARK[bg]){park(bg,t);return}
 const night=bg==='night'; const s=SKY[bg]||SKY.day;
 g.fillStyle=lin(0,800,s[0],s[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
 if(night){for(let i=0;i<170;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*(1+rnd(i+9)*2)+i));el(rnd(i)*W,rnd(i+500)*650,1.5+rnd(i+3)*2.5,1.5+rnd(i+3)*2.5,'#fff')}g.globalAlpha=1;
  glow(1600,190,260,'rgba(255,250,200,.45)');el(1600,190,90,90,rad(1600,190,90,'#fffdf0','#f2dc8c'));el(1575,170,18,18,'rgba(210,180,90,.35)');el(1630,215,12,12,'rgba(210,180,90,.35)')}
 else{const sy=bg==='sunset'?520:190;glow(1580,sy,330,'rgba(255,240,150,.7)');el(1580,sy,95,95,rad(1580,sy,95,'#fffbe0','#ffc83d'));
  for(let i=0;i<5;i++)cloud(((rnd(i)*2300+t*(14+i*4))%2400)-250,110+rnd(i+7)*240,.7+rnd(i+2)*.7,.92)}
 const pal={day:[['#9ad9a0','#6fc27a'],['#6fcf5f','#3f9e45'],['#8be05a','#4cae3c']],dawn:[['#a8d8b0','#7fbf8f'],['#7fcb6a','#4a9c50'],['#9bdc66','#57a845']],
  sunset:[['#b98aa8','#8a5f90'],['#8f9a52','#5d6c38'],['#a7ad4a','#6a7a30']],night:[['#2c4478','#1d3060'],['#1f5160','#12333f'],['#276a5c','#133d38']]}[bg]||[];
 hill(690,70,.0042,1,...pal[0],PAN*.12); hill(780,55,.0055,3.5,...pal[1],PAN*.3);
 const leaf=night?['#2f7a68','#154a45']:bg==='sunset'?['#f2a65a','#b5563c']:['#7ddc6a','#2f8f46'];
 tree(wrapX(150,PAN*.8),830,1.25,leaf,t);tree(wrapX(1790,PAN*.8),815,1.45,leaf,t);tree(wrapX(430,PAN*.4),765,.65,leaf,t);tree(wrapX(1450,PAN*.4),760,.55,leaf,t);
 hill(880,22,.007,2,...pal[2],PAN*.6);
 for(let i=0;i<70;i++){const x=wrapX(rnd(i+40)*W,PAN*.9),y=905+rnd(i+80)*170,r=7+rnd(i)*7,c=['#ff6fa5','#ffe14d','#ffffff','#b98cff'][i%4];
  g.globalAlpha=night?.55:1;for(let k=0;k<5;k++){const a=k*TAU/5+Math.sin(t+i)*.2;el(x+Math.cos(a)*r,y+Math.sin(a)*r,r*.75,r*.75,c)}el(x,y,r*.6,r*.6,'#ffb300');g.globalAlpha=1}
}

const EYE=1.28; // أعين أكبر (مخطط الطفولة)
// الرمشة ناعمة: إغلاق ثم فتح خلال 160ms بدل إطار مغلق واحد
function face(mood,t,talk,seed,look=0,nose=null,vis=null,opt={}){
 {const M=g.getTransform();LAYOUT.faces.push({who:CUR_WHO,x:M.e,y:M.f,r:120*Math.hypot(M.a,M.b),w:Math.hypot(M.a,M.b)/(Math.hypot(M.c,M.d)||1)})}  // w: عرض الوجه إلى طوله (يقلّ في الدوران)
 const bph=(t+seed)%3.4,blink=mood==='sleepy'?.1:(bph<.16?Math.min(1,1-.9*Math.sin(Math.PI*bph/.16)+.001):1),laugh=mood==='laugh',shy=mood==='shy',think=mood==='thinking',cry=mood==='crying';
 g.save();g.translate(look*22,0);g.scale(1-Math.abs(look)*.1,1);
 const BR={happy:[-54,0],sad:[-48,.55],surprised:[-68,0],worried:[-52,.5],shy:[-50,.15],sleepy:[-46,0],laugh:[-60,-.1],angry:[-40,-.75],proud:[-62,-.15],thinking:[-58,.25],crying:[-46,.7]},[by,tilt0]=BR[mood]||BR.happy;
 // النجمة: وجه على قرص أصفر بلا أذنين ولا رأس يميل، فتعابير الحزن/القلق/البكاء لا تُقرأ من بعيد (قياس dHash 2026-12-19: 12–31 بتاً).
 // نضخّم لها ميل الحاجبين وسماكتهما وحجم فم هذه التعابير (SX) حتى تُقرأ بحجم قائمة الهاتف
 const STAR=opt.kind==='star',tilt=tilt0*(STAR?1.6:1),SX=STAR&&(mood==='sad'||mood==='worried'||cry)?1.45:1;
 g.lineCap='round';
 for(const sx of [-1,1]){const ex=sx*50,ey=-14,R=(mood==='surprised'?34:29)*EYE;
  if(laugh){g.strokeStyle='#2a1b3d';g.lineWidth=10;g.beginPath();g.arc(ex,ey+10,27,Math.PI*1.12,Math.PI*1.88);g.stroke()}
  else if(STAR&&cry){g.strokeStyle='#2a1b3d';g.lineWidth=10;g.beginPath();g.arc(ex,ey-8,27,Math.PI*.12,Math.PI*.88);g.stroke()}   // النجمة الباكية: عينان مغمضتان (∪) فتُقرأ من بعيد
  else{el(ex,ey,R,R*1.12*blink,'#fff');const px=ex+3+look*9+(think?8:0),py=ey+3+(shy?9:0)-(think?10:0)+(mood==='angry'?4:0)+(STAR&&mood==='sad'?11:0)-(STAR&&mood==='worried'?7:0);   /* النجمة الحزينة تنظر إلى الأسفل */ el(px,py,R*.68,R*.8*blink,blink===1?rad(px,py,R*.68,'#6b4a96','#1c1030'):'#2a1b3d');
   if(blink>.5&&blink<1){el(px-9,py-6*blink,9,9*blink,'#fff');g.strokeStyle='#2a1b3d';g.lineWidth=6;g.beginPath();g.moveTo(ex-R,ey-R*1.12*blink+R*.3);g.quadraticCurveTo(ex,ey-R*1.25*blink,ex+R,ey-R*1.12*blink+R*.3);g.stroke()}
   if(blink===1){el(px,py+2,R*.36,R*.42,'#140a24');el(px-11,py-14,12,12,'#fff');el(px+11,py+11,5.5,5.5,'#fff');
    g.strokeStyle='#2a1b3d';g.lineWidth=5;g.beginPath();g.ellipse(ex,ey,R,R*1.12,0,Math.PI*1.12,Math.PI*1.88);g.stroke();
    if(opt.lashes){g.lineWidth=5;for(const k of [0,1,2]){const a=-Math.PI/2+sx*(.55+k*.28),bx=ex+Math.cos(a)*R,by=ey+Math.sin(a)*R*1.12;g.beginPath();g.moveTo(bx,by);g.lineTo(bx+Math.cos(a)*14,by+Math.sin(a)*14);g.stroke()}}}}
  const bb=Math.sin(t*2.2+seed)*1.5,ix=ex-sx*22,iy=ey+by-tilt*18+bb,ox=ex+sx*22,oy=ey+by+tilt*14+bb;
  g.strokeStyle='#4a2f45';g.lineWidth=STAR?9:7;g.beginPath();g.moveTo(ix,iy);g.quadraticCurveTo((ix+ox)/2,Math.min(iy,oy)-7,ox,oy);g.stroke()}
 const bl=shy||mood==='angry'?'rgba(255,70,120,.72)':'rgba(255,90,130,.45)';el(-86,36,shy?28:22,shy?16:13,bl);el(86,36,shy?28:22,shy?16:13,bl);
 if(cry){for(const sx of [-1,1]){const k=(t*1.6+seed+sx)%1;g.fillStyle='rgba(110,190,255,.85)';g.beginPath();g.roundRect(sx*58-7,20,14,30+k*60,7);g.fill();el(sx*58,55+k*60,10,13,'rgba(110,190,255,'+(1-k)+')')}}
 g.strokeStyle='#4a2033';g.lineWidth=7*Math.sqrt(SX);g.beginPath();if(SX!==1){g.save();g.translate(0,62);g.scale(SX,SX);g.translate(0,-62)}
 if(vis&&vis!=='X'){opt.visM?mouthMorph(opt.visM):mouthShape(vis)}
 else if(talk>.15||mood==='surprised'){el(0,52,17,mood==='surprised'?24:7+talk*18,'#7a1f3d');el(0,60,10,5+talk*3,'#ff7b93')}
 else if(laugh){g.beginPath();g.moveTo(-36,32);g.quadraticCurveTo(0,96,36,32);g.closePath();g.fillStyle='#7a1f3d';g.fill();g.save();g.clip();el(0,70,20,13,'#ff7b93');g.restore()}
 else if(mood==='worried'){const wx=STAR?30:27,wa=STAR?5:4;g.beginPath();for(let x=-wx;x<=wx;x+=2){const y=62+Math.sin(x*.4+t*7)*wa;x===-wx?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}   /* النجمة القلقة: موجة أعرض وأعمق */
 else if(mood==='sad'){g.arc(0,70,24,Math.PI*1.2,Math.PI*1.8);g.stroke()}
 else if(mood==='angry'){g.arc(0,84,30,Math.PI*1.28,Math.PI*1.72);g.stroke()}
 else if(cry){g.beginPath();for(let x=-24;x<=24;x+=2){const y=56+Math.sin(x*.35+t*9)*4;x===-24?g.moveTo(x,y):g.lineTo(x,y)}for(let x=24;x>=-24;x-=2)g.lineTo(x,72+Math.sin(x*.2)*3);g.closePath();g.fillStyle='#7a1f3d';g.fill()}
 else if(think){g.moveTo(-14,52);g.quadraticCurveTo(6,46,24,42);g.stroke()}
 else if(mood==='proud'){g.arc(0,22,44,Math.PI*.14,Math.PI*.86);g.stroke();for(const sx of [-1,1]){g.beginPath();g.moveTo(sx*38,40);g.lineTo(sx*46,32);g.stroke()}}  // ابتسامة واثقة واسعة بعينين مفتوحتين (لا جفون نصف مغمضة)
 else if(shy){g.arc(10,34,20,Math.PI*.25,Math.PI*.8);g.stroke()}
 else if(mood==='sleepy'){el(0,60,11,13,'#7a1f3d')}   /* تثاؤب صغير: «نعسان» كان يحمل ابتسامة «سعيد» نفسها فلا يُفرَّق من بعيد (مشمش 29 بتاً، المراجعة ٤) */
 else{g.arc(0,30,32,Math.PI*.2,Math.PI*.8);g.stroke()}
 if(SX!==1)g.restore();
 if(nose){const k=opt.kind==='bear'?1.6:opt.kind==='rabbit'?.85:1.05,ny=16;g.beginPath();g.moveTo(-14*k,ny);g.quadraticCurveTo(0,ny-7*k,14*k,ny);g.quadraticCurveTo(10*k,ny+13*k,0,ny+15*k);g.quadraticCurveTo(-10*k,ny+13*k,-14*k,ny);g.closePath();g.fillStyle=nose;g.fill();
  el(-4*k,ny+1,5*k,2.6*k,'rgba(255,255,255,.65)',-.2);
  if(opt.kind!=='rabbit'&&!(vis&&vis!=='X')&&talk<=.15&&!laugh&&!cry&&mood!=='surprised'){g.strokeStyle='#4a2033';g.lineWidth=5;g.beginPath();g.moveTo(0,ny+15*k);g.lineTo(0,ny+15*k+9);g.stroke()}}
 g.restore();
}
// أشكال الفم بمعيار Rhubarb: A مغلق (م ب پ)، B شبه مفتوح، C مفتوح، D مفتوح جداً، E مدور، F مضموم، G (ف)، H (ل)
function mouthShape(v){
 if(v==='A'){g.moveTo(-20,54);g.quadraticCurveTo(0,58,20,54);g.stroke();return}
 if(v==='B'){el(0,54,18,8,'#7a1f3d');g.fillStyle='#fff';g.fillRect(-12,47,24,5);return}
 if(v==='C'){el(0,56,20,14,'#7a1f3d');el(0,64,11,5,'#ff7b93');return}
 if(v==='D'){el(0,58,23,22,'#7a1f3d');el(0,70,13,7,'#ff7b93');return}
 if(v==='E'){el(0,56,15,17,'#7a1f3d');return}
 if(v==='F'){el(0,56,10,10,'#7a1f3d');g.lineWidth=5;g.beginPath();g.arc(0,56,12,0,TAU);g.stroke();return}
 if(v==='G'){el(0,56,18,9,'#7a1f3d');g.fillStyle='#fff';g.fillRect(-11,47,22,6);return}
 if(v==='H'){el(0,56,19,15,'#7a1f3d');el(0,52,10,6,'#ff7b93');return}
}
// أشكال الفم الكرتونية (فتحة على شكل D كما في رسوم القنوات الكبيرة) والتحوّل الناعم بينها بـflubber (MIT):
// بدل القفز من شكل إلى شكل في إطار واحد، يتحوّل الفم خلال 70ms من الشكل السابق إلى التالي، والأسنان واللسان تظهر تدريجياً
const MOUTH={A:'M-20,54 Q0,59 20,54 Q0,56 -20,54 Z',B:'M-19,50 Q0,47 19,50 Q14,62 0,63 Q-14,62 -19,50 Z',
 C:'M-21,48 Q0,44 21,48 Q17,70 0,72 Q-17,70 -21,48 Z',D:'M-24,45 Q0,40 24,45 Q21,82 0,85 Q-21,82 -24,45 Z',
 E:'M-15,46 Q0,40 15,46 Q18,64 0,72 Q-18,64 -15,46 Z',F:'M-9,57 Q-9,48 0,48 Q9,48 9,57 Q9,66 0,66 Q-9,66 -9,57 Z',
 G:'M-18,51 Q0,49 18,51 Q12,60 0,61 Q-12,60 -18,51 Z',H:'M-20,48 Q0,44 20,48 Q16,68 0,70 Q-16,68 -20,48 Z'};
const MOUTH_TEETH={B:1,G:1},MOUTH_TONGUE={C:[0,66,11,6],D:[0,76,14,8],H:[0,53,10,6],E:[0,66,8,5]},MORPH={},MORPH_T=.07;
function visMorph(list,t){if(!list)return null;for(let i=0;i<list.length;i++){const c=list[i];if(t>=c[0]&&t<c[1]){
  const prev=i&&list[i-1][1]>=c[0]-.02?list[i-1][2]:'X';return{a:prev==='X'?'A':prev,b:c[2]==='X'?'A':c[2],k:clamp((t-c[0])/MORPH_T)}}}return null}
function mouthMorph(m){
 if(typeof flubber==='undefined'||!MOUTH[m.a]||!MOUTH[m.b]){mouthShape(m.b);return}
 const key=m.a+m.b,k=ease(m.k);let d;
 if(m.a===m.b||k>=1)d=MOUTH[m.b];else{MORPH[key]=MORPH[key]||flubber.interpolate(MOUTH[m.a],MOUTH[m.b],{maxSegmentLength:4});d=MORPH[key](k)}
 const p=new Path2D(d);g.fillStyle='#7a1f3d';g.fill(p);
 g.save();g.clip(p);
 const tg=(v,w)=>{const q=MOUTH_TONGUE[v];if(q){g.globalAlpha=w;el(q[0],q[1],q[2],q[3],'#ff7b93')}},th=(v,w)=>{if(MOUTH_TEETH[v]){g.globalAlpha=w;g.fillStyle='#fff';g.fillRect(-14,44,28,8)}};
 tg(m.a,1-k);tg(m.b,k);th(m.a,1-k);th(m.b,k);g.restore();g.globalAlpha=1;
 g.strokeStyle='#4a2033';g.lineWidth=4;g.stroke(p)}
const LOOK={rabbit:['#ffffff','#d9d2ee','#ffa8c5'],cat:['#ffc36b','#ee8a2f','#ffd9b0'],bear:['#c98d5c','#8f5a35','#f2d2ae']};
function star(x,y,R,r){g.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?r:R;g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q)}g.closePath()}
// ---------- الشخصيات (الإصدار 2): خطوط ملونة، تظليل، أيدٍ وأقدام، أذرع مطاطية بإيماءات، قفز بتحضير وارتداد
const OUT={rabbit:'#8c80b6',cat:'#b4561b',bear:'#5a371e',star:'#d99400'};
const ARM={rabbit:'#f3f0fb',cat:'#f7aa4e',bear:'#b07848'};
const easeOutBack=x=>{x=clamp(x);const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const JUMPY=['hop','jump','cheer'];
// القفز بمبادئ التحريك: تحضير (انضغاط) ← طيران (تمدد) ← هبوط (انضغاط). على النبض: ملامسة الأرض مع كل نبضة
function hopState(action,st,t,seed){
 if(!JUMPY.includes(action))return{dy:0,sq:1};
 const BT=st.bt??t,period=st.beat?(action==='hop'?st.beat:st.beat*2):(action==='hop'?.62:1.1);
 const u=((((BT+(st.beat?0:seed*.37))/period)%1)+1)%1,top=action==='hop'?70:140,A=action==='hop'?.5:1;  // A: القفزة الصغيرة بمطّ وضغط أقل
 // المط والضغط متصلان (درس مراجعة الشخصيات ١): التحضير ينتهي بمطّ الإقلاع والهبوط يبدأ منه، فلا «قفزة» للرأس في إطار واحد
 if(u<.14){const a=u/.14,k=Math.sin(a*Math.PI);return{dy:k*10*A,sq:1+A*(-.13*k+.11*a*a)}}
 if(u<.86){const a=(u-.14)/.72,h=4*a*(1-a);return{dy:-h*top,sq:1+A*.11*(1-h)}}
 const a=(u-.86)/.14,k=Math.sin(a*Math.PI);return{dy:k*9*A,sq:1+A*(-.15*k+.11*(1-a)*(1-a))}}
// الدوران: يتمهّل وجهاً لوجه ويسرع عند الجانب (درس مراجعة الشخصيات ١: كان 36٪ من الوقت خطاً رفيعاً)
const SPIN_EASE=.85;function spinAngle(u){return TAU*(u-SPIN_EASE*Math.sin(4*Math.PI*u)/(4*Math.PI))}
function hopDy(action,st,t,seed){return hopState(action,st,t,seed).dy}
// إيماءة تلقائية من المزاج حين لا توجد حركة
// مشية حسب المزاج (من جداول walk-cycle-character-motion، MIT): cad خطوة/ث، sw نصف الخطوة، B ارتفاع الحوض، lift رفع القدم،
// lean ميل الجذع، hold تمهّل عند ملامسة الأرض، sq مط/ضغط، arm مدى أرجحة الذراعين
const GAIT={happy:{cad:2.2,sw:30,B:11,lift:24,lean:.06,hold:0,sq:.05,arm:1},
 laugh:{cad:2.6,sw:30,B:17,lift:32,lean:.03,hold:0,sq:.08,arm:1.3},surprised:{cad:2.6,sw:30,B:15,lift:30,lean:.03,hold:0,sq:.07,arm:1.2},
 proud:{cad:1.9,sw:32,B:9,lift:22,lean:-.05,hold:.4,sq:.04,arm:1.2},angry:{cad:2.3,sw:30,B:12,lift:22,lean:.1,hold:.3,sq:.07,arm:1.1},
 sad:{cad:1.4,sw:15,B:3,lift:7,lean:.13,hold:0,sq:.015,arm:.3},crying:{cad:1.4,sw:15,B:3,lift:7,lean:.13,hold:0,sq:.015,arm:.3},
 sleepy:{cad:1.3,sw:20,B:6,lift:9,lean:.1,hold:.3,sq:.03,arm:.5},worried:{cad:1.6,sw:22,B:6,lift:12,lean:.08,hold:.2,sq:.03,arm:.6},
 shy:{cad:1.3,sw:22,B:6,lift:30,lean:.12,hold:.35,sq:.03,arm:.4},thinking:{cad:1.5,sw:24,B:5,lift:14,lean:.04,hold:.2,sq:.03,arm:.6}};
// طور المشية: من المسافة المقطوعة فعلاً (فلا تنزلق القدم)، أو من الزمن للمشي في المكان؛ ثم تمهّل hold عند كل ملامسة
function gaitPhase(G,st,s,τ,seed){let φ;
 if(st.travel&&st.xAt){const sw=clamp((st.peakV||0)/(s*2*2.8),G.sw,46);φ=Math.PI*Math.abs(st.xAt(τ)-st.xAt(0))/(s*2*sw)+Math.PI/2}
 else φ=τ*Math.PI*G.cad+seed;
 return φ}
// تمهّل hold يؤثر في ارتفاع الحوض فقط (لو مسّ القدمين لانزلقت المرتكزة)
function gaitHold(G,φ){const u=(φ-Math.PI/2)/Math.PI,f=Math.floor(u),r=u-f;return (f+r-G.hold*Math.sin(TAU*r)/TAU)*Math.PI+Math.PI/2}
// موضع القدم بالنسبة للحوض: على الأرض تتراجع بخط مستقيم بسرعة الجسد، وفي الهواء تتقدم بقوس ناعم
function footRel(φ,sw,L){const u=(((φ-Math.PI/2)/TAU)%1+1)%1;if(u<.5)return[sw*(1-4*u),0];
 const v=(u-.5)/.5;return[-sw+2*sw*v*v*(3-2*v),Math.sin(Math.PI*v)*L]}
function gaitSw(G,st,s){return st.travel&&st.xAt?clamp((st.peakV||0)/(s*2*2.8),G.sw,46):G.sw}
const MOOD_GEST={thinking:'think',shy:'shy',angry:'fists',proud:'akimbo',crying:'wipe',surprised:'cheeks'};
function handTarget(gs,sx,o){
 const {t,bp,beat,walk,ph2,air}=o,rest=[112+(walk?Math.sin(ph2+(sx>0?0:Math.PI))*30*(o.arm??1):0),-62-(walk?Math.cos(ph2+(sx>0?0:Math.PI))*8:0)];
 switch(gs){
  case 'wave':return sx>0?[198+Math.sin(beat?bp:t*11)*24,-300]:rest;
  case 'hold':return sx>0?[150,-150]:rest;
  case 'point':return sx>0?[198,-192]:rest;
  case 'point_self':return sx>0?[16,-138]:rest;
  case 'clap':{const k=Math.abs(Math.cos(beat?bp/2:t*TAU*1.4));return[36+62*k,-182]}
  case 'arms_up':return[172+Math.sin(bp+(sx>0?0:Math.PI))*14,-392];
  case 'cheer':return[176,-318-air*50];
  case 'jump':return[150+air*28,-200-air*140];
  case 'hop':return[120,-92-air*90];
  case 'hug':return[196,-205];
  case 'spin':return[178,-215];
  case 'think':return sx>0?[44,-232]:[36,-112];
  case 'shy':return[22+Math.sin(t*4+sx)*6,-98];
  case 'fists':return[108,-56];
  case 'akimbo':return[80,-72];
  case 'wipe':return sx>0?[60,-292+Math.sin(t*5)*12]:rest;
  // scrub (مراجعة الشخصيات ٥): مسح الأرض — اليد الأمامية تكنس قوساً واسعاً قرب القدمين، والأخرى تسند قرب الركبة؛ wipe تبقى لمسح الدموع
  case 'scrub':{const k=Math.sin(beat?bp:t*TAU*1.1);return sx>0?[128+k*78,-30+Math.abs(k)*6]:[82-k*14,-64]}
  case 'cheeks':return[120,-252];
  default:return rest}}
// ---------- اليدان: كف بثلاثة أصابع وإبهام (يد كرتونية)، بأوضاع: مفتوحة، إشارة، قبضة، ممسكة، استرخاء
function handPose(gest,sx,holding,speak){
 if(holding)return 'grip';
 if(gest==='point')return sx>0?'point':'relax';
 if(gest==='point_self')return sx>0?'point':'relax';
 if(gest==='fists'||gest==='akimbo')return 'fist';
 if(gest==='clap'||gest==='hug')return 'relax';
 if(gest==='shy'||gest==='think')return 'grip';
 if(gest==='idle')return speak&&sx>0?'open':'relax';
 return 'open'}
// ---------- أدوات الرسم بطبقة الصورة الظلية (الإصدار 3)
// كل جزء مسار Path2D في إطار الشخصية. الرسم بثلاث مراحل: حدّ خارجي سميك لكل الأجزاء (صورة ظلية واحدة)،
// ثم التعبئة بالترتيب مع ظل مسطح ملوّن (cel) ولمعة، ثم خطوط داخلية رفيعة ملونة حيث يتراكب جزء فوق آخر.
const PAL={rabbit:{base:'#f7f4fd',shade:'#d6ccf0',inner:'#ffb9d0',line:'#74679d'},
 cat:{base:'#ffb75e',shade:'#ef8b44',inner:'#ffe3c0',line:'#9f4c17'},
 bear:{base:'#be8654',shade:'#96633f',inner:'#f2d5b2',line:'#4f2f19'}};
const OW=7,IW=4.2;
let LS=1;   // جهة الضوء في إحداثيات الشخصية (+1 = من اليمين): الشمس في كل الخلفيات على اليمين، فيُقلب الظل مع اتجاه الوجه   // سماكة الحد الخارجي والخطوط الداخلية
// كل مسار يحمل أيضاً محيطه نقاطاً (cs) ليُرسم حدّه الخارجي بخط يدوي متغير السماكة (perfect-freehand)
const mapC=(cs,m)=>cs&&cs.map(c=>c.map(([x,y])=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]));
const ell2=(x,y,rx,ry,rot=0)=>{const p=new Path2D();p.ellipse(x,y,rx,ry,rot,0,TAU);const c=[],cr=Math.cos(rot),sr=Math.sin(rot);
 for(let k=0;k<44;k++){const a=k/44*TAU,u=Math.cos(a)*rx,v=Math.sin(a)*ry;c.push([x+u*cr-v*sr,y+u*sr+v*cr])}p.cs=[c];return p};
const xf=(p,m)=>{const q=new Path2D();q.addPath(p,m);q.cs=mapC(p.cs,m);return q};
const join=(p,q,m)=>{if(m)p.addPath(q,m);else p.addPath(q);const c=m?mapC(q.cs,m):q.cs;if(c)(p.cs=p.cs||[]).push(...c);return p};
const polyC=(pts)=>{const q=new Path2D();pts.forEach(([u,v],i)=>i?q.lineTo(u,v):q.moveTo(u,v));q.closePath();q.cs=[pts.map(p=>[p[0],p[1]])];return q};
// عيّنات منحنيات بيزييه لمحيط الأشكال المرسومة بالمنحنيات
const qbz=(a,c,b,n=10)=>{const o=[];for(let k=1;k<=n;k++){const u=k/n;o.push([(1-u)*(1-u)*a[0]+2*u*(1-u)*c[0]+u*u*b[0],(1-u)*(1-u)*a[1]+2*u*(1-u)*c[1]+u*u*b[1]])}return o};
const cbz=(a,c1,c2,b,n=12)=>{const o=[];for(let k=1;k<=n;k++){const u=k/n,v=1-u;o.push([v*v*v*a[0]+3*v*v*u*c1[0]+3*v*u*u*c2[0]+u*u*u*b[0],v*v*v*a[1]+3*v*v*u*c1[1]+3*v*u*u*c2[1]+u*u*u*b[1]])}return o};
const arcC=(cx,cy,r,a0,a1,n=8)=>{const o=[];for(let k=0;k<=n;k++){const a=a0+(a1-a0)*k/n;o.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r])}return o};
// طرف منحنٍ ناعم (ذراع «معكرونة» بلا مفصل حاد)، عريض قليلاً عند الجذع ويستدق نحو الطرف
function limbPath(S,E,dir,bend,w0,w1){const dx=E[0]-S[0],dy=E[1]-S[1],L=Math.hypot(dx,dy)||1;
 const n1=[-dy/L,dx/L],n=(n1[0]*dir[0]+n1[1]*dir[1])>=0?n1:[-n1[0],-n1[1]],bb=bend+Math.max(0,100-L)*.18;
 const C=[(S[0]+E[0])/2+n[0]*bb,(S[1]+E[1])/2+n[1]*bb];
 const P=u=>[(1-u)*(1-u)*S[0]+2*u*(1-u)*C[0]+u*u*E[0],(1-u)*(1-u)*S[1]+2*u*(1-u)*C[1]+u*u*E[1]];
 const T=u=>{const x=2*(1-u)*(C[0]-S[0])+2*u*(E[0]-C[0]),y=2*(1-u)*(C[1]-S[1])+2*u*(E[1]-C[1]),l=Math.hypot(x,y)||1;return[x/l,y/l]};
 const A=[],B=[];for(let k=0;k<=20;k++){const u=k/20,p=P(u),t=T(u),w=w0+(w1-w0)*u*u;A.push([p[0]-t[1]*w,p[1]+t[0]*w]);B.push([p[0]+t[1]*w,p[1]-t[0]*w])}
 const path=new Path2D(),te=T(1),ts=T(0);path.moveTo(A[0][0],A[0][1]);A.forEach(q=>path.lineTo(q[0],q[1]));
 // طرف مستدير في النهاية والبداية
 path.arc(E[0],E[1],w1,Math.atan2(te[1],te[0])+Math.PI/2,Math.atan2(te[1],te[0])-Math.PI/2,true);
 for(let k=B.length-1;k>=0;k--)path.lineTo(B[k][0],B[k][1]);path.arc(S[0],S[1],w0,Math.atan2(ts[1],ts[0])-Math.PI/2,Math.atan2(ts[1],ts[0])+Math.PI/2,true);path.closePath();
 const ae=Math.atan2(te[1],te[0]),as=Math.atan2(ts[1],ts[0]);
 path.cs=[[...A,...arcC(E[0],E[1],w1,ae+Math.PI/2,ae-Math.PI/2),...B.slice().reverse(),...arcC(S[0],S[1],w0,as-Math.PI/2,as-Math.PI*1.5)]];
 return{path,end:te}}
// اليد قفاز كرتوني بلا أصابع: كتلة مستديرة واحدة وإبهام صغير، والوضعية تتغير بالشكل فقط
function handPath(x,y,a,pose,sx,k=1){const p=new Path2D(),up=-sx,m=new DOMMatrix().translate(x,y).rotate(a*180/Math.PI).scale(k,k);
 const add=(q)=>join(p,q,m);
 if(pose==='point'){add(ell2(15,0,25,16,up*.05));add(ell2(5,up*13,9,7,up*-.7))}            // قفاز ممدود نحو الهدف
 else if(pose==='fist'||pose==='grip'){add(ell2(9,0,19,18));add(ell2(7,up*12,8.5,7,up*-.5))}   // قبضة مستديرة والإبهام مطويّ
 else if(pose==='open'){add(ell2(15,0,24,21));add(ell2(6,up*20,11,8,up*-1.1))}               // مفتوحة: الإبهام بارز
 else{add(ell2(12,0,21,19));add(ell2(6,up*15,9,7.5,up*-.75))}                                // مسترخية
 return{path:p,lines:[]}}
// حدّ خارجي بخط حبر يدوي (perfect-freehand، MIT): أرفع في الجهة المضاءة وأسمك في جهة الظل، كقلم الرسام
function inkLoop(c){const n=c.length;if(n<3)return;let A=0;for(let i=0;i<n;i++){const a=c[i],b=c[(i+1)%n];A+=a[0]*b[1]-b[0]*a[1]}
 const o=A>0?1:-1,L0=LS*.55,L1=-.84,pts=[];
 for(let i=0;i<=n+2;i++){const a=c[(i-1+n)%n],b=c[(i+1)%n],p=c[i%n];let tx=b[0]-a[0],ty=b[1]-a[1];const l=Math.hypot(tx,ty)||1;
  const d=-((ty/l*o)*L0+(-tx/l*o)*L1);pts.push([p[0],p[1],clamp(.55+.45*d,.3,1)])}
 const s=PF.getStroke(pts,{size:OW*2,thinning:.5,smoothing:.5,streamline:0,simulatePressure:false,last:true});
 g.beginPath();s.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();g.fill()}
// رسم أجزاء الشخصية: صورة ظلية واحدة + تعبئة + ظل مسطح + خطوط داخلية + تفاصيل
function drawParts(parts,line){
 g.lineJoin='round';g.lineCap='round';
 g.strokeStyle=line;g.lineWidth=OW*2;g.fillStyle=line;
 for(const q of parts)if(!q.noOutline){if(q.path.cs&&typeof PF!=='undefined')for(const c of q.path.cs)inkLoop(c);else g.stroke(q.path)}
 parts.forEach((q,i)=>{
  // خط داخلي حيث يقع هذا الجزء فوق ما قبله: يُرسم بعرض مضاعف قبل التعبئة فيبقى نصفه الخارجي فقط،
  // فلا تظهر الحواف الداخلية لأجزاء المسار نفسه (مثل الأصابع)
  g.strokeStyle=line;g.lineWidth=IW*2;g.globalAlpha=.9;
  for(let j=0;j<i;j++){if(q.under&&!q.under.includes(parts[j].id))continue;g.save();g.clip(parts[j].path);
   if(q.skip){const h=new Path2D();h.rect(-900,-1200,1800,1600);h.arc(q.skip[0],q.skip[1],q.skip[2],0,TAU);g.clip(h,'evenodd')}
   g.stroke(q.path);g.restore()}
  g.globalAlpha=1;
  g.fillStyle=q.fill;g.fill(q.path);
  if(q.shade){g.save();g.clip(q.path);g.fillStyle=q.shade;g.fill(q.path);g.fillStyle=q.fill;g.fill(xf(q.path,new DOMMatrix().translate(LS*q.off[0],-q.off[1])));
   if(q.hi)el(-LS*q.hi[0],q.hi[1],q.hi[2],q.hi[3],'rgba(255,255,255,.38)',-LS*(q.hi[4]||0));g.restore()}
  if(q.deco){g.save();if(q.m)g.transform(q.m.a,q.m.b,q.m.c,q.m.d,q.m.e,q.m.f);q.deco();g.restore()}})}
// نوابض wobble (MIT): نعيد محاكاة نافذة قصيرة قبل اللحظة t بساعة مزيفة، فكل إطار حتمي ويُرسم مستقلاً
function springAt(f,t,cfg,win=1.4,dt=1/60){
 if(typeof Wobble==='undefined')return f(t);
 const real=Date.now;let now=1e6;Date.now=()=>now;
 try{const v0=f(t-win),sp=new Wobble.Spring({fromValue:v0,toValue:v0,initialVelocity:1e-9,...cfg});sp.start();
  for(let k=1,n=Math.round(win/dt);k<=n;k++){now+=dt*1000;sp.updateConfig({toValue:f(t-win+k*dt)})}
  const v=sp.currentValue;sp.stop();return v}finally{Date.now=real}}
// دخول الإيماءة (جولة الأدوات ٦، bezier-easing MIT): تحضير صغير عكس الاتجاه ثم تجاوز خفيف، وبسرعة صفر في البداية
// بدل easeOutBack الذي ينطلق بأقصى سرعة من الإطار الأول (طقطقة عند بدء كل إيماءة)
const GEST_EASE=typeof BezierEasing==='function'?BezierEasing(.45,-.22,.35,1.18):null;
function gestureEnter(u){return GEST_EASE?GEST_EASE(u):easeOutBack(u)}
function character(c,st,t,seed){
 const {x,y,mood,talk}=st,s=c.scale||1,lk=(st.look||0)*(st.face||1),action=st.action,walk=action==='walk';
 const hs=hopState(action,st,t,seed),dt_=.07,hs0=hopState(action,{...st,bt:st.bt!=null?st.bt-dt_:undefined},t-dt_,seed);
 // حركة ثانوية بنابض: الأذنان والذيل والوشاح واليدان تتأخر عن الجسد ثم تتجاوزه وتهتز قليلاً بعد الهبوط أو التوقف
 const G=walk?(GAIT[mood]||GAIT.happy):null,swE=walk?gaitSw(G,st,s):0;
 const bodyY=τ=>walk?-Math.abs(Math.cos(gaitHold(G,gaitPhase(G,st,s,τ,seed))))*G.B:hopState(action,{...st,bt:st.bt!=null?st.bt-(t-τ):undefined},τ,seed).dy;
 const y0=bodyY(t),lag=clamp((y0-springAt(bodyY,t,{stiffness:140,damping:7}))/55,-1.4,1.4),air=clamp(-hs.dy/140,0,1);
 const lagX=st.xAt?clamp((st.xAt(t)-springAt(st.xAt,t,{stiffness:90,damping:9}))/70,-1.2,1.2)*(st.face||1):0;
 const ph2=walk?gaitPhase(G,st,s,t,seed):t*TAU*1.7+seed,BTm=st.bt??t,bp=st.beat?TAU*BTm/st.beat:t*TAU*1.6;
 let dy=hs.dy,sq=hs.sq,tilt=0,sway=0,fc=st.face||1,spinX=1;
 if(!JUMPY.includes(action)){sq=1+Math.sin(t*2.6+seed)*.022;sway=Math.sin(t*.9+seed)*5}
 if(walk){const pc=Math.abs(Math.cos(gaitHold(G,ph2)));dy=-pc*G.B;sq=1+(pc-.5)*G.sq;tilt=G.lean;sway=0}  // الحوض أعلى عند العبور وأخفض عند الملامسة
 const gest=action==='idle'?(MOOD_GEST[mood]||'idle'):action;
 if(gest==='fists')dy-=Math.max(0,Math.sin(t*7+seed))*6;
 if(mood==='laugh')dy-=Math.abs(Math.sin(t*9+seed))*12;
 if(action==='spin'){const per=st.beat?st.beat*4:1.6,u=(((BTm/per)%1)+1)%1,cz=Math.cos(spinAngle(u));fc*=cz>=0?1:-1;spinX=.5+.5*Math.abs(cz);dy-=Math.abs(Math.sin(spinAngle(u)))*14}
 const speak=st.speaking?1:0,listen=st.listening&&!speak?1:0;
 const go={t,bp,beat:st.beat,walk,ph2,air,arm:G?G.arm:1},enter=gestureEnter(clamp((t-.05)/.5));
 const hands=[-1,1].map(sx=>{let g_=gest;if(sx>0&&st.hold&&!['wave','point','clap','arms_up','hug','spin','cheer'].includes(gest))g_='hold';
  const r=handTarget('idle',sx,go),tg=handTarget(g_,sx,go);let hx=r[0]+(tg[0]-r[0])*enter,hy=r[1]+(tg[1]-r[1])*enter;
  if(sx>0&&speak&&g_==='idle'){const e=.55+.45*Math.sin(t*2.3+seed);hx+=(160-hx)*e*.8;hy+=(-205-hy)*e*.8}  // إيماءة الكلام
  return[hx,hy]});
 // الجسد يشارك في الإيماءة (درس مراجعة الشخصيات ١): كانت الذراع وحدها تتحرك والجسد واقف كتمثال
 {const e=enter;if(gest==='wave'){const w=Math.sin(st.beat?bp:t*11);tilt-=(.05+.015*w)*e;dy-=Math.abs(w)*4*e}
  else if(gest==='clap'){const k=Math.abs(Math.cos(st.beat?bp/2:t*TAU*1.4));dy+=Math.pow(1-k,3)*9*e;sq-=Math.pow(1-k,3)*.025*e}
  else if(gest==='arms_up'){sq+=(.035+.012*Math.sin(bp))*e;dy-=(5+4*Math.sin(bp))*e}
  else if(gest==='point'){const n=Math.sin(t*3.2+seed);tilt+=(.07+.02*n)*e;sway+=(8+5*n)*e}
  else if(gest==='hug'){const r=Math.sin(t*2.4+seed);tilt+=r*.05*e;sway+=r*9*e;sq-=.02*e}
  else if(gest==='scrub'){const k=Math.sin(st.beat?bp:t*TAU*1.1);tilt+=(.14+.04*k)*e;dy+=(9+3*Math.abs(k))*e;sq-=.06*e;sway+=k*9*e}}   // الجذع ينحني نحو الأرض ويتمايل مع الكنس
 if(c.kind==='star'){starChar(c,st,t,seed,{fc,spinX,dy,sq,speak,listen,gest,bp,enter});return}
 const P_=PAL[c.kind]||PAL.rabbit,{base,shade,inner,line}=P_;
 const LEG=c.kind==='bear'?22:26;
 LS=fc<0?-1:1;el(x+sway*s-18*s,y+8,124*s*(1+Math.min(0,dy)/500),24*s,'rgba(40,30,80,.18)');
 g.save();g.translate(x+sway*s,y+dy*s);g.scale(fc*spinX,1);g.scale(s*(2-sq),s*sq);g.rotate(tilt);
 const parts=[],add=(id,path,o={})=>parts.push({id,path,fill:o.fill||base,shade:o.shade===false?null:(o.shadeCol||shade),off:o.off||[7,8],...o});
 // ---- الذيل
 if(c.kind==='cat'){const tx=168+Math.sin(t*(walk?6:3))*(walk?40:30)+lag*30-lagX*45,ty=-200-LEG+lag*70;
  const tl=limbPath([62,-70-LEG],[tx,ty],[1,-.4],40,17,13);add('tail',tl.path,{off:[6,6],deco:()=>{g.save();g.clip(tl.path);g.strokeStyle=shade;g.lineWidth=9;for(const k of [.5,.72]){const qx=62+(tx-62)*k+18*Math.sin(k*Math.PI),qy=-70-LEG+(ty+70+LEG)*k;g.beginPath();g.arc(qx,qy,15,0,Math.PI);g.stroke()}g.restore()}});
  add('tailtip',ell2(tx,ty,14,14),{fill:'#fff4e2',shade:false,under:['tail']})}
 else if(c.kind==='rabbit')add('tail',ell2(-88,-58-LEG,25,23),{fill:'#ffffff',off:[5,5]});
 // ---- الساقان والقدمان (القدم ثابتة على الأرض حين ينخفض الجسد)
 const baseY=dy>=0||walk?-dy/sq:Math.min(10,-dy/sq*.06)+8*air;  // في المشي القدم المرتكزة ثابتة على الأرض
 let f1=[-44,baseY],f2=[44,baseY],lift=[0,0];
 if(walk){const a1=footRel(ph2,swE,G.lift),a2=footRel(ph2+Math.PI,swE,G.lift);lift=[a1[1],a2[1]];f1=[-44+a1[0],baseY-lift[0]];f2=[44+a2[0],baseY-lift[1]]}
 [[f1,-1,lift[0]],[f2,1,lift[1]]].forEach(([f,sx,lf],k)=>{
  const lg=limbPath([sx*38,-40-LEG],[f[0]+sx*2,f[1]-26],[sx,0],8,c.kind==='bear'?27:24,c.kind==='bear'?22:19);add('leg'+k,lg.path,{off:[5,6]});
  const fx=f[0]+(c.kind==='rabbit'?12:8),fy=f[1]-17,fm=new DOMMatrix().translate(fx,fy).rotate(-lf/24*20);
  if(LAYOUT.feet){const M=g.getTransform(),q=(LAYOUT.cam?LAYOUT.cam.inverse().multiply(M):M).transformPoint(new DOMPoint(f[0],f[1]));LAYOUT.feet.push({who:CUR_WHO,k,x:q.x,y:q.y,lift:lf})}
  add('foot'+k,xf(ell2(0,0,c.kind==='rabbit'?54:44,22),fm),{off:[6,7],hi:null,deco:c.kind==='rabbit'?null:()=>{g.save();g.transform(fm.a,fm.b,fm.c,fm.d,fm.e,fm.f);g.strokeStyle=line;g.globalAlpha=.6;g.lineWidth=3.5;for(const k2 of [14,26]){g.beginPath();g.moveTo(k2,-4);g.lineTo(k2+2,10);g.stroke()}g.restore()}})});
 // ---- الجذع (كمثرى) والبطن والوشاح
 const tor=new Path2D();tor.moveTo(0,-196);tor.bezierCurveTo(58,-196,84,-156,92,-104);tor.bezierCurveTo(101,-46,72,-4,0,-4);tor.bezierCurveTo(-72,-4,-101,-46,-92,-104);tor.bezierCurveTo(-84,-156,-58,-196,0,-196);tor.closePath();
 tor.cs=[[[0,-196],...cbz([0,-196],[58,-196],[84,-156],[92,-104]),...cbz([92,-104],[101,-46],[72,-4],[0,-4]),...cbz([0,-4],[-72,-4],[-101,-46],[-92,-104]),...cbz([-92,-104],[-84,-156],[-58,-196],[0,-196]).slice(0,-1)]];
 const torso=xf(tor,new DOMMatrix().translate(0,-LEG));
 add('torso',torso,{off:[24,20],hi:[-40,-150-LEG,20,32,.35],deco:()=>{
  g.save();g.clip(torso);const bc=c.kind==='rabbit'?'#ffffff':inner,bw=c.kind==='bear'?64:57;el(0,-78-LEG,bw,66,bc);
  if(c.kind!=='bear')for(const [u,v,r] of [[-30,-130,17],[0,-140,19],[30,-130,17]])el(u,v-LEG,r,r,bc);   // حافة فرو متموّجة أعلى الصدر
  g.restore();
  if(c.acc==='belly')el(0,-70-LEG,6,6,'rgba(80,45,25,.55)');
  if(c.scarf){const sy=-198-LEG;g.fillStyle=c.scarf;g.strokeStyle='rgba(30,10,40,.35)';g.lineWidth=4;g.beginPath();g.roundRect(-76,sy,152,36,18);g.fill();g.stroke();
   g.beginPath();g.roundRect(24,sy+14,32,80+Math.sin(t*(walk?9:4))*(walk?16:6)-lag*22+Math.abs(lagX)*10,14);g.fill();g.stroke();
   g.fillStyle='rgba(255,255,255,.25)';g.beginPath();g.roundRect(-60,sy+6,100,8,4);g.fill()}}});
 // ---- الذراعان: الكتف يرتفع مع اليد، واليد تتأخر قليلاً عن حركة الجسد
 const front=['think','wipe','cheeks','clap'].includes(gest);
 const armPart=(sx,h)=>{const hx=sx*h[0],hy=h[1]+lag*46-LEG,raise=clamp((-h[1]-180)/160,0,1),S=[sx*(62+raise*5),-150-raise*16-LEG];
  const lm=limbPath(S,[hx,hy],[sx,.35],gest==='akimbo'?46:gest==='fists'?22:14,c.kind==='bear'?20:17,c.kind==='bear'?15:13);
  add('arm'+sx,lm.path,{off:[5,6],skip:[S[0],S[1],30],under:['torso','head','ear-1','ear1','leg0','leg1','foot0','foot1','tail']});
  if(LAYOUT.hands){const M=g.getTransform(),q=(LAYOUT.cam?LAYOUT.cam.inverse().multiply(M):M).transformPoint(new DOMPoint(hx,hy));LAYOUT.hands.push({who:CUR_WHO,sx,x:q.x,y:q.y})}
  const hp=handPath(hx,hy,Math.atan2(lm.end[1],lm.end[0]),handPose(gest,sx,!!st.hold&&sx>0,speak),sx,c.kind==='bear'?1.32:1.22);
  add('hand'+sx,hp.path,{off:[4,5]})};
 if(!front)[-1,1].forEach((sx,k)=>armPart(sx,hands[k]));
 // ---- الرأس
 const nod=speak*Math.sin(t*6.5+seed)*.035+listen*Math.max(0,Math.sin(t*2.4+seed))*.05;
 const hr=Math.sin(t*1.8+seed)*.04+(mood==='sad'||mood==='crying'?.08:0)+(mood==='shy'?.09:0)+(mood==='worried'?-.04:0)+(mood==='proud'?-.1:0)+(mood==='angry'?.05:0)+(gest==='think'?.12:0)+(gest==='scrub'?.1:0)+lk*.04-lag*.06;
 const Mh=new DOMMatrix().translate(0,-292-LEG).rotate(hr*180/Math.PI).translate(0,nod*120);
 for(const sx of [-1,1]){
  if(c.kind==='rabbit'){const droop=mood==='sad'||mood==='crying'?.9:.17,a_=sx*(droop+Math.sin(walk?t*9+sx:t*2.3+sx)*(walk?.12:.05)+lag*.45-lagX*.3);
   const me=Mh.translate(sx*55,-90).rotate(a_*180/Math.PI);add('ear'+sx,xf(ell2(0,-100,36,124),me),{off:[6,8],m:me,deco:()=>el(0,-96,17,90,inner)})}
  else if(c.kind==='cat'){const q=new Path2D();q.moveTo(sx*120,-20);q.quadraticCurveTo(sx*128,-150,sx*112,-170);q.quadraticCurveTo(sx*80,-150,sx*28,-112);q.closePath();q.cs=[[[sx*120,-20],...qbz([sx*120,-20],[sx*128,-150],[sx*112,-170]),...qbz([sx*112,-170],[sx*80,-150],[sx*28,-112])]];
   add('ear'+sx,xf(q,Mh),{off:[5,6],m:Mh,deco:()=>{g.beginPath();g.moveTo(sx*104,-58);g.quadraticCurveTo(sx*108,-130,sx*100,-142);g.quadraticCurveTo(sx*80,-128,sx*58,-104);g.closePath();g.fillStyle=inner;g.fill()}})}
  else add('ear'+sx,xf(ell2(sx*98,-92,46,46),Mh),{off:[6,6],m:Mh,deco:()=>el(sx*98,-90,24,24,inner)})}
 // صورة ظلية مميزة: الأرنب بخدّين ممتلئين، القطة بخصلتي فرو على الجانبين، الدب رأس أعرض وأكثر استدارة
 const headP=(()=>{if(c.kind==='rabbit'){const p=ell2(0,-8,130,120);join(p,ell2(-90,46,54,46));join(p,ell2(90,46,54,46));return p}
  if(c.kind==='cat'){const p=ell2(0,-4,138,118);for(const sx of [-1,1]){let pts=[[118,-6],[166,20],[134,36],[162,62],[116,78],[92,60]];if(sx<0)pts=pts.reverse();join(p,polyC(pts.map(([u,v])=>[sx*u,v])))}return p}
  return ell2(0,2,146,126)})();
 add('head',xf(headP,Mh),{off:[22,18],m:Mh,hi:null,deco:()=>{
  g.save();g.clip(headP);el(LS*58,-62,40,22,'rgba(255,255,255,.4)',LS*.5);
  if(c.kind==='cat'){g.fillStyle=shade;for(const [k,l] of [[-26,34],[0,44],[26,34]]){g.beginPath();g.moveTo(k-9,-124);g.quadraticCurveTo(k,-124+l*1.2,k+9,-124);g.fill()}}
  g.restore();
  if(c.acc==='tuft'){g.strokeStyle=line;g.lineWidth=6;for(const k of [-1,0,1]){g.beginPath();g.moveTo(k*14,-118);g.quadraticCurveTo(k*30+8,-150,k*22+16,-160);g.stroke()}}
  if(c.kind==='bear'){el(lk*22,46,76,54,inner);el(lk*22+LS*22,30,22,10,'rgba(255,255,255,.35)',LS*.3)}
  else if(c.kind==='cat'){el(lk*22-30,46,40,34,inner);el(lk*22+30,46,40,34,inner)}
  face(mood,t,st.talk,seed,lk,c.kind==='rabbit'?'#ff7ba5':'#4a2033',st.vis,{lashes:c.acc==='lashes'||c.acc==='flower',kind:c.kind,visM:st.visM});
  if(c.kind==='cat'){g.strokeStyle='rgba(90,40,10,.5)';g.lineWidth=3.5;for(const sx of [-1,1])for(const k of [-1,0,1]){g.beginPath();g.moveTo(lk*22+sx*70,40+k*10);g.lineTo(lk*22+sx*126,30+k*18);g.stroke()}}
  if(c.acc==='flower'){g.save();g.translate(-78,-118);for(let k=0;k<5;k++){const a_=k*TAU/5;el(Math.cos(a_)*15,Math.sin(a_)*15,12,12,'#ff8fc8')}el(0,0,10,10,'#ffd43b');g.restore()}
  if(mood==='sad'){const k=(t*.8+seed)%1;el(-62,25+k*55,8,12,'rgba(110,190,255,'+(1-k)+')')}}});
 if(front)[-1,1].forEach((sx,k)=>armPart(sx,hands[k]));
 // الخطوط الداخلية للرأس فوق الجذع لا تُرسم عند الرقبة (الوشاح يغطيها)
 drawParts(parts,line);
 g.restore();
  const H1=hands[1];st.hand=[x+sway*s+fc*spinX*s*(2-sq)*H1[0],y+dy*s+s*sq*(H1[1]+lag*46-LEG)];
}
// النجمتان: حدّ مزدوج، تظليل، ولمعة تلمع حولها نجوم صغيرة، وماما برموش
// إيماءات النجمة (مراجعة الشخصيات ٢): لا أذرع لها، فالجسد كله يومئ — تتأرجح للتلويح، تنطّ للتصفيق، ترتفع وتتمدد
// لرفع الذراعين والهتاف، تميل نحو ما تشير إليه، وتتمايل في العناق. كانت قبلها تطفو فقط (life ≈ 1.0 في كل إيماءة)
function starGesture(gest,t,seed,o,beat){
 const e=o.enter??1,bp=o.bp??t*TAU*1.6,fc=o.fc||1;let dy=0,rot=0,sx=0,sq=1;
 if(gest==='wave'){const w=Math.sin(beat?bp:t*11);rot=w*.22*e;dy=-Math.abs(w)*14*e}
 else if(gest==='clap'){const k=Math.pow(1-Math.abs(Math.cos(beat?bp/2:t*TAU*1.4)),3);dy=k*22*e;sq=1-k*.09*e}
 else if(gest==='arms_up'||gest==='cheer'){dy=-(16+12*Math.sin(bp))*e;sq=1+(.05+.02*Math.sin(bp))*e}
 else if(gest==='point'){const n=Math.sin(t*3.2+seed);rot=fc*(.18+.06*n)*e;sx=fc*(34+24*n)*e;dy=-12*n*e}
 else if(gest==='hug'){const r=Math.sin(t*2.4+seed);rot=r*.18*e;sx=r*42*e;dy=-Math.abs(r)*8*e;sq=1-.02*e}
 else if(gest==='think'){rot=-.12*e;dy=4*e}
 else if(gest==='shy'){rot=.1*e;sq=1-.05*e}
 else if(gest==='scrub'){const k=Math.sin(beat?bp:t*TAU*1.1);rot=k*.2*e;sx=k*30*e;dy=(14+4*Math.abs(k))*e;sq=1-.06*e}
 return{dy,rot,sx,sq}}
function starChar(c,st,t,seed,o){
 const {x:x0,y,mood}=st,s=c.scale||1,G=starGesture(o.gest,t,seed,o,st.beat),x=x0+G.sx*s,fy=y-200+Math.sin(t*2+seed)*22+o.dy+G.dy*s;
 st.hand=[x+o.fc*150*s,fy+40*s];glow(x,fy,260*s,mood==='sad'?'rgba(190,200,255,.4)':'rgba(255,235,120,.75)');
 g.save();g.translate(x,fy);g.scale(s*o.spinX*(2-o.sq)*(2-G.sq),s*o.sq*G.sq);g.rotate(Math.sin(t*1.7)*.09+(st.moving?o.fc*.18:0)+o.speak*Math.sin(t*6)*.04+G.rot);
 // النجمة بنفس أسلوب بقية الشخصيات: لون مسطح، ظل ملوّن حاد، حدّ خارجي بالسماكة نفسها، رؤوس مستديرة
 g.lineJoin='round';star(0,0,165,92);g.lineWidth=46+OW*2;g.strokeStyle='#b8730a';g.stroke();g.lineWidth=46;g.strokeStyle='#ffd23f';g.stroke();g.fillStyle='#ffd23f';g.fill();
 const ls=1;g.save();star(0,0,165,92);g.clip();el(-ls*78,96,150,118,'#f6b12d');g.restore();el(ls*62,-72,36,18,'rgba(255,255,255,.5)',-ls*-.6);
 if(c.acc==='sparkle')for(let i=0;i<4;i++){const a=t*1.2+i*TAU/4,r=215;g.save();g.translate(Math.cos(a)*r,Math.sin(a)*r*.6);star(0,0,16,6);g.fillStyle='#fff7b0';g.fill();g.restore()}
 g.scale(.8,.8);face(mood,t,st.talk,seed,(st.look||0)*.6,null,st.vis,{lashes:c.acc==='lashes',kind:'star',visM:st.visM});g.restore()}
// ---------- الأغراض: طائرة ورقية، كرة، فانوس، فنجان، مظلة، فرشاة أسنان، بالون
function prop(kind,x,y,s,t,o={}){
 g.save();g.translate(x,y);g.scale(s,s);if(IN_PROPS){const M=g.getTransform();const UP=kind==='umbrella'&&o.held_by?UMB_UP*Math.hypot(M.a,M.b):0;LAYOUT.props.push({kind,held_by:o.held_by||null,x:M.e,y:M.f-UP,r:(kind==='sandcastle'?190*(.45+.55*(o.lev??1)):kind==='plant'?50+120*(o.lev??1):kind==='apple'?75:kind==='umbrella'?(o.held_by?165:150):70)*Math.hypot(M.a,M.b)})}g.lineJoin='round';g.lineCap='round';
 if(kind==='kite'){const sw=Math.sin(t*2.1)*.16;g.rotate(sw);
  const Q=[['#ff4d6d',[0,-95],[-70,0]],['#ffd43b',[0,-95],[70,0]],['#3a86ff',[0,125],[-70,0]],['#8ac926',[0,125],[70,0]]];
  for(const [c,a,b] of Q){g.beginPath();g.moveTo(0,0);g.lineTo(...a);g.lineTo(...b);g.closePath();g.fillStyle=c;g.fill()}
  g.strokeStyle='#5c3b1e';g.lineWidth=6;g.beginPath();g.moveTo(0,-95);g.lineTo(0,125);g.moveTo(-70,0);g.lineTo(70,0);g.stroke();
  g.strokeStyle='#ff9f43';g.lineWidth=4;g.beginPath();g.moveTo(0,125);for(let k=1;k<=12;k++)g.lineTo(Math.sin(t*4+k*.8)*18*k/6,125+k*16);g.stroke();
  for(const k of [4,8,12]){const bx=Math.sin(t*4+k*.8)*18*k/6,by=125+k*16;el(bx-10,by,11,6,'#ff4d6d',.5);el(bx+10,by,11,6,'#ff4d6d',-.5)}}
 else if(kind==='ball'){g.rotate(t*2.5*(o.spin??1));const C=['#ff4d6d','#ffffff','#3a86ff','#ffffff','#ffd43b','#ffffff'];
  for(let i=0;i<6;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,58,i*TAU/6,(i+1)*TAU/6);g.closePath();g.fillStyle=C[i];g.fill()}
  el(0,0,14,14,'#ffffff');g.lineWidth=4;g.strokeStyle='rgba(0,0,0,.15)';g.beginPath();g.arc(0,0,58,0,TAU);g.stroke();el(-20,-24,12,8,'rgba(255,255,255,.6)')}
 else if(kind==='lantern'){// lev: 1 مضاء (الافتراضي)، 0 مطفأ؛ وبينهما يرتعش وهو يشتعل (ep008)
  const L=clamp(o.lev??1),fl=L<1&&L>0?.75+.25*Math.sin(t*37):1;if(L>0)glow(0,10,150+50*L,'rgba(255,200,80,'+((.45+.15*Math.sin(t*3))*L*fl)+')');
  g.strokeStyle='#b8860b';g.lineWidth=6;g.beginPath();g.arc(0,-92,16,Math.PI,TAU);g.stroke();
  g.fillStyle='#c9a227';g.beginPath();g.moveTo(-40,-70);g.lineTo(40,-70);g.lineTo(26,-90);g.lineTo(-26,-90);g.closePath();g.fill();
  // درس ep008: أربعة ألواح ملوّنة بين خمسة قضبان = 8 خطوط متباينة؛ في لقطة قريبة يتأرجح فيها الفانوس رآها IRIS
  // «نمطاً متكرراً» خطراً. زجاج واحد دافئ بضلع في الوسط، والألوان جواهر صغيرة على الإطار
  const mix=(a,b)=>'rgb('+[0,1,2].map(k=>Math.round(a[k]+(b[k]-a[k])*L)).join(',')+')';
  const gl=g.createLinearGradient(-40,0,40,0);gl.addColorStop(0,mix([120,104,80],[255,204,110]));gl.addColorStop(.5,mix([150,132,104],[255,244,196]));gl.addColorStop(1,mix([120,104,80],[255,204,110]));
  g.fillStyle=gl;g.beginPath();g.moveTo(-40,-70);g.lineTo(40,-70);g.lineTo(28,40);g.lineTo(-28,40);g.closePath();g.fill();
  if(L>0){g.globalAlpha=L*fl;g.fillStyle='#ff9f43';g.beginPath();g.moveTo(0,-38);g.quadraticCurveTo(16,-8,0,6);g.quadraticCurveTo(-16,-8,0,-38);g.fill();el(0,-6,6,9,'#fff3c4');g.globalAlpha=1}
  g.strokeStyle='#c9a227';g.lineWidth=6;g.lineJoin='round';g.beginPath();g.moveTo(-40,-70);g.lineTo(40,-70);g.lineTo(28,40);g.lineTo(-28,40);g.closePath();g.stroke();
  g.lineWidth=4;g.beginPath();g.moveTo(0,-70);g.lineTo(0,-44);g.moveTo(0,14);g.lineTo(0,40);g.stroke();
  ['#ff6b6b','#4dabf7','#69db7c'].forEach((c,i)=>el(-22+i*22,-79,5,5,c));
  g.fillStyle='#c9a227';g.beginPath();g.moveTo(-30,40);g.lineTo(30,40);g.lineTo(0,74);g.closePath();g.fill();if(L>0)glow(0,-10,46,'rgba(255,245,200,'+(.8*L*fl)+')')}
 else if(kind==='cup'){el(0,30,52,12,'#e9ecef');g.fillStyle='#ffffff';g.beginPath();g.moveTo(-34,-20);g.lineTo(34,-20);g.quadraticCurveTo(30,26,0,28);g.quadraticCurveTo(-30,26,-34,-20);g.fill();
  g.strokeStyle='#4dabf7';g.lineWidth=6;g.beginPath();g.moveTo(-30,-6);g.lineTo(30,-6);g.stroke();g.strokeStyle='#ffffff';g.lineWidth=9;g.beginPath();g.arc(40,2,14,-1.3,1.3);g.stroke();el(0,-20,34,7,'#8a5433')}
 else if(kind==='umbrella'){// محمولة: اليد على المقبض والمظلة فوق الرأس (درس ep007: كانت عند الوجه كالمروحة)
  const held=!!o.held_by,top=held?-UMB_UP:-10,R=held?165:140,bot=held?60:150;
  g.strokeStyle='#5c3b1e';g.lineWidth=8;g.beginPath();g.moveTo(0,top);g.lineTo(0,bot);g.arc(-16,bot,16,0,Math.PI);g.stroke();
  const C=['#ff4d6d','#ffd43b','#3a86ff','#8ac926','#b197fc'];for(let i=0;i<5;i++){g.beginPath();g.moveTo(0,top);g.arc(0,top,R,Math.PI+i*Math.PI/5,Math.PI+(i+1)*Math.PI/5);g.closePath();g.fillStyle=C[i];g.fill()}
  g.strokeStyle='rgba(60,30,90,.35)';g.lineWidth=4;g.beginPath();for(let i=0;i<=5;i++){const q=Math.PI+i*Math.PI/5;g.moveTo(0,top);g.lineTo(Math.cos(q)*R,top+Math.sin(q)*R)}g.stroke()}
 else if(kind==='toothbrush'){g.rotate(-.5+Math.sin(t*12)*(o.brush?0.25:0));g.fillStyle='#4dabf7';g.beginPath();g.roundRect(-10,-10,20,120,10);g.fill();g.fillStyle='#ffffff';g.fillRect(-12,-48,24,40);g.fillStyle='#a5d8ff';for(let k=0;k<5;k++)g.fillRect(-12+k*5,-48,3,40)}
 else if(kind==='apple'){// تفاحة (أو فاكهة مستديرة بلون color): الفاكهة الحمراء في حلقة ألوان السوق
  const c=o.color||'#e03131';g.save();g.scale(1.5,1.5);g.strokeStyle='#6b4226';g.lineWidth=7;g.lineCap='round';g.beginPath();g.moveTo(0,-34);g.quadraticCurveTo(4,-52,12,-58);g.stroke();
  g.fillStyle='#40c057';g.beginPath();g.ellipse(22,-50,16,8,-.5,0,TAU);g.fill();
  g.fillStyle=rad(-14,-12,60,'#ffffff',c);g.beginPath();g.moveTo(0,-30);g.bezierCurveTo(28,-46,52,-22,44,8);g.bezierCurveTo(38,40,14,48,0,40);g.bezierCurveTo(-14,48,-38,40,-44,8);g.bezierCurveTo(-52,-22,-28,-46,0,-30);g.fill();
  g.strokeStyle='rgba(0,0,0,.18)';g.lineWidth=4;g.stroke();el(-18,-14,9,13,'rgba(255,255,255,.55)');g.restore()}
 else if(kind==='sandcastle'){// قلعة رملية: lev من 0 (كومة رمل بعد الموجة) إلى 1 (قلعة كاملة بعلم أزرق)
  const L=clamp(o.lev??1),S='#f3d28e',D='#dcae62',E='#b98a42';g.lineWidth=5;g.strokeStyle=E;
  el(0,14,190,26,'rgba(120,80,30,.16)');
  g.fillStyle=S;g.beginPath();g.ellipse(0,6,120+70*(1-L),22+40*(1-L),0,Math.PI,TAU);g.closePath();g.fill();g.stroke();
  for(const [bx,br] of [[-70,26],[10,34],[80,22]])if(L<.7){g.beginPath();g.ellipse(bx,-14*(1-L),br*(1.2-L),br*(1-L)*.8,0,Math.PI,TAU);g.fill();g.stroke()}
  if(L>.06){g.save();g.scale(1,L);
   const block=(x0,y0,w,h,n)=>{g.fillStyle=S;g.beginPath();g.roundRect(x0,y0,w,h,10);g.fill();g.stroke();
    for(let i=0;i<n;i++){const mx=x0+4+i*(w-8)/n+(w-8)/n*.18;g.beginPath();g.roundRect(mx,y0-22,(w-8)/n*.64,26,5);g.fill();g.stroke()}};
   block(-92,-120,184,128,5);block(-138,-186,56,194,2);block(82,-186,56,194,2);block(-34,-258,68,150,2);
   g.fillStyle=D;g.beginPath();g.moveTo(-24,8);g.lineTo(-24,-36);g.arc(0,-36,24,Math.PI,TAU);g.lineTo(24,8);g.closePath();g.fill();
   for(const [wx,wy] of [[-110,-140],[110,-140],[0,-215]]){g.beginPath();g.moveTo(wx-8,wy+14);g.lineTo(wx-8,wy);g.arc(wx,wy,8,Math.PI,TAU);g.lineTo(wx+8,wy+14);g.closePath();g.fill()}
   g.fillStyle=E;g.globalAlpha=.5;for(let i=0;i<26;i++){const px=-130+rnd(i+300)*260,py=-170+rnd(i+330)*170;if(Math.abs(px)<100||py>-110)el(px,py,3,3,E)}g.globalAlpha=1;
   const fx=0,fy=-280,wv=Math.sin(t*5)*8;g.strokeStyle='#6b4226';g.lineWidth=6;g.beginPath();g.moveTo(fx,fy+30);g.lineTo(fx,fy-60);g.stroke();
   g.fillStyle=o.color||'#3a86ff';g.beginPath();g.moveTo(fx,fy-60);g.quadraticCurveTo(fx+34,fy-56+wv,fx+64,fy-44+wv);g.quadraticCurveTo(fx+34,fy-34-wv,fx,fy-30);g.closePath();g.fill();
   g.restore()}}
 else if(kind==='plant'){// نبتة تنمو (ep007): lev 0 بذرة في التراب، .3 برعم بورقتين، .65 ساق وبرعم مغلق، 1 زهرة متفتحة
  const L=clamp(o.lev??1),G='#4caf50',GD='#2e7d32',sw=Math.sin(t*2.2)*4*L,c=o.color||'#ff7aa8';
  el(0,10,92,18,'rgba(60,35,15,.18)');
  g.fillStyle='#8d5a32';g.strokeStyle='#5d3a1d';g.lineWidth=5;g.beginPath();g.ellipse(0,6,78,26,0,Math.PI,TAU);g.closePath();g.fill();g.stroke();
  for(let i=0;i<7;i++)el(-50+i*17,-4-rnd(i+410)*10,4,3,'#6b4226');
  if(L<.12){el(0,-8,11,8,'#c58b4a');el(-3,-10,4,3,'rgba(255,255,255,.5)')}
  else{const H=40+250*clamp((L-.1)/.9),top=-H,tx=sw;
   g.strokeStyle=GD;g.lineWidth=9;g.beginPath();g.moveTo(0,-2);g.quadraticCurveTo(tx*.4+6,top*.55,tx,top);g.stroke();
   g.strokeStyle=G;g.lineWidth=5;g.stroke();
   const leaf=(lx,ly,ang,k)=>{g.save();g.translate(lx,ly);g.rotate(ang);g.scale(k,k);g.fillStyle=G;g.strokeStyle=GD;g.lineWidth=4;
    g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(26,-24,58,0);g.quadraticCurveTo(26,20,0,0);g.closePath();g.fill();g.stroke();
    g.strokeStyle='rgba(255,255,255,.35)';g.lineWidth=2;g.beginPath();g.moveTo(6,0);g.lineTo(46,0);g.stroke();g.restore()};
   const lk=clamp((L-.1)/.25);leaf(tx*.3,top*.35,-.5+sw*.01,.6+.5*lk);leaf(tx*.3,top*.35,Math.PI+.5+sw*.01,.6+.5*lk);
   if(L>.45)leaf(tx*.7,top*.7,-.3,.8*clamp((L-.45)/.2));
   if(L>.55){const k=clamp((L-.55)/.45),open=clamp((L-.8)/.2);g.save();g.translate(tx,top);
    if(open<=0){g.fillStyle=c;g.strokeStyle='#d6336c';g.lineWidth=4;g.beginPath();g.ellipse(0,-16*k,14+6*k,24*k+6,0,0,TAU);g.fill();g.stroke();
     g.fillStyle=G;g.beginPath();g.moveTo(-16,0);g.quadraticCurveTo(0,-26*k,16,0);g.closePath();g.fill()}
    else{for(let i=0;i<6;i++){g.save();g.rotate(i*TAU/6+t*.2);g.fillStyle=c;g.strokeStyle='#d6336c';g.lineWidth=4;
      g.beginPath();g.ellipse(0,-30*open-8,18+8*open,30*open+8,0,0,TAU);g.fill();g.stroke();g.restore()}
     el(0,0,22+6*open,22+6*open,rad(-6,-6,28,'#fff3b0','#ffc93c'));g.strokeStyle='#e0a100';g.lineWidth=4;g.beginPath();g.arc(0,0,22+6*open,0,TAU);g.stroke();
     el(-8,-6,4,5,'#5c3b1e');el(8,-6,4,5,'#5c3b1e');g.strokeStyle='#5c3b1e';g.lineWidth=3;g.beginPath();g.arc(0,2,8,.2,Math.PI-.2);g.stroke()}
    g.restore()}}}
 else if(kind==='bucket'){// دلو الرمل (أزرق افتراضياً: لون الحلقة)
  const c=o.color||'#3a86ff';g.strokeStyle='#495057';g.lineWidth=6;g.beginPath();g.arc(0,-40,56,Math.PI*1.08,Math.PI*1.92);g.stroke();
  g.fillStyle=lin(-50,40,c,c);g.beginPath();g.moveTo(-58,-44);g.lineTo(58,-44);g.lineTo(44,44);g.quadraticCurveTo(0,54,-44,44);g.closePath();g.fill();
  g.strokeStyle='rgba(0,0,0,.2)';g.lineWidth=5;g.stroke();g.fillStyle='rgba(255,255,255,.85)';g.fillRect(-54,-12,108,12);
  el(0,-44,58,12,'#2f6fd6');el(0,-46,50,8,'#f3d28e');el(-30,-4,6,20,'rgba(255,255,255,.4)')}
 else if(kind==='balloon'){const c=o.color||'#ff4d6d';g.strokeStyle='#666';g.lineWidth=3;g.beginPath();g.moveTo(0,70);g.quadraticCurveTo(Math.sin(t*2)*14,120,0,170);g.stroke();el(0,0,52,66,rad(0,0,66,'#ffffff',c));g.beginPath();g.moveTo(-8,64);g.lineTo(8,64);g.lineTo(0,74);g.closePath();g.fillStyle=c;g.fill()}
 g.restore()}
const UMB_UP=300; // المظلة المحمولة: ارتفاع قبتها فوق اليد (بوحدات الغرض) لتعلو الرأس
function drawProps(sc,t,acts,story){
 const pp=t/sc.duration,move=ease(t/(sc.duration*.55));
 for(let o of sc.props||[]){
  const s=o.scale||1;let x=((o.from??o.x)+(o.x-(o.from??o.x))*move)*W,y=((o.yfrom??o.y??.6)+((o.y??.6)-(o.yfrom??o.y??.6))*move)*H;
  const h=o.held_by&&acts.find(q=>q.a.who===o.held_by);
  if(o.bounce)y-=Math.abs(Math.sin(t*4.2))*90*s;
  if(h&&h.hand&&!o.fly){x=h.hand[0];y=h.hand[1]-20*s}
  if(o.lfrom!=null){const k=o.at!=null?ease(clamp((pp-o.at)/.15)):ease(clamp(pp/.6));o={...o,lev:o.lfrom+((o.level??1)-o.lfrom)*k}}
  else if(o.level!=null)o={...o,lev:o.level};
  if(h&&h.hand&&o.fly){x+=Math.sin(t*.9)*40;y+=Math.cos(t*1.3)*25;g.strokeStyle='rgba(60,40,20,.8)';g.lineWidth=3;g.beginPath();g.moveTo(h.hand[0],h.hand[1]);g.quadraticCurveTo((h.hand[0]+x)/2,Math.max(h.hand[1],y)+60,x,y+110*s);g.stroke()}
  prop(o.kind,x,y,s,t,o)}}
function heart(x,y,s,c){g.save();g.translate(x,y);g.scale(s,s);g.beginPath();g.moveTo(0,10);g.bezierCurveTo(-30,-14,-14,-34,0,-16);g.bezierCurveTo(14,-34,30,-14,0,10);g.fillStyle=c;g.fill();g.restore()}
function effects(list,t,sc){
 const ex=r=>VL+r*(VR-VL),Y0=Math.min(120,VTOP+100);
 for(const f of list||[]){
  if(f==='wave'&&sc){// موجة تصعد على الشاطئ وتغطي الأقدام والقلعة ثم تنحسر (أوسطها عند منتصف اللقطة)
   const k=clamp((t/sc.duration-.3)/.4),reach=Math.sin(k*Math.PI),edge=840+reach*200,top=edge-70-60*reach;
   if(reach>.01){const wl=x=>edge+Math.sin(x*.02+t*4)*14;g.fillStyle='rgba(55,198,217,.6)';g.beginPath();g.moveTo(VL-60,top);
    for(let x=VL-60;x<=VR+60;x+=30)g.lineTo(x,top+Math.sin(x*.013+t*2)*10);
    for(let x=VR+60;x>=VL-60;x-=30)g.lineTo(x,wl(x));g.closePath();g.fill();
    g.strokeStyle='rgba(255,255,255,.95)';g.lineWidth=16;g.lineCap='round';g.beginPath();
    for(let x=VL-60;x<=VR+60;x+=30){const y=edge+Math.sin(x*.02+t*4)*14;x===VL-60?g.moveTo(x,y):g.lineTo(x,y)}g.stroke();
    for(let i=0;i<40;i++){const x=ex(rnd(i+500)),y=edge-rnd(i+540)*60*reach;el(x,y,6+rnd(i)*8,5+rnd(i)*5,'rgba(255,255,255,.85)')}}}
  if(f==='fireflies')for(let i=0;i<35;i++){const x=ex(rnd(i))+Math.sin(t*.8+i)*60,y=450+rnd(i+30)*500+Math.cos(t+i*2)*40;glow(x,y,22,'rgba(255,255,140,'+(.4+.5*Math.abs(Math.sin(t*2+i)))+')')}
  if(f==='rain'){g.fillStyle='rgba(35,45,90,.28)';g.fillRect(VL-50,VTOP-50,VR-VL+100,VBOT-VTOP+100);g.strokeStyle='rgba(200,225,255,.8)';g.lineWidth=3;g.lineCap='round';for(let i=0;i<170;i++){const y=(rnd(i+3)*H+t*(800+rnd(i+9)*400))%H,x=rnd(i)*W-y*.12;g.beginPath();g.moveTo(x,y);g.lineTo(x-12,y+50);g.stroke()}}
  if(f==='sparkles')for(let i=0;i<28;i++){const k=(t*.6+rnd(i))%1,x=ex(rnd(i+11)),y=Y0+rnd(i+22)*(820-Y0),r=Math.sin(k*Math.PI)*26;star(x,y,r,r*.25);g.fillStyle='#fff7b0';g.fill()}
  if(f==='hearts')for(let i=0;i<18;i++){const k=(t*.22+rnd(i))%1;g.globalAlpha=1-k;heart(ex(rnd(i+5))+Math.sin(t*2+i)*30,900-k*(900-Y0),1.2+rnd(i)*1.3,'#ff5c8a');g.globalAlpha=1}
  // من أداة المستخدم «خيال ستوديو» (khayal-studio): بتلات وثلج وشهاب، مهدّأة لعمر 2–5 (أبطأ وأقل عدداً، ولا ومضات)
  if(f==='petals')for(let i=0;i<46;i++){const span=VBOT-VTOP+160,k=((rnd(i+70)+t*(.035+rnd(i+71)*.045))%1),y=VTOP-80+k*span,x=ex(((rnd(i+72)*1.2+t*.02)%1.2)-.1)+Math.sin(t*1.2+i)*36,r=i<5?24:9+rnd(i+73)*8;
   g.save();g.translate(x,y);g.rotate(t*1.4+i);g.scale(1,.55+.45*Math.abs(Math.sin(t*1.7+i)));g.beginPath();g.moveTo(0,-r);g.quadraticCurveTo(r*.9,0,0,r);g.quadraticCurveTo(-r*.9,0,0,-r);g.fillStyle=['#ffc1da','#ff9ec4','#ffe0ec'][i%3];g.globalAlpha=.9;g.fill();g.restore()}
  if(f==='snow'){const span=VBOT-VTOP+40;for(let i=0;i<150;i++){const y=VTOP-20+(rnd(i+80)*span+t*(35+rnd(i+81)*55))%span,x=ex(rnd(i+82))+Math.sin(t*.9+i)*26,r=3+rnd(i+83)*rnd(i+84)*10;
   g.globalAlpha=.85;el(x,y,r,r,'#ffffff');g.globalAlpha=1}}
  if(f==='shooting_star'&&sc){const k=clamp((t-sc.duration*.25)/1.6);if(k>0&&k<1){const sy=(VERT?VTOP+120:40),x=ex(.18+k*.55),y=sy+k*230,a=Math.sin(k*Math.PI),q=g.createLinearGradient(x-240,y-100,x,y);
   q.addColorStop(0,'rgba(255,255,255,0)');q.addColorStop(1,'rgba(255,255,240,'+a+')');g.strokeStyle=q;g.lineWidth=7;g.lineCap='round';g.beginPath();g.moveTo(x-240,y-100);g.lineTo(x,y);g.stroke();
   glow(x,y,46,'rgba(255,250,215,'+(.85*a)+')');star(x,y,16*a+4,6*a+2);g.fillStyle='rgba(255,247,190,'+a+')';g.fill()}}
  if(f==='confetti')for(let i=0;i<150;i++){const sp=1300-Y0+120,y=((rnd(i)*sp+t*(150+rnd(i+1)*170))%sp)+Y0-220,x=ex(rnd(i+2))+Math.sin(t*2+i)*40;g.save();g.translate(x,y);g.rotate(t*3+i);g.fillStyle=`hsl(${i*47%360},90%,60%)`;g.fillRect(-10,-6,20,12*Math.abs(Math.sin(t*4+i))+2);g.restore()}
 }
}
const FONT='"Baloo Bhaijaan 2", "DejaVu Sans", sans-serif'; // Baloo Bhaijaan 2 (OFL) يُحمَّل من vendor/fonts في make.py
function wrap(text,max){const out=[];let line=[];for(const w of text.split(' ')){if(g.measureText([...line,w].join(' ')).width>max&&line.length){out.push(line);line=[w]}else line.push(w)}if(line.length)out.push(line);return out}
function caption(sc,t){
 if(!sc.text)return;g.save();g.direction='rtl';g.font='bold 52px '+FONT;g.textBaseline='middle';
 const lines=wrap(sc.text,VW-(VERT?220:420)),lh=80,bh=lines.length*lh+44,bw=Math.max(...lines.map(l=>g.measureText(l.join(' ')).width))+110,top=VERT?VH*.2:H-bh-34;
 const a=ease((t-.25)/.4);g.globalAlpha=a;g.translate(0,(1-a)*40);
 g.fillStyle='rgba(255,252,240,.95)';g.strokeStyle='#ff9f43';g.lineWidth=8;g.beginPath();g.roundRect((VW-bw)/2,top,bw,bh,44);g.fill();g.stroke();
 const n=sc.text.split(' ').length,cur=Math.floor((t-.6)/((sc.duration-1.8)/n));let i=0;
 lines.forEach((l,li)=>{const y=top+22+lh*li+lh/2,full=g.measureText(l.join(' ')).width;let right=VW/2+full/2;
  for(const w of l){const ww=g.measureText(w).width;g.textAlign='right';
   if(i===cur){g.fillStyle='#ffe066';g.beginPath();g.roundRect(right-ww-8,y-34,ww+16,70,16);g.fill()}
   g.fillStyle=i===cur?'#d6336c':'#2b2250';g.fillText(w,right,y);right-=ww+g.measureText(' ').width;i++}});
 g.restore();
}

function rainbow(t){const k=ease((t-.8)/3);if(k<=0)return;const cols=['#ff595e','#ff924c','#ffca3a','#8ac926','#1982c4','#6a4c93'];
 g.save();g.globalAlpha=.85;g.lineWidth=32;g.lineCap='butt';cols.forEach((c,i)=>{g.beginPath();g.arc(W/2,1010,820-i*32,Math.PI,Math.PI+Math.PI*k);g.strokeStyle=c;g.stroke()});g.restore()}
function icon(n){g.save();g.lineJoin='round';g.lineCap='round';
 if(n==='heart')heart(0,22,2.3,'#ff4d79');
 else if(n==='star'){star(0,2,58,27);g.fillStyle='#ffcf33';g.fill();g.lineWidth=6;g.strokeStyle='#ffb703';g.stroke()}
 else if(n==='house'){g.fillStyle='#ffd9a0';g.fillRect(-38,-6,76,58);g.fillStyle='#8a5433';g.fillRect(-9,20,18,32);g.fillStyle='#9bd7ff';g.fillRect(14,6,16,16);g.beginPath();g.moveTo(-54,-4);g.lineTo(0,-54);g.lineTo(54,-4);g.closePath();g.fillStyle='#e4572e';g.fill()}
 else if(n==='sun'){g.strokeStyle='#ffb703';g.lineWidth=9;for(let i=0;i<8;i++){const a=i*Math.PI/4;g.beginPath();g.moveTo(Math.cos(a)*38,Math.sin(a)*38);g.lineTo(Math.cos(a)*56,Math.sin(a)*56);g.stroke()}el(0,0,29,29,'#ffc933')}
 else if(n==='moon'){el(-4,0,42,42,'#f2c94c');el(16,-8,36,36,'#fff')}
 else if(n==='note'){el(-14,28,21,15,'#6c4ab6',-.4);g.fillStyle='#6c4ab6';g.fillRect(4,-46,9,76);g.beginPath();g.moveTo(11,-46);g.quadraticCurveTo(46,-34,36,-4);g.lineWidth=9;g.strokeStyle='#6c4ab6';g.stroke()}
 else if(n==='flower'){g.strokeStyle='#4caf50';g.lineWidth=8;g.beginPath();g.moveTo(0,10);g.lineTo(0,58);g.stroke();for(let i=0;i<5;i++){const a=i*Math.PI*2/5;el(Math.cos(a)*24,-8+Math.sin(a)*24,19,19,'#ff6fa5')}el(0,-8,15,15,'#ffd43b')}
 else if(n==='zzz'){g.fillStyle='#6c4ab6';g.textAlign='center';g.textBaseline='middle';g.font='bold 74px '+FONT;g.fillText('Z',-20,18);g.font='bold 50px '+FONT;g.fillText('z',24,-20);g.font='bold 34px '+FONT;g.fillText('z',48,-50)}
 else if(n==='gift'){g.fillStyle='#ff6b6b';g.fillRect(-40,-6,80,58);g.fillStyle='#ff8787';g.fillRect(-48,-24,96,22);g.fillStyle='#ffe066';g.fillRect(-8,-24,16,76);el(-17,-36,18,12,'#ffe066',-.5);el(17,-36,18,12,'#ffe066',.5)}
 else if(n==='cake'){g.fillStyle='#ffb3c6';g.fillRect(-48,18,96,38);g.fillStyle='#fff0c9';g.fillRect(-34,-8,68,28);g.fillStyle='#ff6fa5';for(const x of [-26,0,26])el(x,20,10,8,'#ff6fa5');g.fillStyle='#4dabf7';g.fillRect(-4,-36,8,28);el(0,-45,8,12,'#ffa94d')}
 else if(n==='rain'){for(const [x,y,r] of [[-22,-14,28],[16,-18,34],[0,-2,44]])el(x,y,r,r*.72,'#9aa5b8');g.strokeStyle='#4dabf7';g.lineWidth=8;for(const x of [-26,0,26]){g.beginPath();g.moveTo(x,24);g.lineTo(x-7,48);g.stroke()}}
 else{g.fillStyle=n==='?'?'#3a86ff':'#ff5c5c';g.font='bold 118px '+FONT;g.textAlign='center';g.textBaseline='middle';g.fillText(n,0,8)}
 g.restore()}
function bubble(a,c,x,y,t,sc){
 const t0=a.bubbleAt??.8,k=ease((t-t0)/.5)*ease((sc.duration-.5-t)/.4);if(k<=0)return;
 const s=c.scale||1,star=c.kind==='star',off=star?300:240*s;let dir=a.side??(x<W/2?-1:1),bx=x+dir*off;
 // درس ep011s: الحدّ المرئي هو إطار الكاميرا (عمودي أو مقرَّب) لا عرض العالم W؛ وإلا تُقصّ فقاعة الشخصية اليمنى في الشورتس
 const inv=LAYOUT.cam?LAYOUT.cam.inverse():null,VLx=inv?inv.transformPoint(new DOMPoint(0,0)).x:0,VRx=inv?inv.transformPoint(new DOMPoint(cv.width,0)).x:W;
 if(bx<VLx+150||bx>VRx-150){dir=-dir;bx=x+dir*off}
 const by=Math.max(150,star?y-330:y-470*s)+Math.sin(t*2.5)*8,cy=star?y-200:y-300*s;
 g.save();g.globalAlpha=k;for(const [f,r] of [[.3,13],[.5,9],[.68,6]])el(bx+(x-bx)*f,by+(cy-by)*f,r,r,'#fff');g.restore();
 g.save();const z=k*(1+Math.sin(k*Math.PI)*.12);g.translate(bx,by);if(LAYOUT.bubbles){const M=g.getTransform();LAYOUT.bubbles.push({who:CUR_WHO,x:M.e,y:M.f,r:104*Math.hypot(M.a,M.b)})}g.scale(z,z);
 g.beginPath();g.ellipse(0,0,100,92,0,0,TAU);g.fillStyle='#fff';g.fill();g.lineWidth=8;g.strokeStyle='#ff9f43';g.stroke();
 icon(a.bubble);g.restore()}

function pine(x,y,s,c1,c2,snow){g.fillStyle='#6b4226';g.fillRect(x-9*s,y-46*s,18*s,52*s);
 for(let k=0;k<4;k++){const by=y-34*s-k*62*s,w=(100-k*20)*s,ap=by-96*s;g.beginPath();g.moveTo(x-w,by);g.lineTo(x,ap);g.lineTo(x+w,by);g.closePath();g.fillStyle=k%2?c1:c2;g.fill();
  if(snow){g.beginPath();g.moveTo(x-w*.52,by-50*s);g.lineTo(x,ap);g.lineTo(x+w*.52,by-50*s);g.quadraticCurveTo(x+w*.25,by-38*s,x,by-52*s);g.quadraticCurveTo(x-w*.25,by-38*s,x-w*.52,by-50*s);g.fillStyle='#fff';g.fill()}}}
function house(x,y,s,wall,roof,t,i){g.fillStyle='#8a8a8a';g.fillRect(x+34*s,y-190*s,22*s,60*s);
 const sm=Math.sin(t*1.5+i);el(x+46*s+sm*8,y-215*s,14*s,12*s,'rgba(255,255,255,.6)');el(x+54*s+sm*14,y-240*s,18*s,14*s,'rgba(255,255,255,.4)');
 g.fillStyle=wall;g.fillRect(x-70*s,y-100*s,140*s,100*s);g.beginPath();g.moveTo(x-92*s,y-96*s);g.lineTo(x,y-188*s);g.lineTo(x+92*s,y-96*s);g.closePath();g.fillStyle=roof;g.fill();
 g.fillStyle='#8a5433';g.fillRect(x-16*s,y-60*s,32*s,60*s);el(x+8*s,y-30*s,3*s,3*s,'#ffd43b');
 for(const wx of [-52,28]){g.fillStyle='#9bd7ff';g.fillRect(x+wx*s,y-82*s,24*s,24*s);g.strokeStyle='#fff';g.lineWidth=3*s;g.strokeRect(x+wx*s,y-82*s,24*s,24*s)}}
function palm(x,y,s,lean,t){const tx=x+lean*s,ty=y-300*s;g.strokeStyle='#a0703f';g.lineWidth=28*s;g.lineCap='round';g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+lean*s*.1,y-170*s,tx,ty);g.stroke();
 for(let k=0;k<7;k++){const a=-Math.PI+(k+.5)*Math.PI/7+Math.sin(t*1.4+k)*.05;el(tx+Math.cos(a)*85*s,ty+Math.sin(a)*60*s+Math.abs(Math.cos(a))*28*s,98*s,21*s,k%2?'#2f9e44':'#40c057',a+Math.cos(a)*.25)}
 el(tx-14*s,ty+24*s,16*s,16*s,'#6b4226');el(tx+14*s,ty+26*s,16*s,16*s,'#6b4226')}
function mush(x,y,s){g.fillStyle='#fff3d9';g.beginPath();g.roundRect(x-12*s,y-34*s,24*s,38*s,8*s);g.fill();el(x,y-38*s,42*s,30*s,'#e63946');for(const [dx,dy,r] of [[-18,-44,7],[10,-52,8],[22,-36,6]])el(x+dx*s,y+dy*s,r*s,r*s,'#fff')}
function snowman(x,y,s){for(const [dy,rx,ry] of [[-40,62,58],[-130,46,44],[-205,34,32]])el(x,y+dy*s,rx*s,ry*s,rad(x,y+dy*s,rx*s,'#ffffff','#cfe2f6'));
 g.fillStyle='#ff4d6d';g.fillRect(x-30*s,y-176*s,60*s,14*s);el(x-12*s,y-212*s,4*s,4*s,'#222');el(x+12*s,y-212*s,4*s,4*s,'#222');
 g.beginPath();g.moveTo(x,y-204*s);g.lineTo(x+38*s,y-197*s);g.lineTo(x,y-192*s);g.fillStyle='#ff922b';g.fill();for(const dy of [-140,-118,-96])el(x,y+dy*s,5*s,5*s,'#333')}
const NEWBG={
 beach(t){g.fillStyle=lin(0,640,'#3fb7ff','#c9f1ff');g.fillRect(-3000,-3000,W+6000,H+6000);glow(1560,170,320,'rgba(255,240,150,.7)');el(1560,170,95,95,rad(1560,170,95,'#fffbe0','#ffc83d'));
  if(!skyCL4(t))for(let i=0;i<4;i++)cloud(((rnd(i)*2300+t*(12+i*4))%2400)-250,90+rnd(i+7)*200,.7+rnd(i+2)*.6,.92);
  g.fillStyle=lin(610,880,'#37c6d9','#1b8fb4');g.fillRect(-300,610,W+600,300);g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=5;g.lineCap='round';
  for(let r=0;r<6;r++){const y=640+r*38;for(let i=0;i<7;i++){const x=wrapX(i*320+r*90,PAN*(.12+r*.04)-t*(10+r*3));g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+40,y-10+Math.sin(t*2+i+r)*4,x+80,y);g.stroke()}}
  const bx=wrapX(1250,PAN*.12-t*14),by=662+Math.sin(t*1.6)*4;g.beginPath();g.moveTo(bx-40,by);g.lineTo(bx+40,by);g.lineTo(bx+26,by+18);g.lineTo(bx-26,by+18);g.closePath();g.fillStyle='#e4572e';g.fill();g.fillStyle='#fff';g.beginPath();g.moveTo(bx,by-62);g.lineTo(bx,by-6);g.lineTo(bx+36,by-10);g.closePath();g.fill();
  hill(800,26,.006,1,'#ffe9b0','#f5cf84',PAN*.4);palm(wrapX(260,PAN*.5),880,.9,70,t);palm(wrapX(1700,PAN*.5),900,1.15,-90,t);hill(940,16,.008,3,'#f8d78f','#ecc272',PAN*.8);
  for(let i=0;i<26;i++){const x=wrapX(rnd(i+70)*W,PAN*.9),y=960+rnd(i+90)*100;el(x,y,9+rnd(i)*6,6,i%3?'#ffd6e0':'#fff1c9')}},
 forest(t){// وقت اليوم (درس ep008: الغابة مساءً وليلاً كانت تنتقل إلى الحديقة بسياجها وألعابها فتنقطع القصة)
  const P=FOREST_TOD[TOD]||FOREST_TOD.day;g.fillStyle=lin(0,720,P.sky[0],P.sky[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
  if(TOD==='night'){for(let i=0;i<150;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*(1+rnd(i+9)*2)+i));el(wrapX(rnd(i)*W,PAN*.05),rnd(i+500)*560,1.5+rnd(i+3)*2.5,1.5+rnd(i+3)*2.5,'#fff')}g.globalAlpha=1;
   // درس ep008: القمر عند x=1560 خارج الإطار العمودي فلم يظهر في الشورتس؛ في العمودي نضعه داخل حافته اليمنى
    const mx=VERT?VR-190:wrapX(1560,PAN*.08),my=VERT?VTOP+260:170;glow(mx,my,240,'rgba(255,250,200,.4)');el(mx,my,80,80,rad(mx,my,80,'#fffdf0','#f2dc8c'));el(mx-22,my-18,16,16,'rgba(210,180,90,.35)');el(mx+24,my+22,11,11,'rgba(210,180,90,.35)')}
  else if(TOD==='evening'){const sx=VERT?VR-200:wrapX(1500,PAN*.08);glow(sx,560,360,'rgba(255,190,120,.6)');el(sx,560,95,95,rad(sx,560,95,'#fff1d0','#ff9f5a'))}
  for(let i=0;i<14;i++)pine(wrapX(i*160+40,PAN*.12),700,.55,P.far[0],P.far[1]);
  if(P.rays)for(let i=0;i<6;i++){const x=240+i*300+Math.sin(t*.4+i)*30;g.fillStyle='rgba('+P.rays+','+(.07+.03*Math.sin(t+i))+')';g.beginPath();g.moveTo(x,0);g.lineTo(x+110,0);g.lineTo(x-170,H);g.lineTo(x-380,H);g.closePath();g.fill()}
  hill(780,40,.005,1,P.hill1[0],P.hill1[1],PAN*.25);for(let i=0;i<8;i++)pine(wrapX(i*270+80,PAN*.35),820,.9,P.mid[0],P.mid[1]);
  hill(870,26,.007,2,P.hill2[0],P.hill2[1],PAN*.6);pine(wrapX(110,PAN*.8),960,1.5,P.near[0],P.near[1]);pine(wrapX(1830,PAN*.8),980,1.7,P.near[0],P.near[1]);
  if(P.shade){g.fillStyle=P.shade;g.fillRect(-3000,-3000,W+6000,H+6000)}   // ظل المساء/الليل على الأشجار قبل الفطر واليراعات
  for(let i=0;i<9;i++)mush(wrapX(rnd(i+300)*W,PAN*.9),950+rnd(i+310)*100,.6+rnd(i)*.5);
  for(let i=0;i<30;i++)glow(rnd(i)*W+Math.sin(t*.7+i)*50,200+rnd(i+40)*600+Math.cos(t*.5+i)*30,P.fly[0],P.fly[1])},
 snow(t){g.fillStyle=lin(0,760,'#8fb8e6','#eaf6ff');g.fillRect(-3000,-3000,W+6000,H+6000);glow(1500,190,300,'rgba(255,255,240,.6)');el(1500,190,70,70,'#fffbe8');
  hill(690,60,.0045,1,'#dbeaff','#c3d9f5',PAN*.12);hill(780,50,.006,3,'#eef6ff','#d6e8fb',PAN*.3);
  for(let i=0;i<7;i++)pine(wrapX(i*300+120,PAN*.4),810,.85,'#2f7d6a','#25695a',true);
  snowman(wrapX(1480,PAN*.6),880,1.05);hill(890,24,.007,2,'#ffffff','#dcecfb',PAN*.7);
  g.fillStyle='rgba(255,255,255,.92)';for(let i=0;i<130;i++){const x=wrapX(rnd(i)*W+Math.sin(t*.8+i)*30,PAN*.5),y=(rnd(i+200)*H+t*(60+rnd(i+300)*70))%H;el(x,y,3+rnd(i+9)*4,3+rnd(i+9)*4,'rgba(255,255,255,.9)')}},
 village(t){// درس ep010: الحيّ مساءً وليلاً كان يتحوّل إلى حديقة الغروب/الليل (انقطاع في المكان)؛ الآن يرسم وقت اليوم بنفسه كالغابة
  const sk=todSky(),NT=TOD==='night',EV=TOD==='evening';g.fillStyle=lin(0,700,sk[0],sk[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
  if(EV){const sx=VERT?VR-200:wrapX(1500,PAN*.08);glow(sx,560,360,'rgba(255,190,120,.6)');el(sx,560,95,95,rad(sx,560,95,'#fff1d0','#ff9f5a'))}
  else{const sx=VERT?VR-190:1580;glow(sx,190,330,'rgba(255,240,150,.7)');el(sx,190,95,95,rad(sx,190,95,'#fffbe0','#ffc83d'))}
  if(!NT&&!skyCL4(t))for(let i=0;i<5;i++)cloud(((rnd(i)*2300+t*(14+i*4))%2400)-250,110+rnd(i+7)*220,.7+rnd(i+2)*.7,EV?.6:.92);
  hill(690,60,.004,1,'#9ad9a0','#6fc27a',PAN*.12);
  const HC=[['#ffd6a5','#e4572e'],['#bde0fe','#c1121f'],['#fdffb6','#6a4c93'],['#caffbf','#e76f51'],['#ffc6ff','#3a86ff'],['#ffadad','#2a9d8f']];
  for(let i=0;i<6;i++)house(wrapX(150+i*330,PAN*.4),800,.95+rnd(i)*.2,HC[i][0],HC[i][1],t,i);
  hill(840,24,.007,2,'#7bd058','#4cae3c',PAN*.6);el(W/2,1010,1500,110,'#ecd0a0');
  g.fillStyle='#fff';for(let i=0;i<18;i++){const x=wrapX(i*130,PAN*.8);g.fillRect(x,905,16,64)}g.fillRect(-300,925,W+600,10);g.fillRect(-300,950,W+600,10);
  tree(wrapX(90,PAN*.8),860,1.15,['#7ddc6a','#2f8f46'],t);tree(wrapX(1850,PAN*.8),850,1.3,['#7ddc6a','#2f8f46'],t);
  if(NT||EV){g.save();g.globalCompositeOperation='multiply';g.fillStyle=NT?'rgba(70,80,150,.55)':'rgba(255,190,140,.35)';g.fillRect(-3000,-3000,W+6000,H+6000);g.restore();
   // نوافذ مضاءة ليلاً وفي المساء: دفء البيوت
   for(let i=0;i<6;i++){const x=wrapX(150+i*330,PAN*.4),s_=.95+rnd(i)*.2;for(const wx of [-52,28]){g.fillStyle=NT?'#ffd87a':'#ffe9b0';g.fillRect(x+wx*s_,800-82*s_,24*s_,24*s_)}}}
  if(NT){// النجوم والقمر بعد طبقة التعتيم حتى يبقيا ساطعين (في العمودي القمر داخل الحافة اليمنى: درس ep008)
   for(let i=0;i<150;i++){g.globalAlpha=.35+.65*Math.abs(Math.sin(t*(1+rnd(i+9)*2)+i));el(wrapX(rnd(i)*W,PAN*.05),rnd(i+500)*560,1.5+rnd(i+3)*2.5,1.5+rnd(i+3)*2.5,'#fff')}g.globalAlpha=1;
   const mx=VERT?VR-190:wrapX(1560,PAN*.08),my=VERT?VTOP+260:170;glow(mx,my,240,'rgba(255,250,200,.4)');el(mx,my,80,80,rad(mx,my,80,'#fffdf0','#f2dc8c'));el(mx-22,my-18,16,16,'rgba(210,180,90,.35)');el(mx+24,my+22,11,11,'rgba(210,180,90,.35)')}},
 space(t){g.fillStyle=lin(0,1080,'#0a0630','#3b1d6e');g.fillRect(-3000,-3000,W+6000,H+6000);glow(500,300,420,'rgba(150,80,220,.25)');glow(1500,520,520,'rgba(60,140,255,.2)');
  for(let i=0;i<230;i++){g.globalAlpha=.3+.7*Math.abs(Math.sin(t*(.8+rnd(i+9)*2)+i));el(wrapX(rnd(i)*W,PAN*.05),rnd(i+500)*760,1.2+rnd(i+3)*2.4,1.2+rnd(i+3)*2.4,'#fff')}g.globalAlpha=1;
  const sx=wrapX(1450,PAN*.1);g.save();g.translate(sx,270);g.rotate(-.3);g.strokeStyle='#f6d7a7';g.lineWidth=15;g.beginPath();g.ellipse(0,0,160,38,0,Math.PI,TAU);g.stroke();el(0,0,95,95,rad(0,0,95,'#ffd8a8','#e08a4a'));g.beginPath();g.ellipse(0,0,160,38,0,0,Math.PI);g.stroke();g.restore();
  const bx=wrapX(330,PAN*.08);el(bx,210,62,62,rad(bx,210,62,'#8ecbff','#3a6fd8'));el(bx-16,196,12,8,'rgba(255,255,255,.35)');el(bx+18,228,10,7,'rgba(255,255,255,.3)');
  hill(800,40,.005,1,'#c9c5e6','#9a96c4',PAN*.4);for(let i=0;i<5;i++){const x=wrapX(200+i*420,PAN*.5);el(x,860+(i%2)*40,95,22,'#8d89b8');el(x,855+(i%2)*40,88,17,'#a7a3cf')}
  hill(930,18,.008,2,'#b3afd8','#8e8abb',PAN*.8)}
};

// ---------- أماكن المرحلة 2: السوق، الروضة، مجلس الجدة، غرفة الطفل (TOD = وقت اليوم من المشهد)
const FOREST_TOD={
 morning:{sky:['#7fb4c9','#ffe6c4'],far:['#4f9078','#447f69'],hill1:['#57a05a','#47904a'],mid:['#3a8656','#30744a'],hill2:['#6bb556','#4b9243'],near:['#2c7244','#25613a'],rays:'255,235,180',fly:[10,'rgba(255,255,210,.45)']},
 day:{sky:['#2f6f5e','#bfe6a8'],far:['#3f8a6c','#357a5d'],hill1:['#4a9a4f','#3b8741'],mid:['#2f7f4f','#276a43'],hill2:['#5fae4d','#3f8a3b'],near:['#256b3f','#1f5a36'],rays:'255,250,190',fly:[10,'rgba(255,255,200,.55)']},
 evening:{sky:['#5a4a9c','#ffb37a'],far:['#5d5f80','#4f5372'],hill1:['#6f7856','#5c6547'],mid:['#40594b','#354c40'],hill2:['#7d8c4e','#5f6d3b'],near:['#2f4a3b','#263e31'],rays:'255,195,140',shade:'rgba(90,50,110,.08)',fly:[12,'rgba(255,230,150,.7)']},
 night:{sky:['#0b1445','#2d3f7c'],far:['#1d3452','#182c46'],hill1:['#1e4848','#183e3d'],mid:['#173f3b','#123431'],hill2:['#215549','#18443b'],near:['#0f3a2e','#0c2f26'],rays:null,shade:'rgba(10,20,60,.12)',fly:[14,'rgba(255,240,120,.95)']}};
function todSky(){return {morning:['#8fc7ff','#ffe3c2'],day:['#49b6f5','#d9f4ff'],evening:['#6a5acd','#ffb37a'],night:['#0b1445','#3d4c9e']}[TOD]||['#49b6f5','#d9f4ff']}
function fanousRow(y,t,n=9){g.strokeStyle='#6b4226';g.lineWidth=4;g.beginPath();g.moveTo(-300,y-60);for(let x=-300;x<=W+300;x+=60)g.lineTo(x,y-60+Math.sin(x*.004)*30);g.stroke();
 for(let i=0;i<n;i++){const x=120+i*(W-240)/(n-1),yy=y-50+Math.sin(x*.004)*30;g.save();g.translate(x,yy);g.rotate(Math.sin(t*1.5+i)*.08);prop('lantern',0,60,.45,t+i);g.restore()}}
function arabicLabel(txt,x,y,size,fill,stroke){g.save();g.direction='rtl';g.textAlign='center';g.textBaseline='middle';g.font='bold '+size+'px '+FONT;g.lineJoin='round';g.lineWidth=size*.22;g.strokeStyle=stroke;g.strokeText(txt,x,y);g.fillStyle=fill;g.fillText(txt,x,y);g.restore()}
function stall(x,y,s,awn,goods,t){g.fillStyle='#8a5433';g.fillRect(x-150*s,y-210*s,14*s,230*s);g.fillRect(x+136*s,y-210*s,14*s,230*s);
 for(let i=0;i<8;i++){g.fillStyle=i%2?'#ffffff':awn;g.beginPath();g.moveTo(x-170*s+i*42.5*s,y-250*s);g.lineTo(x-170*s+(i+1)*42.5*s,y-250*s);g.lineTo(x-170*s+(i+1)*42.5*s,y-190*s+Math.sin(t*2+i)*3);g.quadraticCurveTo(x-170*s+(i+.5)*42.5*s,y-170*s,x-170*s+i*42.5*s,y-190*s);g.closePath();g.fill()}
 g.fillStyle='#c98d5c';g.fillRect(x-165*s,y-40*s,330*s,60*s);g.fillStyle='#a0703f';g.fillRect(x-165*s,y-40*s,330*s,10*s);
 for(let k=0;k<3;k++){const bx=x+(-105+k*105)*s,by=y-48*s;el(bx,by+10*s,48*s,18*s,'#b5835a');const [c1,c2,r]=goods[k];for(let j=0;j<7;j++){const gx=bx+(-30+(j%4)*20)*s+(j>3?10*s:0),gy=by-(j>3?22:6)*s;el(gx,gy,r*s,r*s*.92,rad(gx,gy,r*s,c1,c2))}}}
Object.assign(NEWBG,{
 market(t){const sk=todSky();g.fillStyle=lin(0,600,sk[0],sk[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
  const wall=TOD==='night'?['#6b5a7e','#4c3f63']:['#f1d3a1','#dcb57d'];g.fillStyle=lin(250,760,wall[0],wall[1]);g.fillRect(-300,250,W+600,520);
  for(let i=0;i<5;i++){const ax=wrapX(160+i*420,PAN*.3);g.fillStyle=TOD==='night'?'#2e2545':'#b5835a';g.beginPath();g.moveTo(ax-110,770);g.lineTo(ax-110,470);g.arc(ax,470,110,Math.PI,TAU);g.lineTo(ax+110,770);g.closePath();g.fill();
   g.fillStyle=TOD==='night'?'#3e335a':'#c99a68';g.beginPath();g.moveTo(ax-80,770);g.lineTo(ax-80,490);g.arc(ax,490,80,Math.PI,TAU);g.lineTo(ax+80,770);g.closePath();g.fill()}
  g.fillStyle='#e8cfa0';for(let i=0;i<40;i++){const x=wrapX(i*55,PAN*.3);g.fillRect(x,250,30,22)}
  fanousRow(150,t);
  g.fillStyle=lin(760,H,'#e6c99a','#cfa874');g.fillRect(-300,760,W+600,H);g.strokeStyle='rgba(120,80,40,.25)';g.lineWidth=3;
  for(let r=0;r<6;r++){g.beginPath();g.moveTo(-300,790+r*55);g.lineTo(W+300,790+r*55);g.stroke();for(let i=0;i<20;i++){const x=wrapX(i*130+(r%2)*65,PAN*.9);g.beginPath();g.moveTo(x,790+r*55);g.lineTo(x,845+r*55);g.stroke()}}
  // صف بسطات على طول السوق (لا في الطرفين فقط) فتظهر ألوان الفواكه خلف الشخصيات في الإطار العمودي أيضاً
  const RED=['#ff8787','#e03131',15],YEL=['#fff3bf','#fab005',13],GRN=['#b2f2bb','#2f9e44',14],ORG=['#ffd8a8','#ff922b',15],BRN=['#a9744f','#6b4226',9];
  [[330,'#e63946',[ORG,RED,BRN]],[750,'#3a86ff',[RED,YEL,GRN]],[1170,'#e63946',[GRN,RED,ORG]],[1590,'#2b8a3e',[YEL,GRN,ORG]]]
   .forEach(([x,awn,goods])=>stall(wrapX(x,PAN*.6),790,1,awn,goods,t))},
 kindergarten(t){const sk=todSky();g.fillStyle=lin(0,700,sk[0],sk[1]);g.fillRect(-3000,-3000,W+6000,H+6000);
  if(TOD!=='night'){const [ux,uy]=vsun(1650,170);glow(ux,uy,280,'rgba(255,240,150,.6)');el(ux,uy,80,80,rad(ux,uy,80,'#fffbe0','#ffc83d'));vclouds(t);for(let i=0;i<4;i++)cloud(((rnd(i)*2300+t*(12+i*4))%2400)-250,90+rnd(i+7)*150,.6+rnd(i+2)*.5,.92)}
  hill(700,40,.004,1,'#9ad9a0','#6fc27a',PAN*.12);
  const bx=wrapX(960,PAN*.4);g.fillStyle='#ffe8a3';g.fillRect(bx-520,380,1040,400);
  g.fillStyle='#ff8fab';g.beginPath();g.moveTo(bx-570,390);g.lineTo(bx,250);g.lineTo(bx+570,390);g.closePath();g.fill();
  const WC=['#74c0fc','#ffa8a8','#b2f2bb','#ffd43b'];for(let i=0;i<4;i++){const wx=bx-430+i*(i<2?190:190)+(i>=2?280:0);g.fillStyle='#fff';g.fillRect(wx-6,456,132,112);g.fillStyle=WC[i];g.fillRect(wx,462,120,100);g.strokeStyle='#fff';g.lineWidth=6;g.beginPath();g.moveTo(wx+60,462);g.lineTo(wx+60,562);g.moveTo(wx,512);g.lineTo(wx+120,512);g.stroke()}
  g.fillStyle='#4dabf7';g.beginPath();g.roundRect(bx-70,580,140,200,[70,70,0,0]);g.fill();el(bx+40,690,8,8,'#ffd43b');
  g.fillStyle='#fff';g.beginPath();g.roundRect(bx-190,300,380,90,26);g.fill();g.strokeStyle='#ff8fab';g.lineWidth=8;g.stroke();arabicLabel('الروضة',bx,346,62,'#e8590c','#fff');
  ['أ','ب','ت'].forEach((L,i)=>{const lx=bx-300+i*60;el(lx,640,26,26,['#ff6b6b','#4dabf7','#69db7c'][i]);arabicLabel(L,lx,642,34,'#fff','rgba(0,0,0,.2)')});
  const sx=wrapX(1700,PAN*.6);g.strokeStyle='#adb5bd';g.lineWidth=10;g.beginPath();g.moveTo(sx-60,860);g.lineTo(sx-60,640);g.moveTo(sx-20,860);g.lineTo(sx-20,640);for(let k=0;k<5;k++){g.moveTo(sx-60,840-k*45);g.lineTo(sx-20,840-k*45)}g.stroke();
  g.strokeStyle='#ffd43b';g.lineWidth=26;g.beginPath();g.moveTo(sx-20,650);g.quadraticCurveTo(sx+80,700,sx+150,860);g.stroke();
  hill(840,24,.007,2,'#7bd058','#4cae3c',PAN*.6);g.fillStyle='#fff';for(let i=0;i<18;i++){const x=wrapX(i*130,PAN*.8);g.beginPath();g.roundRect(x,880,18,70,[9,9,0,0]);g.fill()}g.fillRect(-300,900,W+600,10);g.fillRect(-300,930,W+600,10);lawnExt('#4cae3c','#3f9e45','#2f8a3a')},
 majlis(t){g.fillStyle=lin(0,760,'#fff1d6','#f3d9b1');g.fillRect(-3000,-3000,W+6000,H+6000);
  g.fillStyle='#c0392b';g.fillRect(-300,300,W+600,26);g.fillStyle='#f1c40f';for(let i=0;i<60;i++){const x=wrapX(i*40,PAN*.3);g.beginPath();g.moveTo(x,313);g.lineTo(x+10,303);g.lineTo(x+20,313);g.lineTo(x+10,323);g.closePath();g.fill()}
  const wx=wrapX(960,PAN*.3),sk=todSky();g.fillStyle=lin(380,640,sk[0],sk[1]);g.fillRect(wx-190,380,380,260);
  if(TOD==='night'){el(wx+90,440,30,30,'#fff3bf');el(wx+104,430,26,26,lin(380,640,sk[0],sk[1]))}else el(wx+90,440,34,34,'#ffd43b');
  g.strokeStyle='#8a5433';g.lineWidth=7;for(let i=-190;i<=190;i+=38){g.beginPath();g.moveTo(wx+i,380);g.lineTo(wx+i,640);g.stroke()}for(let j=380;j<=640;j+=38){g.beginPath();g.moveTo(wx-190,j);g.lineTo(wx+190,j);g.stroke()}
  g.lineWidth=16;g.strokeRect(wx-190,380,380,260);g.fillStyle='#8a5433';g.beginPath();g.moveTo(wx-210,380);g.arc(wx,380,210,Math.PI,TAU);g.lineTo(wx+210,380);g.closePath();g.fill();g.fillStyle=lin(170,380,sk[0],sk[1]);g.beginPath();g.arc(wx,380,185,Math.PI,TAU);g.closePath();g.fill();
  g.strokeStyle='#b8860b';g.lineWidth=4;g.beginPath();g.moveTo(1500,-10);g.lineTo(1500,140);g.stroke();prop('lantern',1500,200,.7,t);
  g.fillStyle=lin(760,H,'#c69c6d','#a87b4f');g.fillRect(-300,760,W+600,H);
  g.fillStyle='#9b2226';g.beginPath();g.ellipse(W/2,960,820,120,0,0,TAU);g.fill();g.strokeStyle='#e9c46a';g.lineWidth=10;g.beginPath();g.ellipse(W/2,960,760,100,0,0,TAU);g.stroke();g.beginPath();g.ellipse(W/2,960,420,55,0,0,TAU);g.stroke();
  const C=['#2a9d8f','#e76f51','#264653','#e9c46a'];g.fillStyle='#7f4f24';g.fillRect(-300,690,W+600,90);
  for(let i=0;i<12;i++){const x=wrapX(i*190+40,PAN*.5);g.fillStyle=C[i%4];g.beginPath();g.roundRect(x,600,170,110,30);g.fill();g.fillStyle='rgba(255,255,255,.25)';g.beginPath();g.roundRect(x+20,620,130,14,7);g.fill()}
  const tx=wrapX(300,PAN*.7);g.fillStyle='#b08968';g.beginPath();g.ellipse(tx,800,120,26,0,0,TAU);g.fill();g.fillRect(tx-10,800,20,60);
  g.fillStyle='#d4a017';g.beginPath();g.moveTo(tx-30,780);g.quadraticCurveTo(tx-48,730,tx-20,700);g.lineTo(tx+20,700);g.quadraticCurveTo(tx+48,730,tx+30,780);g.closePath();g.fill();el(tx,700,22,8,'#b8860b');el(tx,690,10,12,'#d4a017');
  g.strokeStyle='#d4a017';g.lineWidth=8;g.beginPath();g.moveTo(tx+30,740);g.quadraticCurveTo(tx+80,720,tx+90,690);g.stroke();prop('cup',tx+70,790,.5,t);
  const cx=wrapX(1720,PAN*.5);el(cx,600,70,38,'#ffc36b');el(cx+58,580,30,28,'#ffc36b');g.fillStyle='#ee8a2f';g.beginPath();g.moveTo(cx+40,560);g.lineTo(cx+48,535);g.lineTo(cx+58,556);g.moveTo(cx+62,555);g.lineTo(cx+74,532);g.lineTo(cx+80,560);g.fill();
  g.strokeStyle='#2a1b3d';g.lineWidth=4;g.beginPath();g.arc(cx+52,582,6,0,Math.PI);g.moveTo(cx+70,582);g.arc(cx+64,582,6,0,Math.PI);g.stroke();
  g.fillStyle='#6c4ab6';g.font='bold 40px '+FONT;g.fillText('z',cx+90,520+Math.sin(t*2)*6);g.font='bold 28px '+FONT;g.fillText('z',cx+120,495+Math.sin(t*2+1)*6)},
 room(t){g.fillStyle=lin(0,760,'#e7f5ff','#d0ebff');g.fillRect(-3000,-3000,W+6000,H+6000);
  g.fillStyle='rgba(255,255,255,.5)';for(let i=0;i<14;i++)for(let j=0;j<5;j++)star(wrapX(i*150+(j%2)*75,PAN*.2),120+j*120,10,4),g.fill();
  const wx=wrapX(1250,PAN*.3),sk=todSky();g.fillStyle='#fff';g.fillRect(wx-200,250,400,320);g.fillStyle=lin(266,554,sk[0],sk[1]);g.fillRect(wx-184,266,368,288);
  if(TOD==='night'){for(let i=0;i<25;i++)el(wx-170+rnd(i)*340,280+rnd(i+9)*250,2.5,2.5,'#fff');el(wx+90,330,34,34,'#fff3bf');el(wx+106,320,30,30,sk[0])}
  else{el(wx+100,330,36,36,'#ffd43b');cloud(wx-160+((t*12)%320),390,.5,.95)}
  g.strokeStyle='#fff';g.lineWidth=14;g.beginPath();g.moveTo(wx,266);g.lineTo(wx,554);g.moveTo(wx-184,410);g.lineTo(wx+184,410);g.stroke();
  g.fillStyle='#ffa8a8';g.beginPath();g.moveTo(wx-230,240);g.quadraticCurveTo(wx-200,420,wx-250,600);g.lineTo(wx-300,600);g.lineTo(wx-300,240);g.closePath();g.fill();g.beginPath();g.moveTo(wx+230,240);g.quadraticCurveTo(wx+200,420,wx+250,600);g.lineTo(wx+300,600);g.lineTo(wx+300,240);g.closePath();g.fill();
  g.fillStyle=lin(760,H,'#e9c46a','#d4a373');g.fillRect(-300,760,W+600,H);g.strokeStyle='rgba(120,80,40,.18)';g.lineWidth=3;for(let i=0;i<30;i++){const x=wrapX(i*90,PAN*.9);g.beginPath();g.moveTo(x,760);g.lineTo(x,H);g.stroke()}
  el(W/2,975,560,95,'#b197fc');el(W/2,975,470,72,'#d0bfff');
  const bx=wrapX(1700,PAN*.6);g.fillStyle='#8a5433';g.beginPath();g.roundRect(bx-190,560,40,260,10);g.fill();g.beginPath();g.roundRect(bx+150,640,40,180,10);g.fill();
  g.fillStyle='#ffffff';g.beginPath();g.roundRect(bx-160,690,330,70,20);g.fill();g.fillStyle='#74c0fc';g.beginPath();g.roundRect(bx-90,680,270,110,30);g.fill();el(bx-110,690,60,34,'#fff');
  const sx=wrapX(260,PAN*.6);g.fillStyle='#a0703f';g.fillRect(sx-130,600,260,16);g.fillRect(sx-130,700,260,16);g.fillRect(sx-130,600,14,220);g.fillRect(sx+116,600,14,220);
  const BC=['#ff6b6b','#ffd43b','#4dabf7','#69db7c'];for(let i=0;i<4;i++){g.fillStyle=BC[i];g.fillRect(sx-110+i*55,650,44,50);arabicLabel(['أ','ب','ت','ث'][i],sx-88+i*55,676,28,'#fff','rgba(0,0,0,.2)')}
  prop('ball',sx,770,.5,0);
  if(TOD==='night'){g.fillStyle='rgba(10,20,70,.35)';g.fillRect(-3000,-3000,W+6000,H+6000);glow(sx+80,560,160,'rgba(255,230,140,.35)')}}
});
function foreground(bg,t){
 if(bg==='market'||bg==='majlis'||bg==='room')return;
 if(bg==='snow'){hill(1038,10,.012,2,'#ffffff','#e3f0fb',PAN*1.2);return}
 if(bg==='beach'){hill(1040,10,.012,2,'#f5d28c','#e8bd68',PAN*1.2);return}
 if(bg==='space'){for(let i=0;i<6;i++){const x=wrapX(rnd(i+700)*W,PAN*1.3);el(x,1062,40+rnd(i)*40,20+rnd(i)*10,'#8e8abb')}return}
 if(PARK[bg]){const P=PARK[bg];for(const [cx,dir] of [[VL-40,1],[VR+40,-1]])for(let i=0;i<9;i++){const x=wrapX(cx+dir*i*26,PAN*1.3),h=40+rnd(i+77)*60,w=16,sw=Math.sin(t*1.6+i)*5;g.beginPath();g.moveTo(x-w,H+4);g.quadraticCurveTo(x-w*.2+sw,H-h*.6,x+sw*1.6,H-h);g.quadraticCurveTo(x+w*.2+sw,H-h*.6,x+w,H+4);g.closePath();g.fillStyle=i%2?P.tree[0]:P.tree[1];g.fill()}return}
 const col=bg==='night'?['#1c5a50','#143f3a']:bg==='sunset'?['#6a7a30','#566326']:['#3f9e45','#2e7d36'];
 for(let i=0;i<46;i++){const x=wrapX(rnd(i+500)*W,PAN*1.3),h=26+rnd(i+520)*34,w=14+rnd(i+540)*14,sw=Math.sin(t*1.8+i)*4;g.beginPath();g.moveTo(x-w,H+4);g.quadraticCurveTo(x-w*.2+sw,H-h*.6,x+sw*1.6,H-h);g.quadraticCurveTo(x+w*.2+sw,H-h*.6,x+w,H+4);g.closePath();g.fillStyle=i%2?col[0]:col[1];g.fill()}
}
let TOD='day';
function cueAt(list,t){if(!list)return null;for(const c of list)if(t>=c[0]&&t<c[1])return c[2];return 'X'}
const SHOTZ={wide:1,medium:1.38,close:1.85},SHOTV={wide:1.08,medium:1.38,close:1.75};
const SIL_R=175,HOLD_R=1.3;   // نصف قطر الصورة الظلية بوحدات العالم (الوجه 135 + الأذن/الكتف)، ويتسع 1.3× لمن يحمل غرضاً
// لا وجه نصفه في الإطار (درس ep005 عمودياً، ep008 أفقياً): إن اتسع الإطار للجميع نُزيح الكاميرا قليلاً ليظهروا كاملين،
// وإلا نُخرج الجار كله بدل أن يبقى مقطوعاً عند الحافة، ما دامت الشخصية المحددة ظاهرة. half: نصف عرض الإطار في العالم
function keepWhole(fx,fo,acts,half,sc){
 const hold=o=>(sc.props||[]).some(q=>q.held_by===o.a.who)?HOLD_R:1,Rs=o=>SIL_R*(o.c.scale||1)*hold(o),Rf=o=>135*(o.c.scale||1);
 const os=acts.filter(o=>o!==fo&&o.a.x>=0&&o.a.x<=1);if(!os.length)return fx;
 const span=R=>{const all=[fo,...os];return[Math.min(...all.map(o=>o.px-R(o))),Math.max(...all.map(o=>o.px+R(o)))]};
 const [lo,hi]=span(Rs),[lo2,hi2]=span(Rf);
 if(hi-lo<=2*half)return clamp(fx,hi-half,lo+half);               // الجميع بصورهم الظلية كاملة
 if(hi2-lo2<=2*half)return clamp((lo+hi)/2,hi2-half,lo2+half);    // الوجوه كاملة، والقصّ الصغير في الأطراف موزَّع على الجانبين
 for(const o of os){const d=o.px-fx,m=Rs(o);if(Math.abs(d)>half-m&&Math.abs(d)<half+m){const nf=o.px-Math.sign(d)*(half+m);if(Math.abs(fo.px-nf)<=half-Rs(fo)||Math.abs(fo.px-nf)<=half-Rf(fo))fx=nf}}
 return fx}
// عمق الميدان بسرعة: نرسم في لوحة جانبية بنفس الكاميرا، ثم نصغّرها ونكبّرها (تنعيم = تضبيب).
// مرشح blur في Canvas بطيء جداً بلا بطاقة رسومات (~10ث للإطار)، وهذه الطريقة ~15ms.
const BL={};
function blurred(fn,amount,keepAlpha){
 const main=g,T=main.getTransform();
 if(!BL.full){BL.full=document.createElement('canvas');BL.full.width=VW;BL.full.height=VH;BL.small=document.createElement('canvas')}
 const ox=BL.full.getContext('2d');ox.setTransform(1,0,0,1,0,0);ox.clearRect(0,0,VW,VH);ox.setTransform(T);
 g=ox;try{fn()}finally{g=main}
 const k=Math.max(2,Math.round(amount)),sw=Math.round(VW/k),sh=Math.round(VH/k);
 BL.small.width=sw;BL.small.height=sh;const sx=BL.small.getContext('2d');sx.imageSmoothingQuality='high';sx.drawImage(BL.full,0,0,sw,sh);
 main.save();main.setTransform(1,0,0,1,0,0);main.imageSmoothingQuality='high';main.drawImage(BL.small,0,0,VW,VH);main.restore()}
const GHOST_STEP=3;  // أقصى مسافة (بوحدات العالم) بين نسختين متتاليتين من ضبابية الحركة
function motionBlur(draw,t,N,shutter){
 const main=g,T=main.getTransform(),mk=()=>{const c=document.createElement('canvas');c.width=VW;c.height=VH;return c};
 if(!BL.mbA){BL.mbA=mk();BL.mbB=mk()}
 const A=BL.mbA.getContext('2d'),B=BL.mbB.getContext('2d');A.setTransform(1,0,0,1,0,0);A.globalAlpha=1;A.clearRect(0,0,VW,VH);
 for(let k=N-1;k>=0;k--){B.setTransform(1,0,0,1,0,0);B.clearRect(0,0,VW,VH);B.setTransform(T);g=B;
  try{draw(t-shutter*k/(N-1))}finally{g=main}
  A.globalAlpha=1/(N-k);A.drawImage(BL.mbB,0,0)}
 main.save();main.setTransform(1,0,0,1,0,0);main.drawImage(BL.mbA,0,0);main.restore()}
// ---------- اللمسة النهائية: ملمس ورق رسم (simplex-noise، MIT) وتظليل خفيف للأطراف
// ---------- ورق الألوان المائية (من قالب teded-editorial-cutout في explainer-video، MIT)
// pools: بقع صبغ عريضة تُرسم على الخلفية وحدها، خلف الشخصيات، فتبقى الوجوه نظيفة كما في كتب القصص المرسومة.
// grain: نسيج ورق ثابت (ألياف ونقاط) فوق الإطار كله. كلاهما بذرته ثابتة: الإطار نفسه في كل مرة، ولا يرتعش.
// blooms: بقع مائية ناعمة (drawWatercolorWash): ضوء دافئ في الأعلى وظل بارد في الزوايا السفلية، ثابتة لكل مكان.
const WC={P:null,G:null,
 layer(size,sample,w=size,h=size){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),im=x.createImageData(w,h);
  for(let y=0,i=0;y<h;y++)for(let X=0;X<w;X++,i+=4){const v=sample(X,y),L=v>0;im.data[i]=L?255:58;im.data[i+1]=L?251:45;im.data[i+2]=L?217:51;im.data[i+3]=Math.min(255,Math.abs(v))}
  x.putImageData(im,0,0);return c},
 pools(){if(this.P!==null)return this.P;this.P=false;if(typeof EXV==='undefined'||!EXV.noise2D)return false;const n=EXV.noise2D;
  return this.P=this.layer(640,(x,y)=>{const a=n(x/32,y/26,7),b=n(x/9,y/11,61),st=n((x+a*10+b*2)/59,(y+b*5)/51,2);
   return 23*st+12*a+7*b+6*n(x/3,y/3,88)-9*Math.exp(-Math.abs(st-.3)*24)})},
 grain(){if(this.G&&this.G.width===VW)return this.G;if(typeof EXV==='undefined'||!EXV.createRng)return null;const rng=EXV.createRng(912);
  const c=this.layer(0,()=>12*(rng()+rng()-1),VW,VH),x=c.getContext('2d');
  for(let j=0;j<Math.round(9700*VW*VH/(1920*1920));j++){x.fillStyle=rng()<.5?'#FFFBE013':'#4D282510';x.beginPath();x.ellipse(rng()*VW,rng()*VH,.4+2*rng(),.22+.33*rng(),rng()*Math.PI,0,TAU);x.fill()}
  return this.G=c},
 // على الخلفية داخل مصفوفة الكاميرا: البقع تتحرك مع المكان لا مع الشاشة
 wash(bg){const P=this.pools();if(!P)return;const night=TOD==='night',x0=-300,y0=Math.min(0,VTOP)-40,w=W+600,h=Math.max(H,VBOT)-y0+40;
  g.save();g.globalAlpha=night?.22:.45;const S=1300;   // البلاطات المتجاورة معكوسة فلا يظهر خط عند حدودها
  for(let j=0,y=y0;y<y0+h;y+=S,j++)for(let i=0,x=x0;x<x0+w;x+=S,i++){g.save();g.translate(x+(i%2?S:0),y+(j%2?S:0));g.scale(i%2?-1:1,j%2?-1:1);g.drawImage(P,0,0,S,S);g.restore()}
  g.restore();
  if(!EXV.drawWatercolorWash)return;let sd=0;for(const ch of String(bg))sd=(sd*31+ch.charCodeAt(0))%997;
  const warm=night?'#9fb6ff':TOD==='evening'?'#ffb27a':'#ffe7a8',cool=night?'#0b1030':'#5b4b8a';
  EXV.drawWatercolorWash(g,W*(.25+.5*rnd(sd)),H*.18,W*.42,H*.2,warm,{layers:4,alpha:.07,seed:sd});
  EXV.drawWatercolorWash(g,W*(.6+.3*rnd(sd+1)),H*.32,W*.3,H*.16,warm,{layers:3,alpha:.06,seed:sd+3});
  EXV.drawWatercolorWash(g,-W*.05,H*.98,W*.4,H*.22,cool,{layers:4,alpha:.06,seed:sd+5});
  EXV.drawWatercolorWash(g,W*1.05,H*.98,W*.4,H*.22,cool,{layers:4,alpha:.06,seed:sd+7})},
 // تسرّب ضوء دافئ بطيء (drawCinemaAtmosphere من explainer-video) في الصباح والمساء فقط، يتحرك عبر الإطار كل 9 ثوانٍ تقريباً
 leak(T){if(TOD!=='morning'&&TOD!=='evening')return;const lx=VW*(.15+.7*(.5+.5*Math.sin(T*.7))),ly=VH*.2,a=.5;
  const lg=g.createRadialGradient(lx,ly,20,lx,ly,VW*.7);lg.addColorStop(0,'rgba(255,150,70,'+(.2*a)+')');lg.addColorStop(.5,'rgba(255,110,140,'+(.07*a)+')');lg.addColorStop(1,'rgba(0,0,0,0)');
  g.save();g.globalCompositeOperation='screen';g.fillStyle=lg;g.fillRect(0,0,VW,VH);g.restore()},
 finish(){const G=this.grain();if(G){g.drawImage(G,0,0,VW,VH)}}};
let PAPER=null;
function paper(){
 if(PAPER!==null)return PAPER;PAPER=false;
 if(typeof SimplexNoise==='undefined')return PAPER;
 const w=VERT?360:640,h=VERT?640:360,cv=document.createElement('canvas');cv.width=w;cv.height=h;const cx=cv.getContext('2d'),im=cx.createImageData(w,h),n=new SimplexNoise('hay-al-asdiqaa');
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const v=.5+.22*n.noise2D(x/120,y/120)+.12*n.noise2D(x/30,y/30)+.08*n.noise2D(x/4,y/4),k=(y*w+x)*4,c=Math.round(clamp(v)*255);
  im.data[k]=c;im.data[k+1]=c;im.data[k+2]=c;im.data[k+3]=255}
 cx.putImageData(im,0,0);PAPER=cv;return PAPER}
function look(sc,T){
 if(sc.tin!=null&&!NOWC){WC.leak(T);WC.finish()}
 const pp=paper();
 if(pp){g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.24;g.drawImage(pp,0,0,VW,VH);g.restore()}
 const R0=Math.min(VW,VH),R1=Math.max(VW,VH),v=g.createRadialGradient(VW/2,VH*.55,R0*.45,VW/2,VH*.55,R1*.72);v.addColorStop(0,'rgba(40,20,60,0)');v.addColorStop(1,'rgba(40,20,60,.22)');
 g.fillStyle=v;g.fillRect(0,0,VW,VH)}
// الأرض الممتدة أسفل العالم في الشورتس: انعكاس شريط العشب الأخير ثم تعتيم خفيف (تقع تحت أزرار يوتيوب)
function extendGround(){const T=g.getTransform(),c=g.canvas,bot=Math.floor(T.d*H+T.f)-2;if(bot>=c.height)return;
 g.save();g.setTransform(1,0,0,1,0,0);g.drawImage(c,0,bot-2,c.width,2,0,bot,c.width,c.height-bot);
 const gr=g.createLinearGradient(0,bot,0,c.height);gr.addColorStop(0,'rgba(20,40,20,0)');gr.addColorStop(1,'rgba(20,40,20,.28)');g.fillStyle=gr;g.fillRect(0,bot,c.width,c.height-bot);g.restore()}
// الخلفيات التي ترسم أرضها الممتدة بنفسها في الشورتس
const OWN_GROUND=new Set(['kindergarten']);
// عشب ممتد تحت حافة العالم: خطوط جزّ وخصل وأزهار (للخلفيات الخارجية)
// توزيع طبيعي (Poisson disk، poisson-disk-sampling، MIT): نقاط متباعدة بانتظام عضوي، بلا تكدّس ولا فراغات
// كما يحدث مع الأرقام العشوائية المستقلة. البذرة ثابتة فيتطابق كل إطار، والنتيجة تُحفظ لكل منطقة
const SCAT={};
function scatter(seed,x0,y0,w,h,minD,max){const key=[seed,x0|0,y0|0,w|0,h|0,minD].join(':');if(SCAT[key])return SCAT[key];let pts;
 if(typeof PoissonDiskSampling!=='undefined'&&w>0&&h>0){let i=0;const rng=()=>rnd(seed*7.31+(i++)*1.618);
  pts=new PoissonDiskSampling({shape:[w,h],minDistance:minD,maxDistance:minD*1.6,tries:20},rng).fill().map(([u,v])=>[x0+u,y0+v])}
 else pts=Array.from({length:max},(_,k)=>[x0+rnd(seed+k*2)*w,y0+rnd(seed+k*2+1)*h]);
 return SCAT[key]=pts.slice(0,max)}
function lawnExt(c0,c1,tuft){if(!VERT||VBOT<=H)return;const e=VBOT-H+60;g.fillStyle=lin(H-10,VBOT,c0,c1);g.fillRect(-300,H-12,W+600,e+12);
 for(let k=0,y=H;y<VBOT+40;k++){const hh=40+k*14;if(k%2){g.globalAlpha=.25;g.fillStyle=c1;g.fillRect(-300,y,W+600,hh);g.globalAlpha=1}y+=hh}
 g.strokeStyle=tuft;g.lineCap='round';g.lineWidth=4;for(const [x,y] of scatter(1200,VL,H+30,VR-VL,e,95,60)){g.beginPath();g.moveTo(x-8,y);g.lineTo(x-12,y-20);g.moveTo(x,y);g.lineTo(x,y-26);g.moveTo(x+8,y);g.lineTo(x+13,y-18);g.stroke()}
 scatter(1220,VL,H+50,VR-VL,e*.85,170,14).forEach(([x,y],k)=>{for(let j=0;j<5;j++)el(x+Math.cos(j*1.257)*9,y+Math.sin(j*1.257)*9,7,7,['#ff7aa2','#ffd23f','#fff','#b48cff'][k%4]);el(x,y,5,5,'#ffcf33')})}
function vsun(x0,y0){return VERT?[VR-180,VTOP+260]:[x0,y0]}
function vclouds(t){if(!VERT||VTOP>=-80)return;for(let i=0;i<4;i++)cloud(VL+((rnd(i+60)*(VR-VL)+t*(6+i*2))%(VR-VL+300))-150,VTOP+120+i*(-VTOP-60)/4+rnd(i+61)*60,.8+rnd(i+62)*.6,.9)}
function extendSky(){const T=g.getTransform(),c=g.canvas,top=Math.ceil(T.f)+2;if(top<=0)return;g.save();g.setTransform(1,0,0,1,0,0);g.drawImage(c,0,top,c.width,2,0,0,c.width,top);g.restore()}
function drawFrame(story,si,t){
 LAYOUT={faces:[],props:[],feet:[],bubbles:[],hands:[]};CUR_WHO=null;
 const sc=story.scenes[si],p=t/sc.duration;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;TOD=sc.tod||'day';VTOP=0;VBOT=H;VL=0;VR=W;
 const acts=(sc.actors||[]).map(a=>{const from=a.from??a.x,move=ease(t/(sc.duration*.55));const c=story.characters[a.who];
  const ay=(a.yfrom!=null?a.yfrom+((a.y??.84)-a.yfrom)*move:(a.y??.84))-(sc.text?.065:0);
  return{a,c,from,move,px:(from+(a.x-from)*move)*W,ay,moving:from!==a.x&&move<1}});
 // الكاميرا: wide كما كان، medium/close تقترب وتتبع الشخصية المحددة في focus
 const Z=SHOTZ[sc.shot||'wide']||1,[z0,z1]=sc.zoom||(sc.shot&&sc.shot!=='wide'?[1,1.04]:[1,1.07]),z=Z*(z0+(z1-z0)*ease(p));
 const fo=sc.focus&&acts.find(o=>o.a.who===sc.focus);g.save();
 // كاميرا حية (computeBeatCamera من explainer-video، MIT): انجراف يدوي خفيف جداً وميلان ضئيل يتغيران ببطء،
 // فلا تبدو اللقطة صورة ثابتة. بلا «ضربة» عند القطع ولا اهتزاز (هدوء لعين الطفل)، والدفع للأمام موجود أصلاً في z0→z1
 if(typeof EXV!=='undefined'&&!sc.still){const cam=EXV.computeBeatCamera(t,[],{baseZoom:1,pushZoom:0,punchZoom:0,punchShake:0,driftX:7,driftY:5,seed:31*si+7});
  g.translate(VW/2,VH/2);g.rotate(cam.angle);g.scale(1.012,1.012);g.translate(-VW/2+cam.x,-VH/2+cam.y)}
 if(VERT){let base=SHOTV[sc.shot||'wide']||1.08,fx=W/2,fy=H*.62;
  // اللقطة الواسعة تتسع لكل من على الأرض وتقترب حين يقلّ عددهم
  // (الحافة تُحسب بالصورة الظلية لا بمركز الوجه: كانت أذن أو ذراع الطرفيّ تُقصّ قليلاً في لقطات الثلاثة — ep005/ep006/ep007s/ep008s)
  if(!fo){const os=acts.filter(o=>o.a.x>=0&&o.a.x<=1),Rs=o=>SIL_R*(o.c.scale||1)*((sc.props||[]).some(q=>q.held_by===o.a.who)?HOLD_R:1);
   if(os.length){const lo=Math.min(...os.map(o=>o.a.x*W-Rs(o))),hi=Math.max(...os.map(o=>o.a.x*W+Rs(o)));fx=(lo+hi)/2;if((sc.shot||'wide')==='wide')base=clamp(VW/((hi-lo+40)*Math.max(z0,z1)),.9,1.3)}}   // ×z1: الدفع البطيء للأمام يضيّق الإطار في آخر اللقطة
  const zz=base*(z0+(z1-z0)*ease(p));
  if(fo){const sc_=fo.c.scale||1;fx=fo.px;fy=fo.c.kind==='star'?fo.ay*H-200*sc_:fo.ay*H-(sc.shot==='close'?260:180)*sc_}
  // لا وجه نصفه في الإطار (درس ep005): إن اتسع الإطار للجميع نُزيحه قليلاً ليظهروا كاملين،
  // وإلا نُخرج الجار كله بدل أن يبقى مقطوعاً عند الحافة، ما دامت الشخصية المحددة ظاهرة
  if(fo)fx=keepWhole(fx,fo,acts,VW/2/zz,sc);
  fx=clamp(fx,VW/(2*zz),W-VW/(2*zz));let ys=VH*.6;const gb=VH-250;if(ys+(H-fy)*zz<gb)ys=gb-(H-fy)*zz;
  g.translate(VW/2,ys);g.scale(zz,zz);g.translate(-fx,-fy);VTOP=fy-ys/zz;VBOT=fy+(VH-ys)/zz;VL=fx-VW/2/zz;VR=fx+VW/2/zz}
 else if(Z===1&&!fo){g.translate(W/2,H*.62);g.scale(z,z);g.translate(-W/2,-H*.62)}
 else{let fx=W/2,fy=H*.62;if(fo){const sc_=fo.c.scale||1;fx=fo.px;fy=fo.c.kind==='star'?fo.ay*H-200*sc_:fo.ay*H-(sc.shot==='close'?280:200)*sc_}
  // درس ep008: الأفقي أيضاً. هنا نصف القطر هو الصورة الظلية كلها (أذن، كتف، الفانوس في اليد) لا الوجه وحده،
  // لأن المراجعة كانت ترى الوجه كاملاً بينما جسد الجار وفانوسه مقطوعان عند الحافة
  if(fo)fx=keepWhole(fx,fo,acts,W/2/z,sc);
  fx=clamp(fx,W/(2*z),W-W/(2*z));fy=clamp(fy,H/(2*z),H-H/(2*z));g.translate(W/2,H/2);g.scale(z,z);g.translate(-fx,-fy)}
 PAN=sc.pan?sc.pan[0]+(sc.pan[1]-sc.pan[0])*p:0;const CAM=g.getTransform();LAYOUT.cam=CAM;
 // عمق الميدان: الخلفية تضبب قليلاً في اللقطة المتوسطة والقريبة فتبرز الشخصية
 const dof=sc.shot==='close'?5:sc.shot==='medium'?3:0;
 const bgDraw=()=>{background(sc.background,t);if(sc.tin!=null&&!NOWC)WC.wash(sc.background);if((sc.effects||[]).includes('rainbow'))rainbow(t);if(VERT&&!PARK[sc.background]&&!OWN_GROUND.has(sc.background))extendGround()};
 if(dof)blurred(bgDraw,dof);else bgDraw();
 acts.forEach((o,i)=>{const {a,c,from,move,px,ay,moving}=o;
  CUR_WHO=a.who;
  const vis=sc.lipsync?cueAt(sc.lipsync[a.who],t):null;
  const talking=!sc.lipsync&&!sc.narrated&&sc.speaker===a.who&&t>.6&&t<sc.duration-1.2;
  const acting=(sc.acting||[]).some(q=>q[0]===a.who&&t>=q[1]&&t<q[2]);
  const walking=moving||a.action==='walk';let fc=a.face??(a.action==='walk'?1:(from!==a.x?Math.sign(a.x-from):1)),look=a.look;
  if(look==null){const sp=sc.lipsync&&Object.keys(sc.lipsync).find(w=>w!==a.who&&cueAt(sc.lipsync[w],t)!=='X');const tgt=sp&&acts.find(q=>q.a.who===sp);
   if(walking)look=fc*.75;else if(tgt)look=clamp((tgt.px-px)/450,-1,1)*.9;else{let best=null,bd=1e9;acts.forEach((q,j)=>{if(j!==i&&Math.abs(q.px-px)<bd){bd=Math.abs(q.px-px);best=q}});look=best?clamp((best.px-px)/450,-1,1)*.85:0}}
  const hold=(sc.props||[]).some(q=>q.held_by===a.who);
  const xAt=from!==a.x?(τ=>(from+(a.x-from)*ease(τ/(sc.duration*.55)))*W):null;
  const st={xAt,travel:moving,peakV:xAt?Math.abs(a.x-from)*W/(sc.duration*.55)*1.5:0,x:px,y:ay*H,mood:a.mood||'happy',action:walking&&c.kind!=='star'?'walk':(a.action||'idle'),talk:talking?Math.abs(Math.sin(t*13))*Math.abs(Math.sin(t*3.1)):0,vis,visM:sc.lipsync?visMorph(sc.lipsync[a.who],t):null,face:fc,look,moving:walking,hold,beat:sc.beat,bt:(sc.t0||0)+t,speaking:talking||acting||(vis&&vis!=='X'),listening:!!(sc.lipsync&&Object.keys(sc.lipsync).some(w=>w!==a.who&&cueAt(sc.lipsync[w],t)!=='X'))||(sc.acting||[]).some(q=>q[0]!==a.who&&t>=q[1]&&t<q[2])};
  // ضبابية الحركة: إن تحركت الشخصية بسرعة نرسمها عدة مرات داخل زمن الغالق (نصف إطار) ونمزجها
  const bY=τ=>{if(!JUMPY.includes(st.action))return 0;const h=hopState(st.action,{...st,bt:(sc.t0||0)+τ},τ,i*1.7);return h.dy-318*(h.sq-1)},f1=1/30;  // حركة الرأس: الحوض + المط والضغط
  const disp=Math.abs(bY(t)-bY(t-f1))+(xAt?Math.abs(xAt(t)-xAt(t-f1)):0)+(st.action==='spin'?28:0);
  if(disp>7&&c.kind!=='star'){const sp=st.action==='spin',N=disp>20&&!sp?5:3;
   // نسخ الضبابية متقاربة (درس مراجعة الشخصيات ١): نسختان متباعدتان تُظهران عينين مزدوجتين «شبحاً» عند الهبوط، فنقصّر الغالق حتى
   // لا تتجاوز المسافة بين نسختين متتاليتين GHOST_STEP
   const sh=Math.min(sp?.3:.5,(N-1)*GHOST_STEP/disp);
   motionBlur(tt=>{const s2={...st,bt:(sc.t0||0)+tt,x:xAt?xAt(tt):px};character(c,s2,tt,i*1.7);st.hand=s2.hand},t,N,f1*sh)}
  else character(c,st,t,i*1.7);
  o.hand=st.hand;
  if(a.bubble)bubble(a,c,px,ay*H,t,sc)});
 IN_PROPS=true;drawProps(sc,t,acts,story);IN_PROPS=false; // بعد الشخصيات: تُعرف مواضع الأيدي
 if(!sc.nofg){if(dof)blurred(()=>foreground(sc.background,t),dof*1.6,true);else foreground(sc.background,t)}
 effects(sc.effects,t,sc);g.restore();
 // غبار ضوئي عائم بثلاث طبقات عمق (drawBokehDust من explainer-video، MIT) في الأغاني والليل: يتلألأ ببطء (لا ومضات)
 if(typeof EXV!=='undefined'&&(sc.beat||TOD==='night')){const night=TOD==='night';
  EXV.drawBokehDust(g,VW,VH,(sc.t0||0)+t,{count:VERT?40:34,color:night?'#cfe0ff':'#fff4d6',accent:'#ffd56b',alpha:night?.38:.26,seed:900+(sc.beat?1:2)})}
 look(sc,story.scenes.slice(0,si).reduce((a,q)=>a+q.duration,0)+t);
 if(sc.title){const k=ease(t/.8),b=1+Math.sin(k*Math.PI)*.18;g.save();g.translate(VW/2,VERT?VH*.17:150);g.direction='rtl';g.textAlign='center';g.textBaseline='middle';g.font='bold 128px '+FONT;g.lineJoin='round';
  const fit=Math.min(1,(VW*.86)/(g.measureText(sc.title).width+40));g.scale(k*b*fit,k*b*fit);
  g.lineWidth=34;g.strokeStyle='#3b1d6e';g.strokeText(sc.title,0,0);g.lineWidth=14;g.strokeStyle='#fff';g.strokeText(sc.title,0,0);g.fillStyle=lin(-70,70,'#ffe44d','#ff6b35');g.fillText(sc.title,0,0);g.restore()}
 caption(sc,t);
 if(sc.tin==null&&sc.tout==null){const fade=Math.min(t/.35,(sc.duration-t)/.35,1);if(fade<1){g.fillStyle='rgba(20,10,45,'+(1-clamp(fade))+')';g.fillRect(0,0,VW,VH)}return}
 // مركز الدائرة: الشخصية المحددة، أو منتصف من في اللقطة (إحداثيات الشاشة عبر مصفوفة الكاميرا)
 let wx=W/2,wy=H*.55;if(fo){wx=fo.px;wy=fo.ay*H-170*(fo.c.scale||1)}else if(acts.length){wx=acts.reduce((a,o)=>a+o.px,0)/acts.length;wy=H*.6}
 const P=CAM.transformPoint(new DOMPoint(wx,wy)),cx=clamp(P.x,VW*.2,VW*.8),cy=clamp(P.y,VH*.25,VH*.75);
 const wi=TWIN[sc.tin]||0,wo=TWIN[sc.tout]||0;
 if(wi&&t<wi)transition(sc.tin,1-easeIO(t/wi),cx,cy,0,si-1);
 if(wo&&t>sc.duration-wo)transition(sc.tout,easeIO((t-sc.duration+wo)/wo),cx,cy,1,si);
}
// ---------- الانتقالات بين المشاهد (drawCutTransition من explainer-video، MIT، أُعيد رسمها بألوان الحلقة)
// k: مقدار التغطية (1 لحظة القطع). out=1 في آخر اللقطة، 0 في أول التالية؛ فالحركة متصلة عبر القطع
const TWIN={iris:.45,wipe:.42,page:.5};
function easeIO(x){x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}
let PAGE=null;
function pageSheet(){if(PAGE&&PAGE.width===VW)return PAGE;const c=document.createElement('canvas');c.width=VW;c.height=VH;const x=c.getContext('2d');
 x.fillStyle='#fbf3df';x.fillRect(0,0,VW,VH);const gr=WC.grain();if(gr){x.globalAlpha=.9;x.drawImage(gr,0,0,VW,VH);x.globalAlpha=1}
 const v=x.createRadialGradient(VW/2,VH/2,Math.min(VW,VH)*.3,VW/2,VH/2,Math.max(VW,VH)*.7);v.addColorStop(0,'rgba(255,255,255,.25)');v.addColorStop(1,'rgba(150,110,70,.16)');x.fillStyle=v;x.fillRect(0,0,VW,VH);
 return PAGE=c}
function transition(kind,k,cx,cy,out,seed){if(k<=0)return;g.save();g.setTransform(1,0,0,1,0,0);
 if(kind==='iris'){// دائرة الكرتون الكلاسيكية تنغلق على الشخصية، بحافة ذهبية رفيعة
  const R=Math.hypot(Math.max(cx,VW-cx),Math.max(cy,VH-cy))*1.03,r=Math.max(0,R*(1-Math.pow(k,1.25)));
  g.fillStyle='#2a1f4a';g.beginPath();g.rect(0,0,VW,VH);g.arc(cx,cy,r,0,TAU);g.fill('evenodd');
  if(r>4){g.strokeStyle='rgba(255,213,107,.85)';g.lineWidth=10;g.beginPath();g.arc(cx,cy,r+5,0,TAU);g.stroke()}}
 else if(kind==='page'){// صفحة كتاب تصعد: تغطي من الأسفل، ثم يكمل طرفها السفلي الصعود فتنكشف اللقطة التالية
  const wave=x=>18*Math.sin(x/VW*TAU*1.5+seed)+8*Math.sin(x/VW*TAU*4.3+seed*2);
  const yE=out?VH*(1-k):VH*k,top=out?yE:0,bot=out?VH:yE,lead=out?top:bot,sg=out?-1:1;
  g.beginPath();g.moveTo(0,out?VH+40:-40);for(let x=0;x<=VW;x+=24)g.lineTo(x,lead+wave(x));g.lineTo(VW,out?VH+40:-40);g.closePath();
  g.save();g.shadowColor='rgba(60,40,30,.35)';g.shadowBlur=40;g.shadowOffsetY=sg*14;g.fillStyle='#fbf3df';g.fill();g.restore();
  g.save();g.clip();g.drawImage(pageSheet(),0,0);
  const hl=g.createLinearGradient(0,lead,0,lead-sg*90);hl.addColorStop(0,'rgba(255,255,255,.6)');hl.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=hl;g.fillRect(0,Math.min(lead,lead-sg*90)-30,VW,150);g.restore()}
 else if(kind==='wipe'){// أشرطة مائلة تعبر من اليمين إلى اليسار: تدخل في آخر اللقطة وتخرج من الجهة الأخرى في أول التالية
  const S=.32*VH,bands=['#ffd56b','#ff9ec4','#8fd3ff'],bw=110,span=VW+S+bands.length*bw;
  const e=out?VW+S/2+bands.length*bw-k*span:VW+S/2+bands.length*bw-(2-k)*span;   // موضع الحافة الأمامية
  const quad=(x0,x1,c)=>{g.fillStyle=c;g.beginPath();g.moveTo(x0+S/2,0);g.lineTo(x1+S/2,0);g.lineTo(x1-S/2,VH);g.lineTo(x0-S/2,VH);g.closePath();g.fill()};
  if(out){quad(e+bands.length*bw,VW+S+40,'#6fb7f2');bands.forEach((c,j)=>quad(e+j*bw,e+(j+1)*bw+1,c))}
  else{const r=e+span;quad(-S-40,r-bands.length*bw,'#6fb7f2');bands.forEach((c,j)=>quad(r-(j+1)*bw,r-j*bw+1,c))}}
 g.restore()}
// ---------- مواضع المؤثرات الصوتية (تُولَّد أصواتها بـZzFX في make.py): نفس توقيت الحركة المرسومة بالضبط
window.sfxEvents=(story)=>{const EV=[];let T0=0;
 story.scenes.forEach((sc,si)=>{const d=sc.duration,dance=!!sc.beat,v=dance?.55:1,dt=1/120;
  (sc.actors||[]).forEach((a,i)=>{const act=a.action||'idle',ev=[],mv=a.from!=null&&a.from!==a.x?d*.55:0,pan=clamp(((a.x??.5)-.5)*1.4,-.8,.8),st=τ=>({beat:sc.beat,bt:(sc.t0||0)+τ});
   if(JUMPY.includes(act)){let p=hopState(act,st(0),0,i*1.7).dy;for(let τ=dt;τ<d-.3;τ+=dt){const y=hopState(act,st(τ),τ,i*1.7).dy;
     if(p>=0&&y<0&&act!=='hop')ev.push([T0+τ,'jump',pan,v]);if(p<0&&y>=0)ev.push([T0+τ,act==='hop'?'hop':'land',pan,act==='hop'?v*.6:v]);p=y}}
   if(act==='clap'){const k=τ=>Math.abs(Math.cos(sc.beat?TAU*((sc.t0||0)+τ)/sc.beat/2:τ*TAU*1.4));
    for(let τ=.4;τ<d-.3;τ+=dt)if(k(τ)<k(τ-dt)&&k(τ)<=k(τ+dt)&&k(τ)<.2)ev.push([T0+τ,'clap',pan,v])}
   if(act==='spin'){const per=sc.beat?sc.beat*4:1.6;for(let τ=.3;τ<d-.3;τ+=dt){const u=(((sc.t0||0)+τ)/per)%1,u0=(((sc.t0||0)+τ-dt)/per)%1;if(u<u0)ev.push([T0+τ,'whoosh',pan,v])}}
   for(const e of ev)if(e[0]-T0>=mv)EV.push(e)});
  for(const f of sc.effects||[]){if(f==='sparkles')for(let τ=.4;τ<d-.5;τ+=1.3)EV.push([T0+τ,'twinkle',Math.sin(τ*3)*.5,.8]);
   if(f==='hearts')EV.push([T0+.4,'pop',0,.9]);if(f==='confetti')EV.push([T0+.25,'party',0,1])}
  T0+=d});
 EV.sort((p,q)=>p[0]-q[0]);
 // الحركة المتزامنة (رقص جماعي) تُسمع صوتاً واحداً لا عدة أصوات متراكبة
 const out=[];for(const e of EV){const o=out.findLast?out.findLast(q=>q[1]===e[1]):null;if(o&&e[0]-o[0]<.1){o[2]=(o[2]+e[2])/2;o[3]=Math.min(1.2,o[3]+.1)}else out.push(e.slice())}
 return out};
window.sfxSamples=(params)=>{const o={};for(const k in params)o[k]=Array.from(ZZFX.buildSamples(...params[k]));return o};
window.layout=(story,si,t)=>{setFormat(story);drawFrame(story,si,t);
 // ضبابية الحركة ترسم الوجه عدة مرات: نبقي آخر رسمة لكل شخصية
 const last={};for(const f of LAYOUT.faces)if(f.who)last[f.who]=f;
 return {W:VW,H:VH,faces:Object.values(last),props:LAYOUT.props,feet:LAYOUT.feet,hands:LAYOUT.hands||[],bubbles:LAYOUT.bubbles||[],view:[VL,VTOP,VR,VBOT]}};
window.frame=(story,si,t)=>{setFormat(story);drawFrame(story,si,t);return cv.toDataURL('image/jpeg',.93).split(',')[1]};
