// 학습지 오리지널 캐릭터 (직접 그린 도형 캐릭터 — 기존 캐릭터를 본뜨지 않음)
// draw(g,id,cx,cy,size,mode)  mode: 'color' | 'line'(색칠용 선화)
(function(){
const O='#3b2f2a';
const LIST=[
 {id:'bear',name:'곰돌이',frame:'#f3c08f',motif:['heart','star']},
 {id:'bunny',name:'토끼',frame:'#f5b3c6',motif:['carrot','flower']},
 {id:'puppy',name:'강아지',frame:'#e3bf91',motif:['bone','paw']},
 {id:'cat',name:'고양이',frame:'#f4b06a',motif:['fish','paw']},
 {id:'dino',name:'공룡',frame:'#9dd497',motif:['leaf','star']},
 {id:'unicorn',name:'유니콘',frame:'#c6b3ee',motif:['star','heart']},
 {id:'car',name:'자동차',frame:'#9cc6ee',motif:['cloud','star']}
];
function draw(g,id,cx,cy,s,mode){
 const line=mode==='line',k=s/100,MM=2480/210;
 const lw=Math.min(Math.max(s*.03,.3*MM),1.0*MM)/k;
 g.save();g.translate(cx,cy);g.scale(k,k);g.lineJoin='round';g.lineCap='round';g.setLineDash([]);
 const sh=(fill,path)=>{g.beginPath();path();g.fillStyle=line?'#fff':fill;g.fill();g.lineWidth=lw;g.strokeStyle=O;g.stroke()};
 const E=(x,y,rx,ry,r)=>()=>g.ellipse(x,y,rx,ry,r||0,0,Math.PI*2);
 const Cc=(x,y,r)=>E(x,y,r,r);
 const dot=(x,y,r)=>{g.beginPath();g.arc(x,y,r,0,7);g.fillStyle=O;g.fill();if(r>2.4){g.beginPath();g.arc(x+r*.35,y-r*.38,r*.32,0,7);g.fillStyle='#fff';g.fill()}};
 const stroke=(fn,w)=>{g.beginPath();fn();g.lineWidth=w||lw;g.strokeStyle=O;g.stroke()};
 const cheek=(x,y)=>{if(line)return;g.beginPath();g.ellipse(x,y,5.5,3.6,0,0,7);g.fillStyle='rgba(242,120,120,.35)';g.fill()};
 const smile=(y,w)=>stroke(()=>{g.moveTo(-w,y);g.quadraticCurveTo(-w/2,y+w*.9,0,y);g.quadraticCurveTo(w/2,y+w*.9,w,y)});
 const tri=(a,b,c)=>()=>{g.moveTo(...a);g.lineTo(...b);g.lineTo(...c);g.closePath()};
 const thick=(fn,col,w)=>{g.beginPath();fn();g.lineWidth=w+lw*2;g.strokeStyle=O;g.stroke();g.beginPath();fn();g.lineWidth=w;g.strokeStyle=line?'#fff':col;g.stroke()};
 const feet=c=>{sh(c,E(-12,45,9,5));sh(c,E(12,45,9,5))};
 if(id==='bear'){const c='#c98b5a';
  feet(c);sh(c,E(0,30,22,17));sh('#f3d9b8',E(0,32,12,10));
  sh(c,Cc(-22,-28,10));sh(c,Cc(22,-28,10));sh(c,Cc(0,-4,30));
  if(!line){g.beginPath();g.arc(-22,-28,5,0,7);g.arc(22,-28,5,0,7);g.fillStyle='#e8b088';g.fill()}
  sh('#f3d9b8',E(0,6,12,9));dot(-11,-9,3.4);dot(11,-9,3.4);sh(O,E(0,2,4.2,3));stroke(()=>{g.moveTo(0,5);g.lineTo(0,9)});smile(9,4);cheek(-19,4);cheek(19,4)}
 else if(id==='bunny'){const c='#fbf5f1';
  feet(c);sh(c,E(0,30,22,17));
  sh(c,E(-12,-42,8.5,22,-.15));sh(c,E(12,-42,8.5,22,.15));
  if(!line){g.fillStyle='#f6b9c9';g.beginPath();g.ellipse(-12,-40,4,14,-.15,0,7);g.fill();g.beginPath();g.ellipse(12,-40,4,14,.15,0,7);g.fill()}
  else{stroke(()=>{g.ellipse(-12,-40,4,14,-.15,0,7)},lw*.7);stroke(()=>{g.ellipse(12,-40,4,14,.15,0,7)},lw*.7)}
  sh(c,Cc(0,-2,29));dot(-11,-6,3.4);dot(11,-6,3.4);sh('#f48fa8',tri([-3.5,3],[3.5,3],[0,6.5]));
  stroke(()=>{g.moveTo(0,6.5);g.lineTo(0,9);g.moveTo(-5,9);g.quadraticCurveTo(-2.5,12,0,9);g.quadraticCurveTo(2.5,12,5,9)});cheek(-19,5);cheek(19,5)}
 else if(id==='puppy'){const c='#efc796',d='#b9824a';
  thick(()=>{g.moveTo(18,28);g.quadraticCurveTo(32,22,30,10)},c,6);
  feet(c);sh(c,E(0,30,22,17));sh('#fff3e3',E(0,33,11,9));
  sh(c,Cc(0,-4,30));sh(d,E(-28,-6,10,19,.35));sh(d,E(28,-6,10,19,-.35));
  if(!line){g.beginPath();g.ellipse(12,-10,9,8.5,.2,0,7);g.fillStyle='#d9a56c';g.fill()}sh('#fff3e3',E(0,7,13,9));
  dot(-11,-9,3.4);dot(11,-9,3.4);sh(O,E(0,2,4.5,3.2));stroke(()=>{g.moveTo(0,5);g.lineTo(0,9)});smile(9,4.5);
  sh('#f48fa8',()=>{g.moveTo(-2.6,11);g.lineTo(2.6,11);g.lineTo(2.6,14);g.arc(0,14,2.6,0,Math.PI);g.closePath()});cheek(-20,5);cheek(20,5)}
 else if(id==='cat'){const c='#f6b56e';
  thick(()=>{g.moveTo(18,36);g.bezierCurveTo(40,36,36,12,44,6)},c,6);
  feet(c);sh(c,E(0,30,22,17));sh('#fff1e0',E(0,33,11,9));
  sh(c,tri([-27,-16],[-25,-44],[-5,-30]));sh(c,tri([27,-16],[25,-44],[5,-30]));
  if(!line){g.fillStyle='#f6a7b8';g.beginPath();g.moveTo(-23,-22);g.lineTo(-22,-37);g.lineTo(-11,-29);g.fill();g.beginPath();g.moveTo(23,-22);g.lineTo(22,-37);g.lineTo(11,-29);g.fill()}
  sh(c,E(0,-4,31,28));
  stroke(()=>{g.moveTo(-6,-30);g.lineTo(-5,-23);g.moveTo(0,-32);g.lineTo(0,-24);g.moveTo(6,-30);g.lineTo(5,-23)});
  dot(-11,-6,3.4);dot(11,-6,3.4);sh('#f48fa8',tri([-3,2],[3,2],[0,5]));
  stroke(()=>{g.moveTo(0,5);g.lineTo(0,7);g.moveTo(-5,7);g.quadraticCurveTo(-2.5,10,0,7);g.quadraticCurveTo(2.5,10,5,7)});
  stroke(()=>{g.moveTo(-14,4);g.lineTo(-30,1);g.moveTo(-14,8);g.lineTo(-30,9);g.moveTo(14,4);g.lineTo(30,1);g.moveTo(14,8);g.lineTo(30,9)},lw*.6);cheek(-19,6);cheek(19,6)}
 else if(id==='dino'){const c='#8fd18a',sp='#f6a35b';
  sh(c,()=>{g.moveTo(16,26);g.quadraticCurveTo(40,30,48,14);g.quadraticCurveTo(40,40,14,40);g.closePath()});
  feet(c);sh(c,E(0,30,22,17));sh('#e4f4c6',E(0,33,12,11));
  sh(sp,tri([-16,-30],[-10,-44],[-4,-32]));sh(sp,tri([-5,-33],[0,-48],[5,-33]));sh(sp,tri([4,-32],[10,-44],[16,-30]));
  sh(c,E(0,-4,31,28));sh(c,E(-21,24,4,7,.5));sh(c,E(21,24,4,7,-.5));
  dot(-12,-9,3.6);dot(12,-9,3.6);dot(-4,1,1.2);dot(4,1,1.2);smile(7,9);cheek(-21,3);cheek(21,3);
  if(!line){g.fillStyle='#78bd73';[[-18,-18,3],[16,-20,2.4],[22,-6,2]].forEach(([x,y,r])=>{g.beginPath();g.arc(x,y,r,0,7);g.fill()})}}
 else if(id==='unicorn'){const c='#fff8fb',M=['#f7a1c4','#c6a8f0','#8ecbf2','#ffd88a'];
  feet('#c6a8f0');sh(c,E(0,30,22,17));
  [[-27,-22,11],[-32,-4,10],[-29,13,9],[27,-22,11],[32,-4,10],[29,13,9]].forEach(([x,y,r],i)=>sh(M[i%3],Cc(x,y,r)));
    sh(c,E(0,-4,28,28));
  sh(M[3],tri([-6,-30],[6,-30],[0,-62]));stroke(()=>{g.moveTo(-4,-38);g.lineTo(4,-41);g.moveTo(-3,-46);g.lineTo(3,-49);g.moveTo(-2,-54);g.lineTo(2,-56)},lw*.7);
  [[-12,-34,8],[0,-31,7],[12,-34,8]].forEach(([x,y,r],i)=>sh(M[i],Cc(x,y,r)));
  stroke(()=>{g.moveTo(-15,-6);g.quadraticCurveTo(-11,-1,-7,-6);g.moveTo(15,-6);g.quadraticCurveTo(11,-1,7,-6);g.moveTo(-15,-6);g.lineTo(-18,-9);g.moveTo(15,-6);g.lineTo(18,-9)});
  dot(-3,8,1.1);dot(3,8,1.1);smile(13,4);cheek(-19,3);cheek(19,3)}
 else if(id==='car'){const c='#f26b5b';
  sh(c,()=>{g.moveTo(-26,2);g.lineTo(-18,-22);g.quadraticCurveTo(-16,-26,-11,-26);g.lineTo(14,-26);g.quadraticCurveTo(19,-26,21,-22);g.lineTo(30,2);g.closePath()});
  sh('#cfeafb',()=>{g.moveTo(-19,0);g.lineTo(-13,-19);g.lineTo(0,-19);g.lineTo(0,0);g.closePath()});
  sh('#cfeafb',()=>{g.moveTo(4,0);g.lineTo(4,-19);g.lineTo(16,-19);g.lineTo(23,0);g.closePath()});
  sh(c,()=>{const x=-46,y=0,w=92,h=26,r=10;g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()});
  sh('#ffd166',E(40,9,4.5,4));sh('#ffe9b0',E(-42,9,3,4));
  stroke(()=>{g.moveTo(2,4);g.lineTo(2,18);g.moveTo(8,8);g.lineTo(13,8)});
  [-26,26].forEach(x=>{sh('#5b5f66',Cc(x,26,11));sh('#dfe3e8',Cc(x,26,4.5))});
  if(!line){g.fillStyle='rgba(255,255,255,.55)';g.beginPath();g.ellipse(-30,6,8,2,0,0,7);g.fill()}}
 g.restore();
}
// 작은 무늬 (테두리·배경)
function motif(g,kind,cx,cy,s,col,mode){
 const line=mode==='line',k=s/20;g.save();g.translate(cx,cy);g.scale(k,k);g.lineJoin='round';g.lineCap='round';g.setLineDash([]);
 const lw=line?Math.min(Math.max(s*.06,.3*2480/210),.8*2480/210)/k:0;
 const fin=f=>{g.fillStyle=line?'#fff':(f||col);g.fill();if(line){g.lineWidth=lw;g.strokeStyle=O;g.stroke()}};
 g.beginPath();
 if(kind==='star'){for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,r=i%2?4.4:10;g.lineTo(r*Math.cos(a),r*Math.sin(a))}g.closePath();fin()}
 else if(kind==='heart'){g.moveTo(0,8);g.bezierCurveTo(-12,0,-9,-10,0,-4);g.bezierCurveTo(9,-10,12,0,0,8);fin()}
 else if(kind==='paw'){g.ellipse(0,3,6,5,0,0,7);fin();[[-7,-4],[-2.5,-8],[2.5,-8],[7,-4]].forEach(([x,y])=>{g.beginPath();g.arc(x,y,2.4,0,7);fin()})}
 else if(kind==='bone'){g.rect(-7,-2.4,14,4.8);[[-7.5,-2.6],[-7.5,2.6],[7.5,-2.6],[7.5,2.6]].forEach(([x,y])=>{g.moveTo(x+3,y);g.arc(x,y,3,0,7)});fin()}
 else if(kind==='fish'){g.ellipse(-1,0,7,4.6,0,0,7);g.moveTo(5,0);g.lineTo(10,-4.5);g.lineTo(10,4.5);g.closePath();fin()}
 else if(kind==='leaf'){g.moveTo(-8,6);g.quadraticCurveTo(-8,-8,8,-6);g.quadraticCurveTo(6,8,-8,6);fin()}
 else if(kind==='carrot'){g.moveTo(-4.2,-4);g.quadraticCurveTo(0,-6,4.2,-4);g.lineTo(0,10);g.closePath();fin();g.beginPath();g.moveTo(0,-4);g.lineTo(-3,-9);g.lineTo(0,-6);g.lineTo(3,-9);g.closePath();fin(line?null:'#7cc576')}
 else if(kind==='flower'){for(let i=0;i<5;i++){const a=i*Math.PI*2/5;g.beginPath();g.arc(Math.cos(a)*4.5,Math.sin(a)*4.5,3.4,0,7);fin()}g.beginPath();g.arc(0,0,2.6,0,7);fin(line?null:'#ffd166')}
 else if(kind==='cloud'){g.arc(-5,1,4.5,Math.PI*.5,Math.PI*1.5);g.arc(0,-2.5,5.5,Math.PI,0);g.arc(5.5,1,4,-Math.PI*.5,Math.PI*.5);g.closePath();fin()}
 else if(kind==='sun'){for(let i=0;i<8;i++){const a=i*Math.PI/4;g.moveTo(Math.cos(a)*8,Math.sin(a)*8);g.lineTo(Math.cos(a)*10.5,Math.sin(a)*10.5)}g.lineWidth=lw||1.2;g.strokeStyle=line?O:col;g.stroke();g.beginPath();g.arc(0,0,6,0,7);fin()}
 g.restore();
}
window.WSCHAR={LIST,draw,motif,get:id=>LIST.find(c=>c.id===id)||LIST[0]};
})();
