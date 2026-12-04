// 우리 아이 맞춤 학습지 PDF 만들기 — 모든 처리는 이 기기 안에서만 합니다(이름은 어디에도 저장·전송하지 않음).
(function(){
const W=2480,H=3508,MM=W/210; // A4 300dpi
const C={ink:'#2b2b2b',trace:'#c9ccd1',guide:'#d9dde3',cell:'#9aa3ad',soft:'#f4f6f8',main:'#1f6f54',warm:'#e8833a',pink:'#f08da0',sub:'#6b7480'};
const F=(w,px)=>`${w==='b'?700:500} ${px}px KRWS`;

// ---------- 한글 처리 ----------
const hasBatchim=s=>{const c=s.charCodeAt(s.length-1);return c>=0xAC00&&c<=0xD7A3&&(c-0xAC00)%28!==0};
const callName=n=>hasBatchim(n)?n+'이':n;
const voc=n=>n+(hasBatchim(n)?'아':'야');          // 민준 → 민준이, 지우 → 지우
const josa=(w,a,b)=>w+(hasBatchim(w)?a:b);

// ---------- 그리기 도구 ----------
function rr(x,y,w,h,r){const g=this;g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath();}
function bear(g,cx,cy,s){g.save();g.translate(cx,cy);g.scale(s/100,s/100);
 const c=(x,y,r,f)=>{g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=f;g.fill()};
 c(-28,-26,16,'#b07046');c(28,-26,16,'#b07046');c(-28,-26,8,'#e0a77a');c(28,-26,8,'#e0a77a');c(0,5,40,'#c98b5a');
 g.beginPath();g.ellipse(0,18,17,13,0,0,7);g.fillStyle='#f3d9b8';g.fill();c(-13,0,4.5,'#3c281e');c(13,0,4.5,'#3c281e');
 g.beginPath();g.ellipse(0,12,5.5,4,0,0,7);g.fillStyle='#462d23';g.fill();c(-24,14,6,'rgba(242,140,130,.45)');c(24,14,6,'rgba(242,140,130,.45)');g.restore()}
function star(g,cx,cy,r,fill){g.beginPath();for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?r*.45:r;g.lineTo(cx+rr*Math.cos(a),cy+rr*Math.sin(a))}g.closePath();g.fillStyle=fill;g.fill()}
function header(g,o,title,sub){
 g.fillStyle='#fff';g.fillRect(0,0,W,H);
 g.fillStyle=C.soft;rr.call(g,15*MM,12*MM,W-30*MM,22*MM,6*MM);g.fill();
 bear(g,27*MM,23*MM,12*MM);
 g.fillStyle=C.ink;g.font=F('b',9*MM);g.textBaseline='middle';g.textAlign='left';g.fillText(title,37*MM,21*MM);
 if(sub){g.fillStyle=C.sub;g.font=F('m',4.6*MM);g.fillText(sub,37*MM,29.2*MM)}
 g.textAlign='right';g.fillStyle=C.sub;g.font=F('m',4.4*MM);g.fillText(`${o.name}의 놀이책`,W-21*MM,23*MM);
 // 바닥글
 g.textAlign='center';g.font=F('m',3.6*MM);g.fillStyle='#a5acb5';
 g.fillText(`${o.name} 맞춤 학습지 · ${o.page}쪽 · eodigalkka.github.io`,W/2,H-9*MM);
 g.textAlign='left';
}
// 칸 공책 한 칸: kind = sample | trace | empty
function cell(g,x,y,s,ch,kind,size){
 g.strokeStyle=C.cell;g.lineWidth=0.45*MM;g.strokeRect(x,y,s,s);
 g.save();g.setLineDash([1.2*MM,1.2*MM]);g.strokeStyle=C.guide;g.lineWidth=0.3*MM;
 g.beginPath();g.moveTo(x+s/2,y+2);g.lineTo(x+s/2,y+s-2);g.moveTo(x+2,y+s/2);g.lineTo(x+s-2,y+s/2);g.stroke();g.restore();
 if(!ch||kind==='empty')return;
 g.fillStyle=kind==='sample'?C.ink:C.trace;g.font=F('m',s*(size||.78));g.textAlign='center';g.textBaseline='middle';
 g.fillText(ch,x+s/2,y+s*.53);g.textAlign='left';
}
function startDot(g,x,y){g.beginPath();g.arc(x,y,3.8*MM,0,7);g.fillStyle=C.main;g.fill();g.fillStyle='#fff';g.font=F('b',2.9*MM);g.textAlign='center';g.textBaseline='middle';g.fillText('시작',x,y+.2*MM);g.textAlign='left'}

// ---------- 쪽 종류 ----------
const P={};
P.cover=(g,o)=>{
 g.fillStyle='#fffaf3';g.fillRect(0,0,W,H);
 g.strokeStyle=C.warm;g.lineWidth=2.2*MM;rr.call(g,14*MM,14*MM,W-28*MM,H-28*MM,14*MM);g.stroke();
 g.setLineDash([3*MM,3*MM]);g.lineWidth=.8*MM;g.strokeStyle='#f3c08f';rr.call(g,20*MM,20*MM,W-40*MM,H-40*MM,10*MM);g.stroke();g.setLineDash([]);
 [[45,48,7,'#ffd166'],[165,60,5,'#f7a1b5'],[38,230,5,'#9ad1c0'],[172,250,7,'#ffd166'],[60,120,4,'#9ad1c0'],[155,135,4,'#f7a1b5']].forEach(([x,y,r,c])=>star(g,x*MM,y*MM,r*MM,c));
 bear(g,W/2,95*MM,62*MM);
 g.textAlign='center';g.textBaseline='middle';g.fillStyle=C.ink;
 const nm=o.name.length>3?14:17;g.font=F('b',nm*MM);g.fillText(`${o.name}의`,W/2,150*MM);
 g.font=F('b',13*MM);g.fillText(o.title,W/2,172*MM);
 g.fillStyle=C.warm;rr.call(g,W/2-30*MM,186*MM,60*MM,13*MM,6.5*MM);g.fill();
 g.fillStyle='#fff';g.font=F('b',6.2*MM);g.fillText(`${o.age}살 맞춤 · ${o.pages-1}장`,W/2,192.8*MM);
 g.fillStyle=C.sub;g.font=F('m',5.4*MM);g.fillText('시작한 날:    월    일',W/2,222*MM);g.fillText('다 한 날:    월    일',W/2,234*MM);
 g.font=F('m',4.2*MM);g.fillStyle='#a5acb5';g.fillText('하루에 1~2장씩, 천천히 해도 괜찮아요',W/2,262*MM);
 g.textAlign='left';
};
P.lines=(g,o,set)=>{
 header(g,o,set==1?'선 따라 그리기':'구불구불 선 따라 그리기','시작 점에서 출발해 별까지 연필로 따라가요');
 const top=46*MM,rowH=40*MM,x0=30*MM,x1=W-28*MM;
 const kinds=set==1?['straight','straight2','zig','mount','step','zig2']:['wave','wave2','loop','arch','spiral','zigwave'];
 kinds.forEach((k,i)=>{
  const y=top+i*rowH+rowH/2;g.save();g.setLineDash([2.2*MM,1.8*MM]);g.lineCap='round';g.strokeStyle='#b8bec6';g.lineWidth=1.3*MM;g.beginPath();
  const L=x1-x0-10*MM,a=x0+6*MM,amp=11*MM;
  const P2=(t)=>{const x=a+L*t;switch(k){
   case'straight':return[x,y];case'straight2':return[x,y+Math.sin(t*Math.PI)*0];
   case'zig':{const f=t*6%1;return[x,y+(f<.5?f*2:2-f*2)*2*amp-amp]}
   case'zig2':{const f=t*10%1;return[x,y+(f<.5?f*2:2-f*2)*1.4*amp-.7*amp]}
   case'mount':{const f=t*4%1;return[x,y+amp-(f<.5?f*2:2-f*2)*2*amp]}
   case'step':{const f=t*5%1;const lvl=Math.floor(t*5)%2;return[x,y+(lvl?amp:-amp)*(f<.15?f/.15*2-1:1)*(lvl?1:1)]}
   case'wave':return[x,y+Math.sin(t*Math.PI*6)*amp];
   case'wave2':return[x,y+Math.sin(t*Math.PI*10)*amp*.7];
   case'arch':{const f=t*4%1;return[x,y+amp-Math.sin(f*Math.PI)*2*amp]}
   case'zigwave':return[x,y+Math.sin(t*Math.PI*8)*amp*(.4+.6*t)];
   default:return[x,y]}};
  const LOOPN=7,LR=amp*.8,LOOP=(s)=>{const t=s*Math.PI*2*LOOPN;return[a+LR+(L-2*LR)*s-LR*Math.sin(t),y+LR*Math.cos(t)-LR*.1]};
  if(k==='loop'){for(let s=0;s<=1.0001;s+=.001){const[px,py]=LOOP(s);g.lineTo(px,py)}}
  else if(k==='spiral'){const cx=a+L/2,turns=3.2;for(let s=0;s<=1.0001;s+=.002){const ang=s*Math.PI*2*turns,r=1.5*MM+s*amp*1.35;g.lineTo(cx+r*Math.cos(ang)*1.6,y+r*Math.sin(ang))}}
  else for(let s=0;s<=1.0001;s+=.002){const[px,py]=P2(s);g.lineTo(px,py)}
  g.stroke();g.restore();
  // 시작·끝 표시
  let sx,sy,ex,ey;
  if(k==='spiral'){sx=a+L/2+1.5*MM*1.6;sy=y;const ang=Math.PI*2*3.2,r=1.5*MM+amp*1.35;ex=a+L/2+r*Math.cos(ang)*1.6;ey=y+r*Math.sin(ang)}
  else if(k==='loop'){[sx,sy]=LOOP(0);[ex,ey]=LOOP(1)}
  else{[sx,sy]=P2(0);[ex,ey]=P2(1)}
  startDot(g,sx-4.5*MM,sy);star(g,ex+5*MM,ey,4.2*MM,'#ffc43d');
  g.strokeStyle='#eef0f3';g.lineWidth=.4*MM;g.beginPath();g.moveTo(20*MM,top+(i+1)*rowH);g.lineTo(W-20*MM,top+(i+1)*rowH);g.stroke();
 });
};
function grid(g,o,top,rows,cellMM,makeRow,labelW){
 const s=cellMM*MM,x0=20*MM+(labelW||0),cols=Math.floor((W-40*MM-(labelW||0))/s),gap=(rows.length>1)?4*MM:0;
 const totalW=cols*s,xl=x0+((W-40*MM-(labelW||0))-totalW)/2;
 rows.forEach((r,i)=>{const y=top+i*(s+gap);makeRow(r,i,y,xl,cols,s)});
 return top+rows.length*(s+gap);
}
P.name=(g,o)=>{
 header(g,o,'내 이름 써 보기',`${callName(o.name)} 이름을 진한 글씨부터 따라 써요`);
 const s=o.cell*MM,chars=[...o.name];
 const cols=Math.floor((W-40*MM)/s),per=chars.length+1,reps=Math.max(1,Math.floor((cols+1)/per));
 const seq=[];for(let r=0;r<reps;r++){seq.push(...chars);if(r<reps-1)seq.push('')}
 const rowsN=Math.min(9,Math.floor((H-75*MM)/(s+7*MM)));
 const kinds=[];for(let i=0;i<rowsN;i++)kinds.push(i===0?'sample':i<rowsN-2?'trace':'empty');
 const xl=20*MM+((W-40*MM)-seq.length*s)/2;
 const rg=7*MM;kinds.forEach((kd,i)=>{const y=52*MM+i*(s+rg);seq.forEach((ch,j)=>{if(ch)cell(g,xl+j*s,y,s,ch,kd)});
  if(i===0){g.fillStyle=C.main;g.font=F('b',4*MM);g.fillText('보고 쓰기',xl,y-2*MM)}
  if(i===1){g.fillStyle=C.sub;g.font=F('b',4*MM);g.fillText('따라 쓰기',xl,y-2*MM)}
  if(i===rowsN-2){g.fillStyle=C.warm;g.font=F('b',4*MM);g.fillText('혼자 써 보기',xl,y-2*MM)}
 });
};
const CONS=[['ㄱ','기차'],['ㄴ','나비'],['ㄷ','다리'],['ㄹ','라면'],['ㅁ','모자'],['ㅂ','바나나'],['ㅅ','사과'],['ㅇ','우유'],['ㅈ','자동차'],['ㅊ','치마'],['ㅋ','코끼리'],['ㅌ','토끼'],['ㅍ','포도'],['ㅎ','하마']];
const VOW=[['ㅏ','아기'],['ㅑ','야구'],['ㅓ','어묵'],['ㅕ','여우'],['ㅗ','오이'],['ㅛ','요요'],['ㅜ','우산'],['ㅠ','유모차'],['ㅡ','그네'],['ㅣ','이불']];
function jamoPage(g,o,list,title,sub){
 header(g,o,title,sub);
 const lab=34*MM,s0=Math.min(o.cell,list.length>7?19:23)*MM,gap=list.length>7?3.2*MM:5*MM,top=48*MM;
 const cols=Math.floor((W-40*MM-lab)/s0),s=Math.min((W-40*MM-lab)/cols,s0*1.12,(H-top-28*MM)/list.length-gap);const xl=20*MM+lab;
 list.forEach(([j,wd],i)=>{const y=top+i*(s+gap);
  g.fillStyle=C.soft;rr.call(g,20*MM,y,lab-4*MM,s,3*MM);g.fill();
  g.fillStyle=C.main;g.font=F('b',s*.42);g.textAlign='center';g.textBaseline='middle';g.fillText(j,20*MM+(lab-4*MM)/2,y+s*.36);
  g.fillStyle=C.sub;g.font=F('m',Math.min(s*.2,4.2*MM));g.fillText(wd,20*MM+(lab-4*MM)/2,y+s*.76);g.textAlign='left';
  for(let c=0;c<cols;c++)cell(g,xl+c*s,y,s,j,c===0?'sample':c<cols-2?'trace':'empty',.72);
 });
}
P.cons1=(g,o)=>jamoPage(g,o,CONS.slice(0,7),'자음 따라 쓰기 ①','ㄱ부터 ㅅ까지, 그림 낱말을 소리 내어 읽으며 써요');
P.cons2=(g,o)=>jamoPage(g,o,CONS.slice(7),'자음 따라 쓰기 ②','ㅇ부터 ㅎ까지, 그림 낱말을 소리 내어 읽으며 써요');
P.vowel=(g,o)=>jamoPage(g,o,VOW,'모음 따라 쓰기','ㅏ부터 ㅣ까지, 입 모양을 크게 하며 읽어요');
function numPage(g,o,from,to,title){
 header(g,o,title,'점을 세어 보고 숫자를 따라 써요');
 const list=[];for(let n=from;n<=to;n++)list.push(n);
 const lab=44*MM,s0=Math.min(o.cell,list.length>5?20:24)*MM,gap=list.length>5?3*MM:6*MM,top=48*MM,xl=20*MM+lab;
 const cols=Math.floor((W-40*MM-lab)/s0),s=Math.min((W-40*MM-lab)/cols,s0*1.12,(H-top-28*MM)/list.length-gap);
 list.forEach((n,i)=>{const y=top+i*(s+gap);
  g.fillStyle=C.soft;rr.call(g,20*MM,y,lab-4*MM,s,3*MM);g.fill();
  const dots=n<=10?n:n-10,dr=Math.min(1.9*MM,s*.09),per=5,ox=24*MM,oy=y+s*.3;
  if(n>10){g.fillStyle='#f6c453';rr.call(g,ox-1*MM,y+2*MM,8*MM,s-4*MM,2*MM);g.fill();g.fillStyle='#8a6a10';g.font=F('b',3.2*MM);g.textAlign='center';g.fillText('10',ox+3*MM,y+s/2);g.textAlign='left'}
  const bx=n>10?ox+10*MM:ox;
  for(let d=0;d<dots;d++){const cx=bx+(d%per)*dr*3.1+dr,cy=oy+Math.floor(d/per)*dr*3.1;g.beginPath();g.arc(cx,cy,dr,0,7);g.fillStyle=d<5?C.warm:C.pink;g.fill()}
  for(let c=0;c<cols;c++)cell(g,xl+c*s,y,s,String(n),c===0?'sample':c<cols-2?'trace':'empty',n>=10?.62:.74);
 });
}
P.num5=(g,o)=>numPage(g,o,1,5,'숫자 1~5 따라 쓰기');
P.num10=(g,o)=>numPage(g,o,1,10,'숫자 1~10 따라 쓰기');
P.num20=(g,o)=>numPage(g,o,11,20,'숫자 11~20 따라 쓰기');
function sentPage(g,o,sents,title){
 header(g,o,title,'띄어쓰기 칸은 비워 두고, 소리 내어 읽으며 써요');
 const longest=Math.max(...sents.map(t=>[...t].length)),s=Math.min(o.cell*MM,(W-40*MM)/longest),cols=Math.floor((W-40*MM)/s+1e-6),xl=20*MM+((W-40*MM)-cols*s)/2;let y=52*MM;
 sents.forEach(st=>{const ch=[...st];
  g.fillStyle=C.main;g.font=F('b',5*MM);g.textBaseline='alphabetic';g.fillText('“'+st+'”',xl,y+1*MM);y+=5*MM;
  ['sample','trace','empty'].forEach(kd=>{for(let c=0;c<cols;c++){const t=ch[c]||'';cell(g,xl+c*s,y,s,t===' '?'':t,kd,.7)}y+=s+2*MM});
  y+=12*MM;});
}
P.sent1=(g,o)=>{const N=callName(o.name);sentPage(g,o,o.age<=5?[`나는 ${o.name}`,`${N}는 멋져요`,`${N} 최고`]:[`나는 ${o.name}`,`${N}는 멋져요`,`${N}는 할 수 있어`],'내 이름으로 문장 쓰기')};
P.sent2=(g,o)=>{const N=callName(o.name);sentPage(g,o,[`사랑해요 ${N}`,`오늘도 즐거운 하루`,`${N}는 잘 웃어요`],'예쁜 말 따라 쓰기')};
P.reward=(g,o)=>{
 g.fillStyle='#fffaf3';g.fillRect(0,0,W,H);
 g.strokeStyle=C.warm;g.lineWidth=1.6*MM;rr.call(g,16*MM,16*MM,W-32*MM,H-32*MM,12*MM);g.stroke();
 g.textAlign='center';g.textBaseline='middle';g.fillStyle=C.ink;g.font=F('b',13*MM);g.fillText('참 잘했어요!',W/2,48*MM);
 g.font=F('m',6*MM);g.fillStyle=C.sub;g.fillText(`${callName(o.name)}가 한 장 끝낼 때마다 칸에 스티커나 도장을 찍어요`,W/2,64*MM);
 const n=o.pages-2,cols=4,r=15*MM,inner=W-56*MM,gx=(inner-cols*2*r)/(cols-1);
 for(let i=0;i<Math.max(n,8);i++){const cx=28*MM+(i%cols)*(2*r+gx)+r,cy=95*MM+Math.floor(i/cols)*(2*r+12*MM);
  g.save();g.setLineDash([2*MM,1.6*MM]);g.strokeStyle='#f3c08f';g.lineWidth=.8*MM;g.beginPath();g.arc(cx,cy,r,0,7);g.stroke();g.restore();
  g.fillStyle='#d8b48d';g.font=F('b',7*MM);g.fillText(String(i+1),cx,cy)}
 bear(g,W/2,228*MM,40*MM);
 g.fillStyle=C.ink;g.font=F('b',7.5*MM);g.fillText(`${voc(o.name)}, 정말 멋지게 해냈어!`,W/2,262*MM);
 g.font=F('m',4.4*MM);g.fillStyle='#a5acb5';g.fillText('어디갈까청주 맞춤 학습지',W/2,H-24*MM);g.textAlign='left';
};
const PLAN={
 3:{title:'선 긋기·이름 놀이책',cell:30,pages:['cover','lines1','lines2','name','num5','reward']},
 4:{title:'한글·숫자 놀이책',cell:27,pages:['cover','lines1','lines2','name','cons1','num5','reward']},
 5:{title:'한글·숫자 놀이책',cell:24,pages:['cover','lines2','name','cons1','cons2','num10','sent1','reward']},
 6:{title:'한글·숫자 공부책',cell:21,pages:['cover','name','cons1','cons2','vowel','num10','num20','sent1','reward']},
 7:{title:'한글·숫자 공부책',cell:19,pages:['cover','name','cons2','vowel','num20','sent1','sent2','reward']}
};
P.lines1=(g,o)=>P.lines(g,o,1);P.lines2=(g,o)=>P.lines(g,o,2);

async function fontsReady(){
 const a=new FontFace('KRWS','url(/fonts/kr-medium.woff)',{weight:'500'}),b=new FontFace('KRWS','url(/fonts/kr-bold.woff)',{weight:'700'});
 await Promise.all([a.load(),b.load()]);document.fonts.add(a);document.fonts.add(b);
}
async function render(name,age,onProg){
 const plan=PLAN[age];const o={name,age,title:plan.title,cell:plan.cell,pages:plan.pages.length};
 const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');
 const pdf=await PDFLib.PDFDocument.create();pdf.setTitle(`${name} 맞춤 학습지`);pdf.setCreator('어디갈까청주');
 const previews=[];
 for(let i=0;i<plan.pages.length;i++){
  o.page=i+1;g.setLineDash([]);g.textBaseline='alphabetic';g.textAlign='left';
  P[plan.pages[i]](g,o);
  const blob=await new Promise(r=>cv.toBlob(r,'image/png'));const bytes=new Uint8Array(await blob.arrayBuffer());
  const img=await pdf.embedPng(bytes);const pg=pdf.addPage([595.28,841.89]);pg.drawImage(img,{x:0,y:0,width:595.28,height:841.89});
  if(i<3)previews.push(cv.toDataURL('image/jpeg',.7));
  onProg&&onProg(i+1,plan.pages.length);
 }
 return {bytes:await pdf.save(),previews,count:plan.pages.length};
}
window.WS={render,fontsReady,PLAN,callName};
})();
