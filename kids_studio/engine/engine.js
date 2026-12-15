const W=1920,H=1080,cv=document.getElementById('c');let g=cv.getContext('2d'); // g يتبدل مؤقتاً للرسم في لوحة جانبية (blurred)
const TAU=Math.PI*2, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), ease=t=>{t=clamp(t);return t*t*(3-2*t)};
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const el=(x,y,rx,ry,fill,rot=0)=>{g.beginPath();g.ellipse(x,y,rx,ry,rot,0,TAU);g.fillStyle=fill;g.fill()};
const rad=(x,y,r,a,b)=>{const q=g.createRadialGradient(x-r*.3,y-r*.4,r*.1,x,y,r*1.15);q.addColorStop(0,a);q.addColorStop(1,b);return q};
const lin=(y0,y1,a,b)=>{const q=g.createLinearGradient(0,y0,0,y1);q.addColorStop(0,a);q.addColorStop(1,b);return q};
const glow=(x,y,r,c)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(1,'rgba(255,255,255,0)');el(x,y,r,r,q)};

let PAN=0;const wrapX=(x,sh)=>{const P=W+600;return(((x-sh+300)%P)+P)%P-300};
const SKY={day:['#49b6f5','#d9f4ff'],sunset:['#6a5acd','#ffb37a'],night:['#0b1445','#3d4c9e'],dawn:['#8fc7ff','#ffe3c2']};
function hill(base,amp,freq,ph,c1,c2,sh=0){g.beginPath();g.moveTo(-300,H+300);for(let x=-300;x<=W+300;x+=20)g.lineTo(x,base+Math.sin((x+sh)*freq+ph)*amp);g.lineTo(W+300,H+300);g.fillStyle=lin(base-amp,H,c1,c2);g.fill()}
function cloud(x,y,s,a){g.save();g.globalAlpha=a;for(const [dx,dy,r] of [[0,0,60],[65,-28,75],[140,0,58],[70,18,70]])el(x+dx*s,y+dy*s,r*s,r*s*.8,'#fff');g.restore()}
function tree(x,y,s,leaf,t){g.fillStyle='#7a4a2b';g.fillRect(x-18*s,y-150*s,36*s,160*s);const sw=Math.sin(t*1.3+x)*6*s;
 for(const [dx,dy,r] of [[-65,-170,75],[65,-170,75],[0,-240,100],[0,-160,85]])el(x+dx*s+sw,y+dy*s,r*s,r*s,rad(x+dx*s+sw,y+dy*s,r*s,leaf[0],leaf[1]))}
function background(bg,t){
 if(NEWBG[bg]){NEWBG[bg](t);return}
 const night=bg==='night'; const s=SKY[bg]||SKY.day;
 g.fillStyle=lin(0,800,s[0],s[1]);g.fillRect(-300,-300,W+600,H+600);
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
function face(mood,t,talk,seed,look=0,nose=null,vis=null,opt={}){
 const blink=mood==='sleepy'?.1:mood==='proud'?.55:(((t+seed)%3.4)<.13?.1:1),laugh=mood==='laugh',shy=mood==='shy',think=mood==='thinking',cry=mood==='crying';
 g.save();g.translate(look*22,0);g.scale(1-Math.abs(look)*.1,1);
 const BR={happy:[-54,0],sad:[-48,.55],surprised:[-68,0],worried:[-52,.5],shy:[-50,.15],sleepy:[-46,0],laugh:[-60,-.1],angry:[-40,-.75],proud:[-62,-.15],thinking:[-58,.25],crying:[-46,.7]},[by,tilt]=BR[mood]||BR.happy;
 g.lineCap='round';
 for(const sx of [-1,1]){const ex=sx*50,ey=-14,R=(mood==='surprised'?34:29)*EYE;
  if(laugh){g.strokeStyle='#2a1b3d';g.lineWidth=10;g.beginPath();g.arc(ex,ey+10,27,Math.PI*1.12,Math.PI*1.88);g.stroke()}
  else{el(ex,ey,R,R*1.12*blink,'#fff');const px=ex+3+look*9+(think?8:0),py=ey+3+(shy?9:0)-(think?10:0)+(mood==='angry'?4:0);el(px,py,R*.68,R*.8*blink,blink===1?rad(px,py,R*.68,'#6b4a96','#1c1030'):'#2a1b3d');
   if(blink>.5&&blink<1){el(px-9,py-6*blink,9,9*blink,'#fff');g.strokeStyle='#2a1b3d';g.lineWidth=6;g.beginPath();g.moveTo(ex-R,ey-R*1.12*blink+R*.3);g.quadraticCurveTo(ex,ey-R*1.25*blink,ex+R,ey-R*1.12*blink+R*.3);g.stroke()}
   if(blink===1){el(px,py+2,R*.36,R*.42,'#140a24');el(px-11,py-14,12,12,'#fff');el(px+11,py+11,5.5,5.5,'#fff');
    g.strokeStyle='#2a1b3d';g.lineWidth=5;g.beginPath();g.ellipse(ex,ey,R,R*1.12,0,Math.PI*1.12,Math.PI*1.88);g.stroke();
    if(opt.lashes){g.lineWidth=5;for(const k of [0,1,2]){const a=-Math.PI/2+sx*(.55+k*.28),bx=ex+Math.cos(a)*R,by=ey+Math.sin(a)*R*1.12;g.beginPath();g.moveTo(bx,by);g.lineTo(bx+Math.cos(a)*14,by+Math.sin(a)*14);g.stroke()}}}}
  const bb=Math.sin(t*2.2+seed)*1.5,ix=ex-sx*22,iy=ey+by-tilt*18+bb,ox=ex+sx*22,oy=ey+by+tilt*14+bb;
  g.strokeStyle='#4a2f45';g.lineWidth=7;g.beginPath();g.moveTo(ix,iy);g.quadraticCurveTo((ix+ox)/2,Math.min(iy,oy)-7,ox,oy);g.stroke()}
 const bl=shy||mood==='angry'?'rgba(255,70,120,.72)':'rgba(255,90,130,.45)';el(-86,36,shy?28:22,shy?16:13,bl);el(86,36,shy?28:22,shy?16:13,bl);
 if(cry){for(const sx of [-1,1]){const k=(t*1.6+seed+sx)%1;g.fillStyle='rgba(110,190,255,.85)';g.beginPath();g.roundRect(sx*58-7,20,14,30+k*60,7);g.fill();el(sx*58,55+k*60,10,13,'rgba(110,190,255,'+(1-k)+')')}}
 g.strokeStyle='#4a2033';g.lineWidth=7;g.beginPath();
 if(vis&&vis!=='X'){mouthShape(vis)}
 else if(talk>.15||mood==='surprised'){el(0,52,17,mood==='surprised'?24:7+talk*18,'#7a1f3d');el(0,60,10,5+talk*3,'#ff7b93')}
 else if(laugh){g.beginPath();g.moveTo(-36,32);g.quadraticCurveTo(0,96,36,32);g.closePath();g.fillStyle='#7a1f3d';g.fill();g.save();g.clip();el(0,70,20,13,'#ff7b93');g.restore()}
 else if(mood==='worried'){g.beginPath();for(let x=-22;x<=22;x+=2){const y=62+Math.sin(x*.4+t*7)*3;x===-22?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}
 else if(mood==='sad'){g.arc(0,70,24,Math.PI*1.2,Math.PI*1.8);g.stroke()}
 else if(mood==='angry'){g.arc(0,84,30,Math.PI*1.28,Math.PI*1.72);g.stroke()}
 else if(cry){g.beginPath();for(let x=-24;x<=24;x+=2){const y=56+Math.sin(x*.35+t*9)*4;x===-24?g.moveTo(x,y):g.lineTo(x,y)}for(let x=24;x>=-24;x-=2)g.lineTo(x,72+Math.sin(x*.2)*3);g.closePath();g.fillStyle='#7a1f3d';g.fill()}
 else if(think){g.moveTo(-14,52);g.quadraticCurveTo(6,46,24,42);g.stroke()}
 else if(mood==='proud'){g.arc(0,24,40,Math.PI*.18,Math.PI*.82);g.stroke()}
 else if(shy){g.arc(10,34,20,Math.PI*.25,Math.PI*.8);g.stroke()}
 else{g.arc(0,30,32,Math.PI*.2,Math.PI*.8);g.stroke()}
 if(nose)el(0,22,13,9,nose);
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
 const u=((((BT+(st.beat?0:seed*.37))/period)%1)+1)%1,top=action==='hop'?70:140;
 if(u<.14){const k=Math.sin(u/.14*Math.PI);return{dy:k*10,sq:1-.13*k}}
 if(u<.86){const a=(u-.14)/.72,h=4*a*(1-a);return{dy:-h*top,sq:1+.11*(1-h)}}
 const k=Math.sin((u-.86)/.14*Math.PI);return{dy:k*9,sq:1-.15*k}}
function hopDy(action,st,t,seed){return hopState(action,st,t,seed).dy}
// إيماءة تلقائية من المزاج حين لا توجد حركة
const MOOD_GEST={thinking:'think',shy:'shy',angry:'fists',proud:'akimbo',crying:'wipe',surprised:'cheeks'};
function handTarget(gs,sx,o){
 const {t,bp,beat,walk,ph2,air}=o,rest=[112+(walk?Math.sin(ph2+(sx>0?0:Math.PI))*30:0),-62-(walk?Math.cos(ph2+(sx>0?0:Math.PI))*8:0)];
 switch(gs){
  case 'wave':return sx>0?[150+Math.sin(beat?bp:t*11)*28,-292]:rest;
  case 'hold':return sx>0?[150,-150]:rest;
  case 'point':return sx>0?[198,-192]:rest;
  case 'point_self':return sx>0?[16,-138]:rest;
  case 'clap':{const k=Math.abs(Math.cos(beat?bp/2:t*TAU*1.4));return[16+72*k,-182]}
  case 'arms_up':return[118+Math.sin(bp+(sx>0?0:Math.PI))*18,-398];
  case 'cheer':return[132,-320-air*50];
  case 'jump':return[132,-200-air*150];
  case 'hop':return[120,-92-air*90];
  case 'hug':return[196,-205];
  case 'spin':return[178,-215];
  case 'think':return sx>0?[44,-232]:[36,-112];
  case 'shy':return[22+Math.sin(t*4+sx)*6,-98];
  case 'fists':return[108,-56];
  case 'akimbo':return[80,-72];
  case 'wipe':return sx>0?[60,-292+Math.sin(t*5)*12]:rest;
  case 'cheeks':return[120,-252];
  default:return rest}}
// ---------- اليدان: كف بثلاثة أصابع وإبهام (يد كرتونية)، بأوضاع: مفتوحة، إشارة، قبضة، ممسكة، استرخاء
function handPose(gest,sx,holding,speak){
 if(holding)return 'grip';
 if(gest==='point')return sx>0?'point':'relax';
 if(gest==='point_self')return sx>0?'point':'relax';
 if(gest==='fists'||gest==='akimbo')return 'fist';
 if(gest==='shy'||gest==='think')return 'grip';
 if(gest==='idle')return speak&&sx>0?'open':'relax';
 return 'open'}
function hand(x,y,a,pose,sx,o){
 const cap=(x0,y0,len,w,rot)=>{g.save();g.translate(x0,y0);g.rotate(rot);g.beginPath();g.roundRect(-w/2,-w/2,len+w/2,w,w/2);g.fillStyle=o.fill;g.fill();g.lineWidth=5;g.strokeStyle=o.ol;g.stroke();g.restore()};
 g.save();g.translate(x,y);g.rotate(a);g.scale(1.3,1.3);const up=-sx; // الإبهام نحو الأعلى في الحالتين
 if(pose==='point'){
  cap(14,up*-2,38,14,0);                                   // السبابة ممدودة
  g.beginPath();g.ellipse(10,0,22,20,0,0,TAU);g.fillStyle=o.fill;g.fill();g.lineWidth=5;g.strokeStyle=o.ol;g.stroke();
  cap(6,up*14,14,13,up*-.9);                               // الإبهام
  g.lineWidth=4;g.beginPath();g.arc(18,up*-12,7,0,Math.PI);g.stroke()}
 else if(pose==='fist'||pose==='grip'){
  g.beginPath();g.ellipse(10,0,pose==='fist'?21:23,pose==='fist'?19:21,0,0,TAU);g.fillStyle=o.fill;g.fill();g.lineWidth=5;g.strokeStyle=o.ol;g.stroke();
  g.lineWidth=4;for(const k of [-8,2,12]){g.beginPath();g.moveTo(22,k*up*-1);g.lineTo(30,k*up*-1);g.stroke()}
  cap(4,up*15,12,13,up*-.7)}
 else{ // open / relax
  const sp=pose==='open'?.42:.2,len=pose==='open'?20:13;
  for(const k of [-1,0,1])cap(18,k*11,len+(k===0?4:0),15,k*sp);
  g.beginPath();g.ellipse(8,0,21,22,0,0,TAU);g.fillStyle=o.fill;g.fill();g.lineWidth=5;g.strokeStyle=o.ol;g.stroke();
  // يغطي جذور الأصابع حتى تبدو قطعة واحدة
  g.beginPath();g.ellipse(12,0,15,18,0,0,TAU);g.fill();
  cap(0,up*17,15,14,up*-(pose==='open'?1.1:.7));
  if(o.paw&&pose==='open')el(10,0,8,7,o.inner)}
 g.restore()}
function character(c,st,t,seed){
 const {x,y,mood,talk}=st,s=c.scale||1,lk=(st.look||0)*(st.face||1),action=st.action,walk=action==='walk';
 const hs=hopState(action,st,t,seed),dt_=.07,hs0=hopState(action,{...st,bt:st.bt!=null?st.bt-dt_:undefined},t-dt_,seed);
 const lag=clamp((hs.dy-hs0.dy)/dt_/1400,-1,1),air=clamp(-hs.dy/140,0,1);
 const ph2=t*TAU*1.7+seed,BTm=st.bt??t,bp=st.beat?TAU*BTm/st.beat:t*TAU*1.6;
 let dy=hs.dy,sq=hs.sq,tilt=0,sway=0,fc=st.face||1,spinX=1;
 if(!JUMPY.includes(action)){sq=1+Math.sin(t*2.6+seed)*.022;sway=Math.sin(t*.9+seed)*5}
 if(walk){dy=-Math.abs(Math.sin(ph2))*18;sq=1-Math.abs(Math.cos(ph2))*.04;tilt=.06;sway=0}
 const gest=action==='idle'?(MOOD_GEST[mood]||'idle'):action;
 if(gest==='fists')dy-=Math.max(0,Math.sin(t*7+seed))*6;
 if(mood==='laugh')dy-=Math.abs(Math.sin(t*9+seed))*12;
 if(action==='spin'){const per=st.beat?st.beat*4:1.6,u=(((BTm/per)%1)+1)%1,cz=Math.cos(u*TAU);fc*=cz>=0?1:-1;spinX=Math.max(.22,Math.abs(cz))}
 const speak=st.speaking?1:0,listen=st.listening&&!speak?1:0;
 const go={t,bp,beat:st.beat,walk,ph2,air},enter=easeOutBack(clamp((t-.05)/.45));
 const hands=[-1,1].map(sx=>{let g_=gest;if(sx>0&&st.hold&&!['wave','point','clap','arms_up','hug','spin','cheer'].includes(gest))g_='hold';
  const r=handTarget('idle',sx,go),tg=handTarget(g_,sx,go);let hx=r[0]+(tg[0]-r[0])*enter,hy=r[1]+(tg[1]-r[1])*enter;
  if(sx>0&&speak&&g_==='idle'){const e=.55+.45*Math.sin(t*2.3+seed);hx+=(160-hx)*e*.8;hy+=(-205-hy)*e*.8}  // إيماءة الكلام
  return[hx,hy]});
 if(c.kind==='star'){starChar(c,st,t,seed,{fc,spinX,dy:JUMPY.includes(action)?hs.dy:0,sq,speak,listen});return}
 const [light,dark,inner]=LOOK[c.kind]||LOOK.rabbit,ol=OUT[c.kind]||'#555';
 const LEG=c.kind==='bear'?22:26;   // ساقان قصيرتان ظاهرتان (نِسب طفل صغير)
 el(x+sway*s,y+8,120*s*(1+Math.min(0,dy)/500),24*s,'rgba(0,0,0,.2)');
 g.save();g.translate(x+sway*s,y+dy*s);g.scale(fc*spinX,1);g.scale(s*(2-sq),s*sq);g.rotate(tilt);g.lineJoin='round';g.lineCap='round';
 const skin=()=>rad(-28,-150-LEG,190,light,dark);   // تدرج واحد للجسد والأطراف: تبدو قطعة واحدة
 const blob=(bx,by,rx,ry,rot=0,fill)=>{g.beginPath();g.ellipse(bx,by,rx,ry,rot,0,TAU);g.fillStyle=fill||rad(bx,by,Math.max(rx,ry),light,dark);g.fill();g.lineWidth=7;g.strokeStyle=ol;g.stroke()};
 const shade=(bx,by,rx,ry)=>{g.save();g.beginPath();g.ellipse(bx,by,rx,ry,0,0,TAU);g.clip();el(bx+rx*.4,by+ry*.5,rx,ry*.8,'rgba(70,30,90,.12)');el(bx-rx*.38,by-ry*.48,rx*.3,ry*.17,'rgba(255,255,255,.5)',-.55);g.restore()};
 // الجذع: شكل كمثرى (أضيق عند الكتفين، أعرض عند الوركين) بدل البيضة
 const torso=()=>{g.beginPath();g.moveTo(0,-196);g.bezierCurveTo(58,-196,84,-156,92,-104);g.bezierCurveTo(101,-46,72,-4,0,-4);g.bezierCurveTo(-72,-4,-101,-46,-92,-104);g.bezierCurveTo(-84,-156,-58,-196,0,-196);g.closePath()};
 // طرف عام مستدق بمفصل (مرفق/ركبة) ينثني نحو dir، يعيد اتجاه نهايته
 const limb=(S,E,dir,bend,w0,w1,join)=>{const dx=E[0]-S[0],dy_=E[1]-S[1],L=Math.hypot(dx,dy_)||1;
  const n1=[-dy_/L,dx/L],n=(n1[0]*dir[0]+n1[1]*dir[1])>=0?n1:[-n1[0],-n1[1]],bb=bend+Math.max(0,110-L)*.25;
  const C=[(S[0]+E[0])/2+n[0]*bb,(S[1]+E[1])/2+n[1]*bb];
  const P=u=>[(1-u)*(1-u)*S[0]+2*u*(1-u)*C[0]+u*u*E[0],(1-u)*(1-u)*S[1]+2*u*(1-u)*C[1]+u*u*E[1]];
  const T_=u=>{const x=2*(1-u)*(C[0]-S[0])+2*u*(E[0]-C[0]),y=2*(1-u)*(C[1]-S[1])+2*u*(E[1]-C[1]),l=Math.hypot(x,y)||1;return[x/l,y/l]};
  const W_=u=>w0+(w1-w0)*u+Math.sin(u*Math.PI)*3,A=[],B=[];
  for(let k=0;k<=18;k++){const u=k/18,p_=P(u),t_=T_(u),w=W_(u);A.push([p_[0]-t_[1]*w,p_[1]+t_[0]*w]);B.push([p_[0]+t_[1]*w,p_[1]-t_[0]*w])}
  const path=()=>{g.beginPath();g.moveTo(A[0][0],A[0][1]);A.forEach(q=>g.lineTo(q[0],q[1]));for(let k=B.length-1;k>=0;k--)g.lineTo(B[k][0],B[k][1]);g.closePath()};
  path();g.fillStyle=skin();g.fill();
  g.save();path();g.clip();g.lineWidth=14;g.strokeStyle='rgba(70,30,90,.13)';g.beginPath();B.forEach((q,k)=>k?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.stroke();g.restore();
  // الحدّ الخارجي: لا خط عند المفصل داخل الجسد، فيخرج الطرف من الجسد بلا درز
  g.lineWidth=6;g.strokeStyle=ol;
  if(join){for(const clipOut of [()=>{torso()},()=>{g.beginPath();g.arc(S[0],S[1],w0+16,0,TAU)}]){
    g.save();g.beginPath();g.rect(-700,-900,1400,1200);clipOut();g.clip('evenodd');path();g.stroke();g.restore()}
   // نصف الكتف الملاصق للجسد بلون الجسد نفسه
  }else{path();g.stroke()}
  return T_(1)};
 // ---- الساقان والقدمان: القدم تثبت على الأرض حين ينخفض الجسد (تحضير القفز والمشي) وتتدلى في الهواء
 const ground=dy>=0||walk,baseY=dy>=0?-dy/sq:Math.min(10,-dy/sq*.06)+8*air;
 let f1=[-46,baseY],f2=[46,baseY],lift=[0,0];
 if(walk){const sw=Math.sin(ph2),cw=Math.cos(ph2);lift=[Math.max(0,cw)*26,Math.max(0,-cw)*26];f1=[-46+sw*30,baseY-lift[0]];f2=[46-sw*30,baseY-lift[1]]}
 if(gest==='spin'){f1[1]-=Math.max(0,Math.sin(bp*2))*10}
 // الذيل خلف كل شيء
 g.save();g.translate(0,-LEG);
 if(c.kind==='cat'){const tx=165+Math.sin(t*(walk?6:3))*(walk?40:30)+lag*30,ty=-195+lag*70;
  for(const [w,col] of [[44,ol],[32,dark]]){g.lineWidth=w;g.strokeStyle=col;g.beginPath();g.moveTo(70,-62);g.quadraticCurveTo(195,-62,tx,ty);g.stroke()}
  for(const k of [.45,.7]){g.strokeStyle='rgba(150,70,10,.35)';g.lineWidth=8;const qx=(1-k)*(1-k)*70+2*k*(1-k)*195+k*k*tx,qy=(1-k)*(1-k)*-62+2*k*(1-k)*-62+k*k*ty;g.beginPath();g.arc(qx,qy,13,0,Math.PI);g.stroke()}
  el(tx,ty,18,18,'#fff2dc')}
 g.restore();
 [[f1,-1,lift[0]],[f2,1,lift[1]]].forEach(([f,sx,lf])=>{
  const hip=[sx*40,-34-LEG],foot=[f[0],f[1]-24];
  limb(hip,foot,[sx,0],10,c.kind==='bear'?30:26,c.kind==='bear'?24:20,false);
  g.save();g.translate(f[0]+(c.kind==='rabbit'?12:8),f[1]-16);g.rotate(-lf/26*.35);
  blob(0,0,c.kind==='rabbit'?56:46,24,0,skin());el(-10,-10,c.kind==='rabbit'?26:20,7,'rgba(255,255,255,.35)');
  if(c.kind!=='rabbit')for(let k=-1;k<=1;k++)el(k*14+10,-4,6,6,inner);else el(16,2,14,9,inner);
  g.restore()});
 // ---- الجسد (مرفوع بطول الساقين)
 g.translate(0,-LEG);
 if(c.kind==='rabbit')blob(-86,-56,26,24,0,'#ffffff');
 torso();g.fillStyle=skin();g.fill();g.lineWidth=7;g.strokeStyle=ol;g.stroke();
 g.save();torso();g.clip();el(46,-40,100,90,'rgba(70,30,90,.11)');el(-42,-150,22,34,'rgba(255,255,255,.45)',.35);g.restore();
 el(0,-80,58,66,c.kind==='rabbit'?'#fff':inner);
 if(c.acc==='belly')el(0,-70,6,6,'rgba(90,55,30,.5)');
 if(c.scarf){g.fillStyle=c.scarf;g.strokeStyle='rgba(0,0,0,.25)';g.lineWidth=4;g.beginPath();g.roundRect(-76,-198,152,36,18);g.fill();g.stroke();
  g.beginPath();g.roundRect(24,-184,32,80+Math.sin(t*(walk?9:4))*(walk?16:6)-lag*22,14);g.fill();g.stroke()}
 // ---- الذراعان: الكتف يرتفع مع رفع اليد، واليد تتأخر قليلاً عن حركة الجسد (متابعة)
 const arm=(sx,h)=>{const hx=sx*(h[0]),hy=h[1]+lag*46,raise=clamp((-h[1]-180)/160,0,1),S=[sx*(66+raise*4),-152-raise*16];
  const d=limb(S,[hx,hy],[sx,.35],(gest==='akimbo'?58:gest==='fists'?28:20),c.kind==='bear'?21:18,c.kind==='bear'?14:12,true);
  hand(hx,hy,Math.atan2(d[1],d[0]),handPose(gest,sx,!!st.hold&&sx>0,speak),sx,{fill:skin(),ol,inner,paw:c.kind!=='rabbit'})};
 // الذراعان خلف الرأس إلا حين تلمس اليد الوجه أو تصفق أمامه
 const front=['think','wipe','cheeks','clap'].includes(gest),low=hands.map(()=>!front);
 [-1,1].forEach((sx,k)=>{if(low[k])arm(sx,hands[k])});
 // الرأس
 g.save();g.translate(0,-292);
 const nod=speak*Math.sin(t*6.5+seed)*.035+listen*Math.max(0,Math.sin(t*2.4+seed))*.05;
 g.rotate(Math.sin(t*1.8+seed)*.04+(mood==='sad'||mood==='crying'?.08:0)+(mood==='shy'?.09:0)+(mood==='worried'?-.04:0)+(mood==='proud'?-.1:0)+(mood==='angry'?.05:0)+(gest==='think'?.12:0)+lk*.04-lag*.06);
 g.translate(0,nod*120);
 for(const sx of [-1,1]){
  if(c.kind==='rabbit'){const droop=mood==='sad'||mood==='crying'?.9:.17,a=sx*(droop+Math.sin(walk?t*9+sx:t*2.3+sx)*(walk?.12:.05)+lag*.45);
   g.save();g.translate(sx*55,-90);g.rotate(a);blob(0,-100,38,125);el(0,-96,18,92,inner);g.restore()}
  else if(c.kind==='cat'){g.beginPath();g.moveTo(sx*125,-30);g.lineTo(sx*118,-168);g.lineTo(sx*30,-110);g.closePath();g.fillStyle=dark;g.fill();g.lineWidth=7;g.strokeStyle=ol;g.stroke();
   g.beginPath();g.moveTo(sx*106,-62);g.lineTo(sx*104,-134);g.lineTo(sx*56,-104);g.closePath();g.fillStyle=inner;g.fill()}
  else{blob(sx*98,-92,48,48);el(sx*98,-92,26,26,inner)}}
 blob(0,0,138,122);shade(0,0,138,122);
 if(c.acc==='tuft'){g.strokeStyle=ol;g.lineWidth=7;for(const k of [-1,0,1]){g.beginPath();g.moveTo(k*14,-118);g.quadraticCurveTo(k*30+8,-150,k*22+16,-160);g.stroke()}}
 if(c.kind==='bear'||c.kind==='cat')el(lk*22,45,c.kind==='bear'?70:62,c.kind==='bear'?50:44,inner);
 face(mood,t,st.talk,seed,lk,c.kind==='rabbit'?'#ff7ba5':'#4a2033',st.vis,{lashes:c.acc==='lashes'||c.acc==='flower',kind:c.kind});
 if(c.kind==='cat'){g.strokeStyle='rgba(90,40,10,.55)';g.lineWidth=4;for(const sx of [-1,1])for(const k of [-1,0,1]){g.beginPath();g.moveTo(lk*22+sx*70,40+k*10);g.lineTo(lk*22+sx*128,30+k*18);g.stroke()}}
 if(c.acc==='flower'){g.save();g.translate(-78,-118);for(let k=0;k<5;k++){const a=k*TAU/5;el(Math.cos(a)*15,Math.sin(a)*15,12,12,'#ff8fc8')}el(0,0,10,10,'#ffd43b');g.restore()}
 if(mood==='sad'){const k=(t*.8+seed)%1;el(-62,25+k*55,8,12,'rgba(110,190,255,'+(1-k)+')')}
 g.restore();
 [-1,1].forEach((sx,k)=>{if(!low[k])arm(sx,hands[k])});
 g.restore();
 const H1=hands[1];st.hand=[x+sway*s+fc*spinX*s*(2-sq)*H1[0],y+dy*s+s*sq*(H1[1]+lag*46-LEG)];
}
// النجمتان: حدّ مزدوج، تظليل، ولمعة تلمع حولها نجوم صغيرة، وماما برموش
function starChar(c,st,t,seed,o){
 const {x,y,mood}=st,s=c.scale||1,fy=y-200+Math.sin(t*2+seed)*22+o.dy;
 st.hand=[x+o.fc*150*s,fy+40*s];glow(x,fy,260*s,mood==='sad'?'rgba(190,200,255,.4)':'rgba(255,235,120,.75)');
 g.save();g.translate(x,fy);g.scale(s*o.spinX*(2-o.sq),s*o.sq);g.rotate(Math.sin(t*1.7)*.09+(st.moving?o.fc*.18:0)+o.speak*Math.sin(t*6)*.04);
 star(0,0,165,92);g.lineJoin='round';g.lineWidth=50;g.strokeStyle=OUT.star;g.stroke();g.lineWidth=36;g.strokeStyle='#ffcf33';g.stroke();g.fillStyle=rad(0,0,165,'#fff8b8','#ffcf33');g.fill();
 g.save();star(0,0,165,92);g.clip();el(70,90,150,110,'rgba(230,140,0,.16)');el(-60,-70,40,22,'rgba(255,255,255,.55)',-.6);g.restore();
 if(c.acc==='sparkle')for(let i=0;i<4;i++){const a=t*1.2+i*TAU/4,r=215;g.save();g.translate(Math.cos(a)*r,Math.sin(a)*r*.6);star(0,0,16,6);g.fillStyle='#fff7b0';g.fill();g.restore()}
 g.scale(.8,.8);face(mood,t,st.talk,seed,(st.look||0)*.6,null,st.vis,{lashes:c.acc==='lashes',kind:'star'});g.restore()}
// ---------- الأغراض: طائرة ورقية، كرة، فانوس، فنجان، مظلة، فرشاة أسنان، بالون
function prop(kind,x,y,s,t,o={}){
 g.save();g.translate(x,y);g.scale(s,s);g.lineJoin='round';g.lineCap='round';
 if(kind==='kite'){const sw=Math.sin(t*2.1)*.16;g.rotate(sw);
  const Q=[['#ff4d6d',[0,-95],[-70,0]],['#ffd43b',[0,-95],[70,0]],['#3a86ff',[0,125],[-70,0]],['#8ac926',[0,125],[70,0]]];
  for(const [c,a,b] of Q){g.beginPath();g.moveTo(0,0);g.lineTo(...a);g.lineTo(...b);g.closePath();g.fillStyle=c;g.fill()}
  g.strokeStyle='#5c3b1e';g.lineWidth=6;g.beginPath();g.moveTo(0,-95);g.lineTo(0,125);g.moveTo(-70,0);g.lineTo(70,0);g.stroke();
  g.strokeStyle='#ff9f43';g.lineWidth=4;g.beginPath();g.moveTo(0,125);for(let k=1;k<=12;k++)g.lineTo(Math.sin(t*4+k*.8)*18*k/6,125+k*16);g.stroke();
  for(const k of [4,8,12]){const bx=Math.sin(t*4+k*.8)*18*k/6,by=125+k*16;el(bx-10,by,11,6,'#ff4d6d',.5);el(bx+10,by,11,6,'#ff4d6d',-.5)}}
 else if(kind==='ball'){g.rotate(t*2.5*(o.spin??1));const C=['#ff4d6d','#ffffff','#3a86ff','#ffffff','#ffd43b','#ffffff'];
  for(let i=0;i<6;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,58,i*TAU/6,(i+1)*TAU/6);g.closePath();g.fillStyle=C[i];g.fill()}
  el(0,0,14,14,'#ffffff');g.lineWidth=4;g.strokeStyle='rgba(0,0,0,.15)';g.beginPath();g.arc(0,0,58,0,TAU);g.stroke();el(-20,-24,12,8,'rgba(255,255,255,.6)')}
 else if(kind==='lantern'){glow(0,10,150,'rgba(255,200,80,'+(.45+.15*Math.sin(t*3))+')');
  g.strokeStyle='#b8860b';g.lineWidth=6;g.beginPath();g.arc(0,-92,16,Math.PI,TAU);g.stroke();
  g.fillStyle='#c9a227';g.beginPath();g.moveTo(-40,-70);g.lineTo(40,-70);g.lineTo(26,-90);g.lineTo(-26,-90);g.closePath();g.fill();
  const GL=['#ff6b6b','#4dabf7','#ffd43b','#69db7c'];for(let i=0;i<4;i++){g.fillStyle=GL[i];g.beginPath();g.moveTo(-40+i*20,-70);g.lineTo(-20+i*20,-70);g.lineTo(-14+i*14,40);g.lineTo(-28+i*14,40);g.closePath();g.fill()}
  g.strokeStyle='#c9a227';g.lineWidth=5;for(let i=0;i<=4;i++){g.beginPath();g.moveTo(-40+i*20,-70);g.lineTo(-28+i*14,40);g.stroke()}
  g.fillStyle='#c9a227';g.beginPath();g.moveTo(-30,40);g.lineTo(30,40);g.lineTo(0,74);g.closePath();g.fill();glow(0,-10,46,'rgba(255,245,200,.8)')}
 else if(kind==='cup'){el(0,30,52,12,'#e9ecef');g.fillStyle='#ffffff';g.beginPath();g.moveTo(-34,-20);g.lineTo(34,-20);g.quadraticCurveTo(30,26,0,28);g.quadraticCurveTo(-30,26,-34,-20);g.fill();
  g.strokeStyle='#4dabf7';g.lineWidth=6;g.beginPath();g.moveTo(-30,-6);g.lineTo(30,-6);g.stroke();g.strokeStyle='#ffffff';g.lineWidth=9;g.beginPath();g.arc(40,2,14,-1.3,1.3);g.stroke();el(0,-20,34,7,'#8a5433')}
 else if(kind==='umbrella'){g.strokeStyle='#5c3b1e';g.lineWidth=8;g.beginPath();g.moveTo(0,-10);g.lineTo(0,150);g.arc(-16,150,16,0,Math.PI);g.stroke();
  const C=['#ff4d6d','#ffd43b','#3a86ff','#8ac926','#b197fc'];for(let i=0;i<5;i++){g.beginPath();g.moveTo(0,-10);g.arc(0,-10,140,Math.PI+i*Math.PI/5,Math.PI+(i+1)*Math.PI/5);g.closePath();g.fillStyle=C[i];g.fill()}}
 else if(kind==='toothbrush'){g.rotate(-.5+Math.sin(t*12)*(o.brush?0.25:0));g.fillStyle='#4dabf7';g.beginPath();g.roundRect(-10,-10,20,120,10);g.fill();g.fillStyle='#ffffff';g.fillRect(-12,-48,24,40);g.fillStyle='#a5d8ff';for(let k=0;k<5;k++)g.fillRect(-12+k*5,-48,3,40)}
 else if(kind==='balloon'){const c=o.color||'#ff4d6d';g.strokeStyle='#666';g.lineWidth=3;g.beginPath();g.moveTo(0,70);g.quadraticCurveTo(Math.sin(t*2)*14,120,0,170);g.stroke();el(0,0,52,66,rad(0,0,66,'#ffffff',c));g.beginPath();g.moveTo(-8,64);g.lineTo(8,64);g.lineTo(0,74);g.closePath();g.fillStyle=c;g.fill()}
 g.restore()}
function drawProps(sc,t,acts,story){
 const pp=t/sc.duration,move=ease(t/(sc.duration*.55));
 for(const o of sc.props||[]){
  const s=o.scale||1;let x=((o.from??o.x)+(o.x-(o.from??o.x))*move)*W,y=((o.yfrom??o.y??.6)+((o.y??.6)-(o.yfrom??o.y??.6))*move)*H;
  const h=o.held_by&&acts.find(q=>q.a.who===o.held_by);
  if(o.bounce)y-=Math.abs(Math.sin(t*4.2))*90*s;
  if(h&&h.hand&&!o.fly){x=h.hand[0];y=h.hand[1]-20*s}
  if(h&&h.hand&&o.fly){x+=Math.sin(t*.9)*40;y+=Math.cos(t*1.3)*25;g.strokeStyle='rgba(60,40,20,.8)';g.lineWidth=3;g.beginPath();g.moveTo(h.hand[0],h.hand[1]);g.quadraticCurveTo((h.hand[0]+x)/2,Math.max(h.hand[1],y)+60,x,y+110*s);g.stroke()}
  prop(o.kind,x,y,s,t,o)}}
function heart(x,y,s,c){g.save();g.translate(x,y);g.scale(s,s);g.beginPath();g.moveTo(0,10);g.bezierCurveTo(-30,-14,-14,-34,0,-16);g.bezierCurveTo(14,-34,30,-14,0,10);g.fillStyle=c;g.fill();g.restore()}
function effects(list,t){
 for(const f of list||[]){
  if(f==='fireflies')for(let i=0;i<35;i++){const x=rnd(i)*W+Math.sin(t*.8+i)*60,y=450+rnd(i+30)*500+Math.cos(t+i*2)*40;glow(x,y,22,'rgba(255,255,140,'+(.4+.5*Math.abs(Math.sin(t*2+i)))+')')}
  if(f==='rain'){g.fillStyle='rgba(35,45,90,.28)';g.fillRect(0,0,W,H);g.strokeStyle='rgba(200,225,255,.8)';g.lineWidth=3;g.lineCap='round';for(let i=0;i<170;i++){const y=(rnd(i+3)*H+t*(800+rnd(i+9)*400))%H,x=rnd(i)*W-y*.12;g.beginPath();g.moveTo(x,y);g.lineTo(x-12,y+50);g.stroke()}}
  if(f==='sparkles')for(let i=0;i<28;i++){const k=(t*.6+rnd(i))%1,x=rnd(i+11)*W,y=120+rnd(i+22)*700,r=Math.sin(k*Math.PI)*26;star(x,y,r,r*.25);g.fillStyle='#fff7b0';g.fill()}
  if(f==='hearts')for(let i=0;i<18;i++){const k=(t*.22+rnd(i))%1;g.globalAlpha=1-k;heart(rnd(i+5)*W+Math.sin(t*2+i)*30,900-k*800,1.2+rnd(i)*1.3,'#ff5c8a');g.globalAlpha=1}
  if(f==='confetti')for(let i=0;i<150;i++){const y=((rnd(i)*1300+t*(150+rnd(i+1)*170))%1300)-100,x=rnd(i+2)*W+Math.sin(t*2+i)*40;g.save();g.translate(x,y);g.rotate(t*3+i);g.fillStyle=`hsl(${i*47%360},90%,60%)`;g.fillRect(-10,-6,20,12*Math.abs(Math.sin(t*4+i))+2);g.restore()}
 }
}
const FONT='"Baloo Bhaijaan 2", "DejaVu Sans", sans-serif'; // Baloo Bhaijaan 2 (OFL) يُحمَّل من vendor/fonts في make.py
function wrap(text,max){const out=[];let line=[];for(const w of text.split(' ')){if(g.measureText([...line,w].join(' ')).width>max&&line.length){out.push(line);line=[w]}else line.push(w)}if(line.length)out.push(line);return out}
function caption(sc,t){
 if(!sc.text)return;g.save();g.direction='rtl';g.font='bold 52px '+FONT;g.textBaseline='middle';
 const lines=wrap(sc.text,1500),lh=80,bh=lines.length*lh+44,bw=Math.max(...lines.map(l=>g.measureText(l.join(' ')).width))+110,top=H-bh-34;
 const a=ease((t-.25)/.4);g.globalAlpha=a;g.translate(0,(1-a)*40);
 g.fillStyle='rgba(255,252,240,.95)';g.strokeStyle='#ff9f43';g.lineWidth=8;g.beginPath();g.roundRect((W-bw)/2,top,bw,bh,44);g.fill();g.stroke();
 const n=sc.text.split(' ').length,cur=Math.floor((t-.6)/((sc.duration-1.8)/n));let i=0;
 lines.forEach((l,li)=>{const y=top+22+lh*li+lh/2,full=g.measureText(l.join(' ')).width;let right=W/2+full/2;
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
 if(bx<150||bx>W-150){dir=-dir;bx=x+dir*off}
 const by=Math.max(150,star?y-330:y-470*s)+Math.sin(t*2.5)*8,cy=star?y-200:y-300*s;
 g.save();g.globalAlpha=k;for(const [f,r] of [[.3,13],[.5,9],[.68,6]])el(bx+(x-bx)*f,by+(cy-by)*f,r,r,'#fff');g.restore();
 g.save();const z=k*(1+Math.sin(k*Math.PI)*.12);g.translate(bx,by);g.scale(z,z);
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
 beach(t){g.fillStyle=lin(0,640,'#3fb7ff','#c9f1ff');g.fillRect(-300,-300,W+600,H+600);glow(1560,170,320,'rgba(255,240,150,.7)');el(1560,170,95,95,rad(1560,170,95,'#fffbe0','#ffc83d'));
  for(let i=0;i<4;i++)cloud(((rnd(i)*2300+t*(12+i*4))%2400)-250,90+rnd(i+7)*200,.7+rnd(i+2)*.6,.92);
  g.fillStyle=lin(610,880,'#37c6d9','#1b8fb4');g.fillRect(-300,610,W+600,300);g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=5;g.lineCap='round';
  for(let r=0;r<6;r++){const y=640+r*38;for(let i=0;i<7;i++){const x=wrapX(i*320+r*90,PAN*(.12+r*.04)-t*(10+r*3));g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+40,y-10+Math.sin(t*2+i+r)*4,x+80,y);g.stroke()}}
  const bx=wrapX(1250,PAN*.12-t*14),by=662+Math.sin(t*1.6)*4;g.beginPath();g.moveTo(bx-40,by);g.lineTo(bx+40,by);g.lineTo(bx+26,by+18);g.lineTo(bx-26,by+18);g.closePath();g.fillStyle='#e4572e';g.fill();g.fillStyle='#fff';g.beginPath();g.moveTo(bx,by-62);g.lineTo(bx,by-6);g.lineTo(bx+36,by-10);g.closePath();g.fill();
  hill(800,26,.006,1,'#ffe9b0','#f5cf84',PAN*.4);palm(wrapX(260,PAN*.5),880,.9,70,t);palm(wrapX(1700,PAN*.5),900,1.15,-90,t);hill(940,16,.008,3,'#f8d78f','#ecc272',PAN*.8);
  for(let i=0;i<26;i++){const x=wrapX(rnd(i+70)*W,PAN*.9),y=960+rnd(i+90)*100;el(x,y,9+rnd(i)*6,6,i%3?'#ffd6e0':'#fff1c9')}},
 forest(t){g.fillStyle=lin(0,720,'#2f6f5e','#bfe6a8');g.fillRect(-300,-300,W+600,H+600);
  for(let i=0;i<14;i++)pine(wrapX(i*160+40,PAN*.12),700,.55,'#3f8a6c','#357a5d');
  for(let i=0;i<6;i++){const x=240+i*300+Math.sin(t*.4+i)*30;g.fillStyle='rgba(255,250,190,'+(.07+.03*Math.sin(t+i))+')';g.beginPath();g.moveTo(x,0);g.lineTo(x+110,0);g.lineTo(x-170,H);g.lineTo(x-380,H);g.closePath();g.fill()}
  hill(780,40,.005,1,'#4a9a4f','#3b8741',PAN*.25);for(let i=0;i<8;i++)pine(wrapX(i*270+80,PAN*.35),820,.9,'#2f7f4f','#276a43');
  hill(870,26,.007,2,'#5fae4d','#3f8a3b',PAN*.6);pine(wrapX(110,PAN*.8),960,1.5,'#256b3f','#1f5a36');pine(wrapX(1830,PAN*.8),980,1.7,'#256b3f','#1f5a36');
  for(let i=0;i<9;i++)mush(wrapX(rnd(i+300)*W,PAN*.9),950+rnd(i+310)*100,.6+rnd(i)*.5);
  for(let i=0;i<30;i++)glow(rnd(i)*W+Math.sin(t*.7+i)*50,200+rnd(i+40)*600+Math.cos(t*.5+i)*30,10,'rgba(255,255,200,.55)')},
 snow(t){g.fillStyle=lin(0,760,'#8fb8e6','#eaf6ff');g.fillRect(-300,-300,W+600,H+600);glow(1500,190,300,'rgba(255,255,240,.6)');el(1500,190,70,70,'#fffbe8');
  hill(690,60,.0045,1,'#dbeaff','#c3d9f5',PAN*.12);hill(780,50,.006,3,'#eef6ff','#d6e8fb',PAN*.3);
  for(let i=0;i<7;i++)pine(wrapX(i*300+120,PAN*.4),810,.85,'#2f7d6a','#25695a',true);
  snowman(wrapX(1480,PAN*.6),880,1.05);hill(890,24,.007,2,'#ffffff','#dcecfb',PAN*.7);
  g.fillStyle='rgba(255,255,255,.92)';for(let i=0;i<130;i++){const x=wrapX(rnd(i)*W+Math.sin(t*.8+i)*30,PAN*.5),y=(rnd(i+200)*H+t*(60+rnd(i+300)*70))%H;el(x,y,3+rnd(i+9)*4,3+rnd(i+9)*4,'rgba(255,255,255,.9)')}},
 village(t){g.fillStyle=lin(0,700,'#49b6f5','#d9f4ff');g.fillRect(-300,-300,W+600,H+600);glow(1580,190,330,'rgba(255,240,150,.7)');el(1580,190,95,95,rad(1580,190,95,'#fffbe0','#ffc83d'));
  for(let i=0;i<5;i++)cloud(((rnd(i)*2300+t*(14+i*4))%2400)-250,110+rnd(i+7)*220,.7+rnd(i+2)*.7,.92);
  hill(690,60,.004,1,'#9ad9a0','#6fc27a',PAN*.12);
  const HC=[['#ffd6a5','#e4572e'],['#bde0fe','#c1121f'],['#fdffb6','#6a4c93'],['#caffbf','#e76f51'],['#ffc6ff','#3a86ff'],['#ffadad','#2a9d8f']];
  for(let i=0;i<6;i++)house(wrapX(150+i*330,PAN*.4),800,.95+rnd(i)*.2,HC[i][0],HC[i][1],t,i);
  hill(840,24,.007,2,'#7bd058','#4cae3c',PAN*.6);el(W/2,1010,1500,110,'#ecd0a0');
  g.fillStyle='#fff';for(let i=0;i<18;i++){const x=wrapX(i*130,PAN*.8);g.fillRect(x,905,16,64)}g.fillRect(-300,925,W+600,10);g.fillRect(-300,950,W+600,10);
  tree(wrapX(90,PAN*.8),860,1.15,['#7ddc6a','#2f8f46'],t);tree(wrapX(1850,PAN*.8),850,1.3,['#7ddc6a','#2f8f46'],t)},
 space(t){g.fillStyle=lin(0,1080,'#0a0630','#3b1d6e');g.fillRect(-300,-300,W+600,H+600);glow(500,300,420,'rgba(150,80,220,.25)');glow(1500,520,520,'rgba(60,140,255,.2)');
  for(let i=0;i<230;i++){g.globalAlpha=.3+.7*Math.abs(Math.sin(t*(.8+rnd(i+9)*2)+i));el(wrapX(rnd(i)*W,PAN*.05),rnd(i+500)*760,1.2+rnd(i+3)*2.4,1.2+rnd(i+3)*2.4,'#fff')}g.globalAlpha=1;
  const sx=wrapX(1450,PAN*.1);g.save();g.translate(sx,270);g.rotate(-.3);g.strokeStyle='#f6d7a7';g.lineWidth=15;g.beginPath();g.ellipse(0,0,160,38,0,Math.PI,TAU);g.stroke();el(0,0,95,95,rad(0,0,95,'#ffd8a8','#e08a4a'));g.beginPath();g.ellipse(0,0,160,38,0,0,Math.PI);g.stroke();g.restore();
  const bx=wrapX(330,PAN*.08);el(bx,210,62,62,rad(bx,210,62,'#8ecbff','#3a6fd8'));el(bx-16,196,12,8,'rgba(255,255,255,.35)');el(bx+18,228,10,7,'rgba(255,255,255,.3)');
  hill(800,40,.005,1,'#c9c5e6','#9a96c4',PAN*.4);for(let i=0;i<5;i++){const x=wrapX(200+i*420,PAN*.5);el(x,860+(i%2)*40,95,22,'#8d89b8');el(x,855+(i%2)*40,88,17,'#a7a3cf')}
  hill(930,18,.008,2,'#b3afd8','#8e8abb',PAN*.8)}
};

// ---------- أماكن المرحلة 2: السوق، الروضة، مجلس الجدة، غرفة الطفل (TOD = وقت اليوم من المشهد)
function todSky(){return {morning:['#8fc7ff','#ffe3c2'],day:['#49b6f5','#d9f4ff'],evening:['#6a5acd','#ffb37a'],night:['#0b1445','#3d4c9e']}[TOD]||['#49b6f5','#d9f4ff']}
function fanousRow(y,t,n=9){g.strokeStyle='#6b4226';g.lineWidth=4;g.beginPath();g.moveTo(-300,y-60);for(let x=-300;x<=W+300;x+=60)g.lineTo(x,y-60+Math.sin(x*.004)*30);g.stroke();
 for(let i=0;i<n;i++){const x=120+i*(W-240)/(n-1),yy=y-50+Math.sin(x*.004)*30;g.save();g.translate(x,yy);g.rotate(Math.sin(t*1.5+i)*.08);prop('lantern',0,60,.45,t+i);g.restore()}}
function arabicLabel(txt,x,y,size,fill,stroke){g.save();g.direction='rtl';g.textAlign='center';g.textBaseline='middle';g.font='bold '+size+'px '+FONT;g.lineJoin='round';g.lineWidth=size*.22;g.strokeStyle=stroke;g.strokeText(txt,x,y);g.fillStyle=fill;g.fillText(txt,x,y);g.restore()}
function stall(x,y,s,awn,goods,t){g.fillStyle='#8a5433';g.fillRect(x-150*s,y-210*s,14*s,230*s);g.fillRect(x+136*s,y-210*s,14*s,230*s);
 for(let i=0;i<8;i++){g.fillStyle=i%2?'#ffffff':awn;g.beginPath();g.moveTo(x-170*s+i*42.5*s,y-250*s);g.lineTo(x-170*s+(i+1)*42.5*s,y-250*s);g.lineTo(x-170*s+(i+1)*42.5*s,y-190*s+Math.sin(t*2+i)*3);g.quadraticCurveTo(x-170*s+(i+.5)*42.5*s,y-170*s,x-170*s+i*42.5*s,y-190*s);g.closePath();g.fill()}
 g.fillStyle='#c98d5c';g.fillRect(x-165*s,y-40*s,330*s,60*s);g.fillStyle='#a0703f';g.fillRect(x-165*s,y-40*s,330*s,10*s);
 for(let k=0;k<3;k++){const bx=x+(-105+k*105)*s,by=y-48*s;el(bx,by+10*s,48*s,18*s,'#b5835a');const [c1,c2,r]=goods[k];for(let j=0;j<7;j++){const gx=bx+(-30+(j%4)*20)*s+(j>3?10*s:0),gy=by-(j>3?22:6)*s;el(gx,gy,r*s,r*s*.92,rad(gx,gy,r*s,c1,c2))}}}
Object.assign(NEWBG,{
 market(t){const sk=todSky();g.fillStyle=lin(0,600,sk[0],sk[1]);g.fillRect(-300,-300,W+600,H+600);
  const wall=TOD==='night'?['#6b5a7e','#4c3f63']:['#f1d3a1','#dcb57d'];g.fillStyle=lin(250,760,wall[0],wall[1]);g.fillRect(-300,250,W+600,520);
  for(let i=0;i<5;i++){const ax=wrapX(160+i*420,PAN*.3);g.fillStyle=TOD==='night'?'#2e2545':'#b5835a';g.beginPath();g.moveTo(ax-110,770);g.lineTo(ax-110,470);g.arc(ax,470,110,Math.PI,TAU);g.lineTo(ax+110,770);g.closePath();g.fill();
   g.fillStyle=TOD==='night'?'#3e335a':'#c99a68';g.beginPath();g.moveTo(ax-80,770);g.lineTo(ax-80,490);g.arc(ax,490,80,Math.PI,TAU);g.lineTo(ax+80,770);g.closePath();g.fill()}
  g.fillStyle='#e8cfa0';for(let i=0;i<40;i++){const x=wrapX(i*55,PAN*.3);g.fillRect(x,250,30,22)}
  fanousRow(150,t);
  g.fillStyle=lin(760,H,'#e6c99a','#cfa874');g.fillRect(-300,760,W+600,H);g.strokeStyle='rgba(120,80,40,.25)';g.lineWidth=3;
  for(let r=0;r<6;r++){g.beginPath();g.moveTo(-300,790+r*55);g.lineTo(W+300,790+r*55);g.stroke();for(let i=0;i<20;i++){const x=wrapX(i*130+(r%2)*65,PAN*.9);g.beginPath();g.moveTo(x,790+r*55);g.lineTo(x,845+r*55);g.stroke()}}
  stall(wrapX(330,PAN*.6),790,1,'#e63946',[['#ffd8a8','#ff922b',15],['#ff8787','#e03131',14],['#a9744f','#6b4226',9]],t);
  stall(wrapX(1590,PAN*.6),790,1,'#2b8a3e',[['#fff3bf','#fab005',13],['#b2f2bb','#2f9e44',14],['#ffd8a8','#ff922b',15]],t)},
 kindergarten(t){const sk=todSky();g.fillStyle=lin(0,700,sk[0],sk[1]);g.fillRect(-300,-300,W+600,H+600);
  if(TOD!=='night'){glow(1650,170,280,'rgba(255,240,150,.6)');el(1650,170,80,80,rad(1650,170,80,'#fffbe0','#ffc83d'));for(let i=0;i<4;i++)cloud(((rnd(i)*2300+t*(12+i*4))%2400)-250,90+rnd(i+7)*150,.6+rnd(i+2)*.5,.92)}
  hill(700,40,.004,1,'#9ad9a0','#6fc27a',PAN*.12);
  const bx=wrapX(960,PAN*.4);g.fillStyle='#ffe8a3';g.fillRect(bx-520,380,1040,400);
  g.fillStyle='#ff8fab';g.beginPath();g.moveTo(bx-570,390);g.lineTo(bx,250);g.lineTo(bx+570,390);g.closePath();g.fill();
  const WC=['#74c0fc','#ffa8a8','#b2f2bb','#ffd43b'];for(let i=0;i<4;i++){const wx=bx-430+i*(i<2?190:190)+(i>=2?280:0);g.fillStyle='#fff';g.fillRect(wx-6,456,132,112);g.fillStyle=WC[i];g.fillRect(wx,462,120,100);g.strokeStyle='#fff';g.lineWidth=6;g.beginPath();g.moveTo(wx+60,462);g.lineTo(wx+60,562);g.moveTo(wx,512);g.lineTo(wx+120,512);g.stroke()}
  g.fillStyle='#4dabf7';g.beginPath();g.roundRect(bx-70,580,140,200,[70,70,0,0]);g.fill();el(bx+40,690,8,8,'#ffd43b');
  g.fillStyle='#fff';g.beginPath();g.roundRect(bx-190,300,380,90,26);g.fill();g.strokeStyle='#ff8fab';g.lineWidth=8;g.stroke();arabicLabel('الروضة',bx,346,62,'#e8590c','#fff');
  ['أ','ب','ت'].forEach((L,i)=>{const lx=bx-300+i*60;el(lx,640,26,26,['#ff6b6b','#4dabf7','#69db7c'][i]);arabicLabel(L,lx,642,34,'#fff','rgba(0,0,0,.2)')});
  const sx=wrapX(1700,PAN*.6);g.strokeStyle='#adb5bd';g.lineWidth=10;g.beginPath();g.moveTo(sx-60,860);g.lineTo(sx-60,640);g.moveTo(sx-20,860);g.lineTo(sx-20,640);for(let k=0;k<5;k++){g.moveTo(sx-60,840-k*45);g.lineTo(sx-20,840-k*45)}g.stroke();
  g.strokeStyle='#ffd43b';g.lineWidth=26;g.beginPath();g.moveTo(sx-20,650);g.quadraticCurveTo(sx+80,700,sx+150,860);g.stroke();
  hill(840,24,.007,2,'#7bd058','#4cae3c',PAN*.6);g.fillStyle='#fff';for(let i=0;i<18;i++){const x=wrapX(i*130,PAN*.8);g.beginPath();g.roundRect(x,880,18,70,[9,9,0,0]);g.fill()}g.fillRect(-300,900,W+600,10);g.fillRect(-300,930,W+600,10)},
 majlis(t){g.fillStyle=lin(0,760,'#fff1d6','#f3d9b1');g.fillRect(-300,-300,W+600,H+600);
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
 room(t){g.fillStyle=lin(0,760,'#e7f5ff','#d0ebff');g.fillRect(-300,-300,W+600,H+600);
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
  if(TOD==='night'){g.fillStyle='rgba(10,20,70,.35)';g.fillRect(-300,-300,W+600,H+600);glow(sx+80,560,160,'rgba(255,230,140,.35)')}}
});
function foreground(bg,t){
 if(bg==='market'||bg==='majlis'||bg==='room')return;
 if(bg==='snow'){hill(1038,10,.012,2,'#ffffff','#e3f0fb',PAN*1.2);return}
 if(bg==='beach'){hill(1040,10,.012,2,'#f5d28c','#e8bd68',PAN*1.2);return}
 if(bg==='space'){for(let i=0;i<6;i++){const x=wrapX(rnd(i+700)*W,PAN*1.3);el(x,1062,40+rnd(i)*40,20+rnd(i)*10,'#8e8abb')}return}
 const col=bg==='night'?['#1c5a50','#143f3a']:bg==='sunset'?['#6a7a30','#566326']:['#3f9e45','#2e7d36'];
 for(let i=0;i<46;i++){const x=wrapX(rnd(i+500)*W,PAN*1.3),h=26+rnd(i+520)*34,w=14+rnd(i+540)*14,sw=Math.sin(t*1.8+i)*4;g.beginPath();g.moveTo(x-w,H+4);g.quadraticCurveTo(x-w*.2+sw,H-h*.6,x+sw*1.6,H-h);g.quadraticCurveTo(x+w*.2+sw,H-h*.6,x+w,H+4);g.closePath();g.fillStyle=i%2?col[0]:col[1];g.fill()}
}
let TOD='day';
function cueAt(list,t){if(!list)return null;for(const c of list)if(t>=c[0]&&t<c[1])return c[2];return 'X'}
const SHOTZ={wide:1,medium:1.38,close:1.85};
// عمق الميدان بسرعة: نرسم في لوحة جانبية بنفس الكاميرا، ثم نصغّرها ونكبّرها (تنعيم = تضبيب).
// مرشح blur في Canvas بطيء جداً بلا بطاقة رسومات (~10ث للإطار)، وهذه الطريقة ~15ms.
const BL={};
function blurred(fn,amount,keepAlpha){
 const main=g,T=main.getTransform();
 if(!BL.full){BL.full=document.createElement('canvas');BL.full.width=W;BL.full.height=H;BL.small=document.createElement('canvas')}
 const ox=BL.full.getContext('2d');ox.setTransform(1,0,0,1,0,0);ox.clearRect(0,0,W,H);ox.setTransform(T);
 g=ox;try{fn()}finally{g=main}
 const k=Math.max(2,Math.round(amount)),sw=Math.round(W/k),sh=Math.round(H/k);
 BL.small.width=sw;BL.small.height=sh;const sx=BL.small.getContext('2d');sx.imageSmoothingQuality='high';sx.drawImage(BL.full,0,0,sw,sh);
 main.save();main.setTransform(1,0,0,1,0,0);main.imageSmoothingQuality='high';main.drawImage(BL.small,0,0,W,H);main.restore()}
// ---------- اللمسة النهائية: ملمس ورق رسم (simplex-noise، MIT) وتظليل خفيف للأطراف
let PAPER=null;
function paper(){
 if(PAPER!==null)return PAPER;PAPER=false;
 if(typeof SimplexNoise==='undefined')return PAPER;
 const w=640,h=360,cv=document.createElement('canvas');cv.width=w;cv.height=h;const cx=cv.getContext('2d'),im=cx.createImageData(w,h),n=new SimplexNoise('hay-al-asdiqaa');
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const v=.5+.22*n.noise2D(x/120,y/120)+.12*n.noise2D(x/30,y/30)+.08*n.noise2D(x/4,y/4),k=(y*w+x)*4,c=Math.round(clamp(v)*255);
  im.data[k]=c;im.data[k+1]=c;im.data[k+2]=c;im.data[k+3]=255}
 cx.putImageData(im,0,0);PAPER=cv;return PAPER}
function look(sc){
 const pp=paper();
 if(pp){g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.24;g.drawImage(pp,0,0,W,H);g.restore()}
 const v=g.createRadialGradient(W/2,H*.55,H*.45,W/2,H*.55,W*.72);v.addColorStop(0,'rgba(40,20,60,0)');v.addColorStop(1,'rgba(40,20,60,.22)');
 g.fillStyle=v;g.fillRect(0,0,W,H)}
function drawFrame(story,si,t){
 const sc=story.scenes[si],p=t/sc.duration;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;TOD=sc.tod||'day';
 const acts=(sc.actors||[]).map(a=>{const from=a.from??a.x,move=ease(t/(sc.duration*.55));const c=story.characters[a.who];
  const ay=(a.yfrom!=null?a.yfrom+((a.y??.84)-a.yfrom)*move:(a.y??.84))-(sc.text?.065:0);
  return{a,c,from,move,px:(from+(a.x-from)*move)*W,ay,moving:from!==a.x&&move<1}});
 // الكاميرا: wide كما كان، medium/close تقترب وتتبع الشخصية المحددة في focus
 const Z=SHOTZ[sc.shot||'wide']||1,[z0,z1]=sc.zoom||(sc.shot&&sc.shot!=='wide'?[1,1.04]:[1,1.07]),z=Z*(z0+(z1-z0)*ease(p));
 const fo=sc.focus&&acts.find(o=>o.a.who===sc.focus);g.save();
 if(Z===1&&!fo){g.translate(W/2,H*.62);g.scale(z,z);g.translate(-W/2,-H*.62)}
 else{let fx=W/2,fy=H*.62;if(fo){const sc_=fo.c.scale||1;fx=fo.px;fy=fo.c.kind==='star'?fo.ay*H-200*sc_:fo.ay*H-(sc.shot==='close'?280:200)*sc_}
  fx=clamp(fx,W/(2*z),W-W/(2*z));fy=clamp(fy,H/(2*z),H-H/(2*z));g.translate(W/2,H/2);g.scale(z,z);g.translate(-fx,-fy)}
 PAN=sc.pan?sc.pan[0]+(sc.pan[1]-sc.pan[0])*p:0;
 // عمق الميدان: الخلفية تضبب قليلاً في اللقطة المتوسطة والقريبة فتبرز الشخصية
 const dof=sc.shot==='close'?5:sc.shot==='medium'?3:0;
 const bgDraw=()=>{background(sc.background,t);if((sc.effects||[]).includes('rainbow'))rainbow(t)};
 if(dof)blurred(bgDraw,dof);else bgDraw();
 acts.forEach((o,i)=>{const {a,c,from,move,px,ay,moving}=o;
  const vis=sc.lipsync?cueAt(sc.lipsync[a.who],t):null;
  const talking=!sc.lipsync&&!sc.narrated&&sc.speaker===a.who&&t>.6&&t<sc.duration-1.2;
  const acting=(sc.acting||[]).some(q=>q[0]===a.who&&t>=q[1]&&t<q[2]);
  const walking=moving||a.action==='walk';let fc=a.face??(a.action==='walk'?1:(from!==a.x?Math.sign(a.x-from):1)),look=a.look;
  if(look==null){const sp=sc.lipsync&&Object.keys(sc.lipsync).find(w=>w!==a.who&&cueAt(sc.lipsync[w],t)!=='X');const tgt=sp&&acts.find(q=>q.a.who===sp);
   if(walking)look=fc*.75;else if(tgt)look=clamp((tgt.px-px)/450,-1,1)*.9;else{let best=null,bd=1e9;acts.forEach((q,j)=>{if(j!==i&&Math.abs(q.px-px)<bd){bd=Math.abs(q.px-px);best=q}});look=best?clamp((best.px-px)/450,-1,1)*.85:0}}
  const hold=(sc.props||[]).some(q=>q.held_by===a.who);
  const st={x:px,y:ay*H,mood:a.mood||'happy',action:walking&&c.kind!=='star'?'walk':(a.action||'idle'),talk:talking?Math.abs(Math.sin(t*13))*Math.abs(Math.sin(t*3.1)):0,vis,face:fc,look,moving:walking,hold,beat:sc.beat,bt:(sc.t0||0)+t,speaking:talking||acting||(vis&&vis!=='X'),listening:!!(sc.lipsync&&Object.keys(sc.lipsync).some(w=>w!==a.who&&cueAt(sc.lipsync[w],t)!=='X'))||(sc.acting||[]).some(q=>q[0]!==a.who&&t>=q[1]&&t<q[2])};
  character(c,st,t,i*1.7);o.hand=st.hand;
  if(a.bubble)bubble(a,c,px,ay*H,t,sc)});
 drawProps(sc,t,acts,story); // بعد الشخصيات: تُعرف مواضع الأيدي
 if(!sc.nofg){if(dof)blurred(()=>foreground(sc.background,t),dof*1.6,true);else foreground(sc.background,t)}
 effects(sc.effects,t);g.restore();
 look(sc);
 if(sc.title){const k=ease(t/.8),b=1+Math.sin(k*Math.PI)*.18;g.save();g.translate(W/2,150);g.scale(k*b,k*b);g.direction='rtl';g.textAlign='center';g.textBaseline='middle';g.font='bold 128px '+FONT;g.lineJoin='round';
  g.lineWidth=34;g.strokeStyle='#3b1d6e';g.strokeText(sc.title,0,0);g.lineWidth=14;g.strokeStyle='#fff';g.strokeText(sc.title,0,0);g.fillStyle=lin(-70,70,'#ffe44d','#ff6b35');g.fillText(sc.title,0,0);g.restore()}
 caption(sc,t);
 const fade=Math.min(t/.35,(sc.duration-t)/.35,1);if(fade<1){g.fillStyle='rgba(20,10,45,'+(1-clamp(fade))+')';g.fillRect(0,0,W,H)}
}
window.frame=(story,si,t)=>{drawFrame(story,si,t);return cv.toDataURL('image/jpeg',.93).split(',')[1]};
