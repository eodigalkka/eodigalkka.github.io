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
const CHR=()=>window.WSCHAR;
// 캐릭터 테두리: 얇은 틀 + 무늬, 오른쪽 아래에 캐릭터
function frame(g,o){const ch=CHR().get(o.char),ins=6.5*MM;
 g.save();g.strokeStyle=ch.frame;g.lineWidth=.7*MM;rr.call(g,ins,ins,W-2*ins,H-2*ins,6*MM);g.stroke();
 const pts=[],step=24*MM;
 for(let x=ins+18*MM;x<W-ins-14*MM;x+=step)pts.push([x,ins]);
 for(let y=ins+20*MM;y<H-ins-30*MM;y+=step){pts.push([ins,y]);pts.push([W-ins,y])}
 for(let x=ins+18*MM;x<W-ins-34*MM;x+=step)if(Math.abs(x-W/2)>52*MM)pts.push([x,H-ins]);
 pts.forEach(([x,y],i)=>{g.fillStyle='#fff';g.beginPath();g.arc(x,y,3.6*MM,0,7);g.fill();CHR().motif(g,ch.motif[i%2],x,y,5.2*MM,ch.frame)});
 g.fillStyle='#fff';g.beginPath();g.arc(W-17*MM,H-16*MM,12*MM,0,7);g.fill();
 CHR().draw(g,o.char,W-17*MM,H-17*MM,19*MM,'color');g.restore()}
function header(g,o,title,sub){
 g.fillStyle='#fff';g.fillRect(0,0,W,H);frame(g,o);
 g.fillStyle=C.soft;rr.call(g,15*MM,12*MM,W-30*MM,22*MM,6*MM);g.fill();
 CHR().draw(g,o.char,27*MM,22.5*MM,15*MM,'color');
 g.fillStyle=C.ink;let fs=9*MM;g.font=F('b',fs);while(g.measureText(title).width>W-92*MM&&fs>5*MM){fs-=.3*MM;g.font=F('b',fs)}g.textBaseline='middle';g.textAlign='left';g.fillText(title,37*MM,21*MM);
 if(sub){g.fillStyle=C.sub;let ss=4.6*MM;g.font=F('m',ss);while(g.measureText(sub).width>W-92*MM&&ss>3.2*MM){ss-=.2*MM;g.font=F('m',ss)}g.fillText(sub,37*MM,29.2*MM)}
 if(o.day){const bx=W-50*MM;g.fillStyle='#fff';rr.call(g,bx,16*MM,30*MM,14*MM,7*MM);g.fill();g.strokeStyle='#e6d3bd';g.lineWidth=.4*MM;g.stroke();
  g.textAlign='center';g.fillStyle=C.warm;g.font=F('b',4.6*MM);g.fillText(`${o.day}일차`,bx+15*MM,23.2*MM)}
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
const solo=o=>o.age>=7,E=o=>solo(o)?'empty':'trace';
function startDot(g,x,y){g.beginPath();g.arc(x,y,3.8*MM,0,7);g.fillStyle=C.main;g.fill();g.fillStyle='#fff';g.font=F('b',2.9*MM);g.textAlign='center';g.textBaseline='middle';g.fillText('시작',x,y+.2*MM);g.textAlign='left'}

// ---------- 쪽 종류 ----------
const P={};
P.cover=(g,o)=>{
 g.fillStyle='#fffaf3';g.fillRect(0,0,W,H);
 g.strokeStyle=C.warm;g.lineWidth=2.2*MM;rr.call(g,14*MM,14*MM,W-28*MM,H-28*MM,14*MM);g.stroke();
 g.setLineDash([3*MM,3*MM]);g.lineWidth=.8*MM;g.strokeStyle='#f3c08f';rr.call(g,20*MM,20*MM,W-40*MM,H-40*MM,10*MM);g.stroke();g.setLineDash([]);
 [[45,48,7,'#ffd166'],[165,60,5,'#f7a1b5'],[38,230,5,'#9ad1c0'],[172,250,7,'#ffd166'],[60,120,4,'#9ad1c0'],[155,135,4,'#f7a1b5']].forEach(([x,y,r,c])=>star(g,x*MM,y*MM,r*MM,c));
 CHR().draw(g,o.char,W/2,90*MM,72*MM,'color');
 g.textAlign='center';g.textBaseline='middle';g.fillStyle=C.ink;
 const nm=o.name.length>3?14:17;g.font=F('b',nm*MM);g.fillText(`${o.name}의`,W/2,150*MM);
 g.font=F('b',13*MM);g.fillText(o.title,W/2,172*MM);
 g.fillStyle=C.warm;rr.call(g,W/2-30*MM,186*MM,60*MM,13*MM,6.5*MM);g.fill();
 g.fillStyle='#fff';g.font=F('b',6.2*MM);g.fillText(`${o.age}살 · ${o.week}주차 · 7일`,W/2,192.8*MM);
 g.fillStyle=C.sub;g.font=F('m',5.4*MM);g.fillText('시작한 날:    월    일',W/2,222*MM);g.fillText('다 한 날:    월    일',W/2,234*MM);
 g.font=F('m',4.2*MM);g.fillStyle='#a5acb5';g.fillText('하루에 2장씩 7일, 천천히 해도 괜찮아요',W/2,262*MM);
 g.textAlign='left';
};
P.lines=(g,o,set)=>{
 header(g,o,['','선 따라 그리기','구불구불 선 따라 그리기','여러 가지 선 따라 그리기','선 그리기 복습'][set],'시작 점에서 출발해 별까지 연필로 따라가요');
 const top=46*MM,rowH=40*MM,x0=30*MM,x1=W-28*MM;
 const kinds=set==1?['straight','straight2','zig','mount','step','zig2']:set==2?['wave','wave2','loop','arch','spiral','zigwave']:set==3?['mount','wave','step','loop','zig','arch']:['zig2','arch','spiral','wave2','mount','loop'];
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
 const kinds=[];for(let i=0;i<rowsN;i++)kinds.push(i===0?'sample':i<rowsN-2?'trace':E(o));
 const xl=20*MM+((W-40*MM)-seq.length*s)/2;
 const rg=7*MM;kinds.forEach((kd,i)=>{const y=52*MM+i*(s+rg);seq.forEach((ch,j)=>{if(ch)cell(g,xl+j*s,y,s,ch,kd)});
  if(i===0){g.fillStyle=C.main;g.font=F('b',4*MM);g.fillText('보고 쓰기',xl,y-2*MM)}
  if(i===1){g.fillStyle=C.sub;g.font=F('b',4*MM);g.fillText('따라 쓰기',xl,y-2*MM)}
  if(i===rowsN-2&&solo(o)){g.fillStyle=C.warm;g.font=F('b',4*MM);g.fillText('혼자 써 보기',xl,y-2*MM)}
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
  for(let c=0;c<cols;c++)cell(g,xl+c*s,y,s,j,c===0?'sample':c<cols-2?'trace':E(o),.72);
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
  for(let c=0;c<cols;c++)cell(g,xl+c*s,y,s,String(n),c===0?'sample':c<cols-2?'trace':E(o),n>=10?.62:.74);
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
  ['sample','trace',E(o)].forEach(kd=>{for(let c=0;c<cols;c++){const t=ch[c]||'';cell(g,xl+c*s,y,s,t===' '?'':t,kd,.7)}y+=s+2*MM});
  y+=12*MM;});
}
P.sent1=(g,o)=>{const N=callName(o.name);sentPage(g,o,o.age<=5?[`나는 ${o.name}`,`${N}는 멋져요`,`${N} 최고`]:[`나는 ${o.name}`,`${N}는 멋져요`,`${N}는 할 수 있어`],'내 이름으로 문장 쓰기')};
P.sent2=(g,o)=>{const N=callName(o.name);sentPage(g,o,[`사랑해요 ${N}`,`오늘도 즐거운 하루`,`${N}는 잘 웃어요`],'예쁜 말 따라 쓰기')};
P.color=(g,o)=>{const ch=CHR().get(o.char),O='#3b2f2a';
 g.fillStyle='#fff';g.fillRect(0,0,W,H);
 g.strokeStyle=ch.frame;g.lineWidth=1.6*MM;rr.call(g,14*MM,14*MM,W-28*MM,H-28*MM,12*MM);g.stroke();
 g.textAlign='center';g.textBaseline='middle';g.fillStyle=C.ink;g.font=F('b',11*MM);g.fillText(`${callName(o.name)}의 색칠 놀이`,W/2,34*MM);
 g.font=F('m',5.2*MM);g.fillStyle=C.sub;g.fillText('7일 동안 정말 잘했어요! 좋아하는 색으로 칠해 봐요',W/2,46*MM);
 CHR().motif(g,'sun',W-42*MM,70*MM,30*MM,'#ffd166','line');
 CHR().motif(g,'cloud',40*MM,68*MM,34*MM,'#fff','line');CHR().motif(g,'cloud',W/2+30*MM,62*MM,22*MM,'#fff','line');
 CHR().draw(g,o.char,W/2,150*MM,118*MM,'line');
 g.strokeStyle=O;g.lineWidth=.9*MM;g.lineCap='round';g.beginPath();g.moveTo(22*MM,214*MM);
 for(let x=22;x<=W/MM-22;x+=2){g.lineTo(x*MM,(214+Math.sin(x/9)*2.2)*MM)}g.stroke();
 [30,58,W/MM-58,W/MM-30].forEach((x,i)=>CHR().motif(g,ch.motif[i%2],x*MM,(226+(i%2)*4)*MM,15*MM,ch.frame,'line'));
 [[44,200],[W/MM-44,198]].forEach(([x,y])=>CHR().motif(g,'flower',x*MM,y*MM,13*MM,'#fff','line'));
 let fs=30*MM;g.font=F('b',fs);while(g.measureText(o.name).width>110*MM){fs-=MM;g.font=F('b',fs)}
 g.lineJoin='round';g.lineWidth=.9*MM;g.strokeStyle=O;g.strokeText(o.name,W/2,252*MM);
 g.font=F('m',5*MM);g.fillStyle=C.sub;g.fillText('색칠한 날:      월      일',W/2,274*MM);
 g.font=F('m',3.6*MM);g.fillStyle='#a5acb5';g.fillText(`${o.name} 맞춤 학습지 · ${o.page}쪽 · eodigalkka.github.io`,W/2,H-9*MM);g.textAlign='left';
};
P.reward=(g,o)=>{
 g.fillStyle='#fffaf3';g.fillRect(0,0,W,H);
 g.strokeStyle=C.warm;g.lineWidth=1.6*MM;rr.call(g,16*MM,16*MM,W-32*MM,H-32*MM,12*MM);g.stroke();
 g.textAlign='center';g.textBaseline='middle';g.fillStyle=C.ink;g.font=F('b',13*MM);g.fillText('참 잘했어요!',W/2,48*MM);
 g.font=F('m',6*MM);g.fillStyle=C.sub;g.fillText(`하루치를 다 하면 그날 칸에 스티커나 도장을 찍어요`,W/2,64*MM);
 const n=7,cols=4,r=17*MM,inner=W-56*MM,gx=(inner-cols*2*r)/(cols-1);
 for(let i=0;i<n;i++){const cx=28*MM+(i%cols)*(2*r+gx)+r+(i>=4?(2*r+gx)/2:0),cy=95*MM+Math.floor(i/cols)*(2*r+12*MM);
  g.save();g.setLineDash([2*MM,1.6*MM]);g.strokeStyle='#f3c08f';g.lineWidth=.8*MM;g.beginPath();g.arc(cx,cy,r,0,7);g.stroke();g.restore();
  g.fillStyle='#d8b48d';g.font=F('b',6.5*MM);g.fillText(`${i+1}일`,cx,cy)}
 CHR().draw(g,o.char,W/2,226*MM,44*MM,'color');
 g.fillStyle=C.ink;g.font=F('b',7.5*MM);g.fillText(`${voc(o.name)}, 정말 멋지게 해냈어!`,W/2,262*MM);
 g.font=F('m',4.4*MM);g.fillStyle='#a5acb5';g.fillText('어디갈까청주 맞춤 학습지',W/2,H-24*MM);g.textAlign='left';
};

// ---------- 시드 난수(이름+쪽 번호로 늘 같은 결과) ----------
function rng(seed){let h=2166136261;for(const c of String(seed)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return()=>{h+=0x6D2B79F5;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}
// ---------- 도형 ----------
function shapePath(g,k,cx,cy,R){g.beginPath();
 if(k==='circle')g.arc(cx,cy,R,0,Math.PI*2);
 else if(k==='square')g.rect(cx-R*.9,cy-R*.9,R*1.8,R*1.8);
 else if(k==='tri'){g.moveTo(cx,cy-R);g.lineTo(cx+R*.98,cy+R*.75);g.lineTo(cx-R*.98,cy+R*.75);g.closePath()}
 else if(k==='star'){for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,rr=i%2?R*.45:R;g.lineTo(cx+rr*Math.cos(a),cy+rr*Math.sin(a)*1.02)}g.closePath()}
 else if(k==='heart'){g.moveTo(cx,cy+R*.85);g.bezierCurveTo(cx-R*1.25,cy-R*.05,cx-R*.75,cy-R*1.05,cx,cy-R*.45);g.bezierCurveTo(cx+R*.75,cy-R*1.05,cx+R*1.25,cy-R*.05,cx,cy+R*.85);g.closePath()}
 else if(k==='diamond'){g.moveTo(cx,cy-R);g.lineTo(cx+R*.75,cy);g.lineTo(cx,cy+R);g.lineTo(cx-R*.75,cy);g.closePath()}
 else if(k==='oval')g.ellipse(cx,cy,R*1.05,R*.7,0,0,Math.PI*2);
 else if(k==='rect')g.rect(cx-R*1.05,cy-R*.65,R*2.1,R*1.3);}
const SH_NAME={circle:'동그라미',square:'네모',tri:'세모',star:'별',heart:'하트',diamond:'마름모',oval:'달걀',rect:'긴 네모'};
P.shapes=(g,o,set)=>{
 const kinds=set===1?['circle','square','tri']:set===2?['star','heart','diamond']:['oval','rect','heart'];
 header(g,o,`도형 따라 그리기 ${['','①','②','③'][set]}`,'진한 도형을 보고, 점선을 따라 그린 뒤 혼자도 그려 봐요');
 const top=46*MM,rowH=(H-top-24*MM)/3;
 kinds.forEach((k,i)=>{const cy=top+rowH*i+rowH*.52,R=Math.min(rowH*.3,22*MM);
  g.fillStyle=C.main;g.font=F('b',5*MM);g.textAlign='left';g.textBaseline='alphabetic';g.fillText(SH_NAME[k],22*MM,top+rowH*i+9*MM);
  [0,1,2,3].forEach(j=>{const cx=20*MM+(W-40*MM)*(j+.5)/4;
   if(j===3){g.strokeStyle='#eef0f3';g.lineWidth=.4*MM;g.setLineDash([]);g.strokeRect(cx-R*1.25,cy-R*1.2,R*2.5,R*2.4);return}
   shapePath(g,k,cx,cy,R*(j===0?1:1));
   if(j===0){g.fillStyle='#fde6c8';g.fill();g.setLineDash([]);g.strokeStyle=C.warm;g.lineWidth=1.4*MM;g.stroke()}
   else{g.setLineDash([2*MM,1.7*MM]);g.lineCap='round';g.strokeStyle='#b8bec6';g.lineWidth=1.2*MM;g.stroke();g.setLineDash([]);
    // 시작 표시
    g.beginPath();g.arc(cx+(k==='circle'?R:0),cy-(k==='circle'?0:R*(k==='square'?.9:k==='oval'?.7:k==='rect'?.65:k==='heart'?.45:1)),1.8*MM,0,7);g.fillStyle=C.main;g.fill()}
  });
  if(i<2){g.strokeStyle='#eef0f3';g.lineWidth=.4*MM;g.beginPath();g.moveTo(20*MM,top+rowH*(i+1));g.lineTo(W-20*MM,top+rowH*(i+1));g.stroke()}
 });
};
P.shapes1=(g,o)=>P.shapes(g,o,1);P.shapes2=(g,o)=>P.shapes(g,o,2);P.shapes3=(g,o)=>P.shapes(g,o,3);
// ---------- 미로 ----------
P.maze=(g,o)=>{
 const rnd=rng(o.name+'maze'+o.page+'w'+o.week);const sz={3:[3,4],4:[4,5],5:[5,7],6:[6,8],7:[8,10]}[o.age],up=Math.min(o.week-1,2);const cw=sz[0]+up,chh=sz[1]+up;
 header(g,o,'미로 찾기',`${CHR().get(o.char).name}${(()=>{const n=CHR().get(o.char).name;const c=n.charCodeAt(n.length-1);return (c-0xAC00)%28?'이':'가'})()} 별까지 가는 길을 손가락으로 먼저 찾고, 연필로 그려요`);
 const areaW=W-44*MM,areaH=H-80*MM,cs=Math.min(areaW/cw,areaH/chh),x0=(W-cs*cw)/2,y0=52*MM;
 const N=cw*chh,vis=new Array(N).fill(false),wall=[];for(let i=0;i<N;i++)wall.push([1,1,1,1]); // 위 오른 아래 왼
 const st=[0];vis[0]=true;
 while(st.length){const c=st[st.length-1],x=c%cw,y=(c/cw)|0,nb=[];
  if(y>0&&!vis[c-cw])nb.push([c-cw,0,2]);if(x<cw-1&&!vis[c+1])nb.push([c+1,1,3]);if(y<chh-1&&!vis[c+cw])nb.push([c+cw,2,0]);if(x>0&&!vis[c-1])nb.push([c-1,3,1]);
  if(!nb.length){st.pop();continue}const [n,d,od]=nb[(rnd()*nb.length)|0];wall[c][d]=0;wall[n][od]=0;vis[n]=true;st.push(n)}
 g.fillStyle='#fffaf3';rr.call(g,x0-3*MM,y0-3*MM,cs*cw+6*MM,cs*chh+6*MM,4*MM);g.fill();
 g.strokeStyle='#5b4636';g.lineWidth=Math.max(1.1*MM,cs*.07);g.lineCap='round';g.beginPath();
 for(let c=0;c<N;c++){const x=x0+(c%cw)*cs,y=y0+((c/cw)|0)*cs;const w=wall[c];
  if(w[0]&&c!==0){g.moveTo(x,y);g.lineTo(x+cs,y)}if(w[3]){g.moveTo(x,y);g.lineTo(x,y+cs)}
  if(w[1]&&c!==N-1||(c===N-1&&false)){g.moveTo(x+cs,y);g.lineTo(x+cs,y+cs)}if(w[2]&&c!==N-1){g.moveTo(x,y+cs);g.lineTo(x+cs,y+cs)}}
 g.stroke();
 CHR().draw(g,o.char,x0+cs*.5,y0-cs*.3,Math.min(cs*1.1,17*MM),'color');star(g,x0+cs*(cw-.5),y0+cs*chh+cs*.25,Math.min(cs*.45,7*MM),'#ffc43d');
 g.fillStyle=C.main;g.font=F('b',4.2*MM);g.textAlign='left';g.textBaseline='alphabetic';g.fillText('출발',x0+cs*1.05,y0-1.5*MM);
 g.textAlign='right';g.fillText('도착',x0+cs*(cw-1)-1*MM,y0+cs*chh+5.5*MM);g.textAlign='left';
};
// ---------- 점 잇기 ----------
const DOTS={
 star:(()=>{const p=[];for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,r=i%2?.2:.46;p.push([.5+r*Math.cos(a),.52+r*Math.sin(a)])}return p})(),
 house:[[.2,.88],[.2,.48],[.5,.14],[.8,.48],[.8,.88],[.6,.88],[.6,.64],[.4,.64],[.4,.88]],
 heart:(()=>{const p=[];for(let k=0;k<10;k++){const t=Math.PI+k*2*Math.PI/10;const x=16*Math.pow(Math.sin(t),3),y=13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t);p.push([.5+x/36,.46-y/34])}return p})(),
 fish:[[.12,.5],[.3,.3],[.55,.24],[.75,.36],[.9,.2],[.88,.5],[.9,.8],[.75,.64],[.55,.76],[.3,.7]],
 boat:[[.15,.62],[.85,.62],[.72,.84],[.28,.84],[.15,.62],[.48,.62],[.48,.14],[.78,.52],[.5,.52]].slice(0,8),
 tree:[[.5,.1],[.72,.38],[.62,.38],[.82,.62],[.56,.62],[.56,.88],[.44,.88],[.44,.62],[.18,.62],[.38,.38],[.28,.38]]
};
P.dots=(g,o,which)=>{
 header(g,o,'점 잇기','1부터 순서대로 점을 이어요. 마지막 점은 1로 돌아가요. 무엇이 나올까요?');
 const list=which;const boxH=(H-70*MM)/list.length;
 list.forEach((k,bi)=>{const pts=DOTS[k],bx=30*MM,by=48*MM+bi*boxH,bw=W-60*MM,bh=boxH-8*MM,sc=Math.min(bw,bh);
  const ox=bx+(bw-sc)/2,oy=by;
  g.strokeStyle='#eef0f3';g.lineWidth=.4*MM;rr.call(g,bx-6*MM,by-2*MM,bw+12*MM,bh+4*MM,5*MM);g.stroke();
  pts.forEach((pt,i)=>{const x=ox+pt[0]*sc,y=oy+pt[1]*sc;g.beginPath();g.arc(x,y,i===0?2.6*MM:1.9*MM,0,7);g.fillStyle=i===0?C.main:'#3d4652';g.fill();
   g.fillStyle=i===0?C.main:C.ink;g.font=F('b',(o.age<=4?6:5)*MM);g.textAlign='center';g.textBaseline='middle';
   const cxm=pts.reduce((a,p)=>a+p[0],0)/pts.length,cym=pts.reduce((a,p)=>a+p[1],0)/pts.length;const ang=Math.atan2(y-(oy+cym*sc),x-(ox+cxm*sc));g.fillText(String(i+1),x+Math.cos(ang)*7.5*MM,y+Math.sin(ang)*7.5*MM)});
  g.textAlign='left';
 });
};
// ---------- 가갸거겨 ----------
const VV=['ㅏ','ㅑ','ㅓ','ㅕ','ㅗ','ㅛ','ㅜ','ㅠ','ㅡ','ㅣ'],VI=[0,2,4,6,8,12,13,17,18,20],CI={ㄱ:0,ㄴ:2,ㄷ:3,ㄹ:5,ㅁ:6,ㅂ:7,ㅅ:9,ㅇ:11,ㅈ:12,ㅊ:14,ㅋ:15,ㅌ:16,ㅍ:17,ㅎ:18};
const syl=(c,v)=>String.fromCharCode(0xAC00+(CI[c]*21+VI[v])*28);
P.gana=(g,o,part)=>{
 const cons=part===1?['ㄱ','ㄴ','ㄷ','ㄹ','ㅁ','ㅂ','ㅅ']:['ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ'];
 header(g,o,`가갸거겨 따라 쓰기 ${part===1?'①':'②'}`,'자음과 모음이 만나 글자가 돼요. 소리 내어 읽으며 써요');
 const s=Math.min((W-40*MM)/11,(H-80*MM)/(cons.length*2+1)),x0=(W-s*11)/2,y0=48*MM;
 VV.forEach((v,j)=>{g.fillStyle=C.soft;g.fillRect(x0+(j+1)*s,y0,s,s);g.fillStyle=C.main;g.font=F('b',s*.5);g.textAlign='center';g.textBaseline='middle';g.fillText(v,x0+(j+1.5)*s,y0+s*.53)});
 cons.forEach((c,i)=>{const y=y0+s+i*2*s;
  g.fillStyle=C.soft;g.fillRect(x0,y,s,s*2);g.fillStyle=C.main;g.font=F('b',s*.5);g.textAlign='center';g.textBaseline='middle';g.fillText(c,x0+s/2,y+s);
  VV.forEach((v,j)=>{cell(g,x0+(j+1)*s,y,s,syl(c,j),j===0?'sample':'trace',.72);solo(o)?cell(g,x0+(j+1)*s,y+s,s,'','empty'):cell(g,x0+(j+1)*s,y+s,s,syl(c,j),'trace',.72)});
 });g.textAlign='left';
};
P.gana1=(g,o)=>P.gana(g,o,1);P.gana2=(g,o)=>P.gana(g,o,2);
// ---------- 낱말 ----------
const WORDS={easy:['우유','나비','모자','오이','아기'],animal:['사자','토끼','기린','코끼리','거북이'],fruit:['사과','포도','딸기','바나나','수박'],ride:['버스','기차','자동차','비행기','자전거'],family:['엄마','아빠','할머니','할아버지','동생']};
const WT={easy:'쉬운 낱말',animal:'동물 이름',fruit:'과일 이름',ride:'탈것 이름',family:'가족 부르는 말'};
P.words=(g,o,k)=>{
 header(g,o,`낱말 따라 쓰기 · ${WT[k]}`,solo(o)?'첫 칸은 보고, 다음 칸은 따라, 마지막 줄은 혼자 써요':'첫 칸은 보고, 연한 글씨를 따라 써요');
 const ws=WORDS[k],s=Math.min(o.cell,20)*MM,cols=Math.floor((W-40*MM)/s),xl=20*MM+((W-40*MM)-cols*s)/2;let y=50*MM;
 const gapW=Math.min(9*MM,(H-60*MM-ws.length*2*s)/ws.length);
 ws.forEach(w=>{const ch=[...w],L=ch.length;let c=0;const seq=[];
  while(c+L<=cols){ch.forEach((t,j)=>seq.push([t,seq.filter(x=>x).length<L?'sample':'trace']));c+=L;if(c<cols){seq.push(null);c++}}
  seq.forEach((it,j)=>{if(it)cell(g,xl+j*s,y,s,it[0],it[1],.7)});
  let k2=0;for(let j=0;j<seq.length;j++){if(seq[j])solo(o)?cell(g,xl+j*s,y+s,s,'','empty'):cell(g,xl+j*s,y+s,s,seq[j][0],'trace',.7)}
  y+=2*s+gapW;});
};
P.wEasy=(g,o)=>P.words(g,o,'easy');P.wAnimal=(g,o)=>P.words(g,o,'animal');P.wFruit=(g,o)=>P.words(g,o,'fruit');P.wRide=(g,o)=>P.words(g,o,'ride');P.wFamily=(g,o)=>P.words(g,o,'family');
// 7살 미만: 답을 쓰지 않고 보기 3개 중 동그라미
function choices(g,ans,max,xr,cy,rnd,r){const set=[ans];while(set.length<3){const n=Math.max(1,Math.min(Math.max(max,ans+2),ans+((rnd()*5)|0)-2));if(!set.includes(n))set.push(n)}
 set.sort((a,b)=>a-b);set.forEach((n,i)=>{const cx=xr-(2-i)*r*2.6-r;g.beginPath();g.arc(cx,cy,r,0,7);g.fillStyle='#fff';g.fill();g.strokeStyle=C.cell;g.lineWidth=.45*MM;g.stroke();
 g.fillStyle=C.ink;g.font=F('b',r*1.05);g.textAlign='center';g.textBaseline='middle';g.fillText(String(n),cx,cy+r*.06)});g.textAlign='left'}
// ---------- 수 세기 ----------
function item(g,k,cx,cy,R){shapePath(g,k,cx,cy,R);g.fillStyle={circle:'#f6a04d',star:'#ffc43d',heart:'#f08da0',tri:'#7cc4a9',square:'#8fb6e8',diamond:'#b49be0'}[k]||'#f6a04d';g.fill()}
P.count=(g,o,max)=>{
 const rnd=rng(o.name+'count'+o.page+'w'+o.week);header(g,o,`몇 개일까요? (1~${max})`,solo(o)?'하나씩 손가락으로 세어 보고, 칸에 숫자를 써요':'하나씩 손가락으로 세어 보고, 맞는 숫자에 동그라미 해요');
 const rows=6,top=48*MM,rh=(H-top-26*MM)/rows,ks=['circle','star','heart','tri','square','diamond'];
 const ns=[];while(ns.length<rows){const n=1+((rnd()*max)|0);if(!ns.includes(n)||ns.length>=max)ns.push(n)}
 ns.forEach((n,i)=>{const y=top+i*rh,k=ks[i%ks.length],R=Math.min(5.2*MM,rh*.16),per=5;
  g.fillStyle=C.soft;rr.call(g,20*MM,y+2*MM,W-40*MM,rh-4*MM,4*MM);g.fill();
  for(let d=0;d<n;d++){const cx=30*MM+(d%per)*R*2.8+R,cy=y+rh/2+(n>per?(d<per?-R*1.4:R*1.4):0);item(g,k,cx,cy,R)}
  if(!solo(o)){choices(g,n,max,W-24*MM,y+rh/2,rnd,Math.min(rh*.2,7.5*MM));return}
  const s=Math.min(rh-10*MM,24*MM);cell(g,W-22*MM-s,y+(rh-s)/2,s,'','empty');
  g.fillStyle=C.sub;g.font=F('b',5*MM);g.textAlign='right';g.textBaseline='middle';g.fillText('개',W-24*MM-s-2*MM,y+rh/2);g.textAlign='left'});
};
P.count5=(g,o)=>P.count(g,o,5);P.count10=(g,o)=>P.count(g,o,10);
// ---------- 더하기·빼기 ----------
P.calc=(g,o,op)=>{
 const rnd=rng(o.name+op+o.page+'w'+o.week);const hard=false;header(g,o,op==='+'?(hard?'더하기':'더하기 (점을 세어 봐요)'):(hard?'빼기':'빼기 (지운 점은 빼요)'),(op==='+'?'두 묶음을 합치면 모두 몇 개일까요?':'처음 개수에서 X 표시한 만큼 빼요')+(solo(o)?'':' 맞는 숫자에 동그라미!'));
 const rows=7,top=48*MM,rh=(H-top-26*MM)/rows;
 const lv=o.age<=6?1:2,noDots=false;
 for(let i=0;i<rows;i++){let a,b;if(op==='+'){if(lv===1){a=1+((rnd()*3)|0);b=1+((rnd()*2)|0)}else{a=1+((rnd()*(lv===3?8:5))|0);b=1+((rnd()*Math.min(lv===3?9:5,10-a))|0)}}else{a=(lv===2?3:2)+((rnd()*4)|0);b=1+((rnd()*(a-1))|0)}
  const y=top+i*rh,cy=y+rh/2,R=Math.min(2.6*MM,rh*.09);
  g.fillStyle=i%2?'#fff':C.soft;g.fillRect(20*MM,y+1*MM,W-40*MM,rh-2*MM);
  const dots=(n,x,cross)=>{for(let d=0;d<n;d++){const cx=x+(d%5)*R*2.7,cy2=cy-R*1.5+Math.floor(d/5)*R*3;g.beginPath();g.arc(cx,cy2,R,0,7);g.fillStyle=op==='-'&&d>=n-cross?'#c9ccd1':(op==='+'&&x>60*MM?C.pink:C.warm);g.fill();
    if(op==='-'&&d>=n-cross){g.strokeStyle=C.ink;g.lineWidth=.5*MM;g.beginPath();g.moveTo(cx-R,cy2-R);g.lineTo(cx+R,cy2+R);g.moveTo(cx+R,cy2-R);g.lineTo(cx-R,cy2+R);g.stroke()}}};
  if(!noDots){if(op==='+'){dots(a,26*MM,0);dots(b,66*MM,0)}else dots(a,26*MM,b)}else{g.fillStyle=C.sub;g.font=F('m',4.2*MM);g.textAlign='left';g.textBaseline='middle';g.fillText(`${i+1}.`,26*MM,cy)}
  g.fillStyle=C.ink;g.font=F('b',8*MM);g.textBaseline='middle';g.textAlign='center';
  const eq=op==='+'?`${a} + ${b} =`:`${a} - ${b} =`;
  if(!solo(o)){g.fillText(eq,W*.52,cy);choices(g,op==='+'?a+b:a-b,10,W-22*MM,cy,rnd,Math.min(rh*.22,6.5*MM));g.textAlign='left';continue}
  g.fillText(eq,W*.66,cy);
  const s=Math.min(rh-8*MM,20*MM);cell(g,W-24*MM-s,cy-s/2,s,'','empty');g.textAlign='left'}
};
P.add=(g,o)=>P.calc(g,o,'+');P.sub=(g,o)=>P.calc(g,o,'-');
P.dotsA=(g,o)=>P.dots(g,o,['star','house']);P.dotsB=(g,o)=>P.dots(g,o,['heart','fish']);P.dotsC=(g,o)=>P.dots(g,o,['tree','boat']);
P.lines3=(g,o)=>P.lines(g,o,3);P.lines4=(g,o)=>P.lines(g,o,4);
P.name2=(g,o)=>{const c=o.cell;o.cell=Math.round(c*1.35);P.name(g,o);o.cell=c};

// 7일 × 하루 2장. 주차(1~4)에 따라 낱말 주제·선·점 잇기·문제가 바뀝니다.
const TITLE={3:'선 긋기·이름 놀이책',4:'한글·숫자 놀이책',5:'한글·숫자 놀이책',6:'한글·숫자 공부책',7:'한글·숫자 공부책'};
const CELL={3:30,4:28,5:26,6:24,7:21};
function plan(age,week){
 const w=(week-1)%4,TH=['wAnimal','wFruit','wRide','wFamily'],th=TH[w],th2=TH[(w+1)%4];
 const L=['lines1','lines2','lines3','lines4'],ln=i=>L[(w+i)%4],SH=['shapes1','shapes2','shapes3'],sh=i=>SH[(w+i)%3],DT=['dotsA','dotsB','dotsC'],dt=i=>DT[(w+i)%3];
 const G1=w%2?'gana2':'gana1',G2=w%2?'gana1':'gana2',C1=w%2?'cons2':'cons1',C2=w%2?'cons1':'cons2';
 const days={
  3:[[ln(0),sh(0)],['maze','count5'],[ln(1),'name'],[sh(1),'maze'],[ln(2),'count5'],['name2',sh(2)],[ln(3),'maze']],
  4:[[ln(0),'name'],[sh(0),'maze'],['count5','num5'],[ln(1),'name2'],[ln(2),'maze'],['num5','count5'],[sh(1),sh(2)]],
  5:[['name','count5'],[C1,'maze'],['num5',sh(0)],[C2,'count10'],['num10',dt(0)],['vowel','maze'],['wEasy','add']],
  6:[['name',C1],['num10','maze'],[C2,'count10'],['vowel','add'],['wEasy',dt(0)],[G1,'maze'],[th,'add']],
  7:[['name2',G1],['add','wEasy'],[G2,'maze'],['sub',th],['num20','count10'],['add',th2],['sent1','sub']]
 }[age];
 const out=[['cover',0]];days.forEach((d,i)=>d.forEach(k=>out.push([k,i+1])));out.push(['reward',0]);out.push(['color',0]);return out;
}
const PLAN={};[3,4,5,6,7].forEach(a=>PLAN[a]={title:TITLE[a],cell:CELL[a],pages:plan(a,1).map(x=>x[0])});
P.lines1=(g,o)=>P.lines(g,o,1);P.lines2=(g,o)=>P.lines(g,o,2);

async function fontsReady(){
 const a=new FontFace('KRWS','url(/fonts/kr-medium.woff)',{weight:'500'}),b=new FontFace('KRWS','url(/fonts/kr-bold.woff)',{weight:'700'});
 await Promise.all([a.load(),b.load()]);document.fonts.add(a);document.fonts.add(b);
}
async function render(name,age,onProg,week,char){
 week=week||1;const list=plan(age,week);const o={name,age,week,char:char||'bear',title:TITLE[age],cell:CELL[age],pages:list.length};
 const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d');
 const pdf=await PDFLib.PDFDocument.create();pdf.setTitle(`${name} 맞춤 학습지 ${week}주차`);pdf.setCreator('어디갈까청주');
 const previews=[];
 for(let i=0;i<list.length;i++){
  o.page=i+1;o.day=list[i][1];g.setLineDash([]);g.textBaseline='alphabetic';g.textAlign='left';
  P[list[i][0]](g,o);
  const blob=await new Promise(r=>cv.toBlob(r,'image/png'));const bytes=new Uint8Array(await blob.arrayBuffer());
  const img=await pdf.embedPng(bytes);const pg=pdf.addPage([595.28,841.89]);pg.drawImage(img,{x:0,y:0,width:595.28,height:841.89});
  if(i<3)previews.push(cv.toDataURL('image/jpeg',.7));
  onProg&&onProg(i+1,list.length);
 }
 return {bytes:await pdf.save(),previews,count:list.length};
}
window.WS={render,fontsReady,PLAN,plan,callName};
})();
