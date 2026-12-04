// 학습지 오리지널 캐릭터 (직접 그린 도형 캐릭터 — 기존 캐릭터를 본뜨지 않음)
// draw(g,id,cx,cy,size,mode)  mode: 'color' | 'line'(색칠용 선화)
(function(){
const O='#3b2f2a';
const LIST=[
 {id:'bear',cat:'동물',name:'곰돌이',frame:'#f3c08f',motif:['heart','star']},
 {id:'bunny',cat:'동물',name:'토끼',frame:'#f5b3c6',motif:['carrot','flower']},
 {id:'puppy',cat:'동물',name:'강아지',frame:'#e3bf91',motif:['bone','paw']},
 {id:'cat',cat:'동물',name:'고양이',frame:'#f4b06a',motif:['fish','paw']},
 {id:'panda',cat:'동물',name:'판다',frame:'#a9d39e',motif:['leaf','heart']},
 {id:'penguin',cat:'동물',name:'펭귄',frame:'#9cc6ee',motif:['snow','fish']},
 {id:'lion',cat:'동물',name:'사자',frame:'#f4c16a',motif:['star','heart']},
 {id:'elephant',cat:'동물',name:'코끼리',frame:'#b9c7d8',motif:['heart','cloud']},
 {id:'fox',cat:'동물',name:'여우',frame:'#f3a46b',motif:['leaf','star']},
 {id:'chick',cat:'동물',name:'병아리',frame:'#f7d774',motif:['flower','heart']},
 {id:'pig',cat:'동물',name:'아기돼지',frame:'#f5b3c6',motif:['heart','flower']},
 {id:'giraffe',cat:'동물',name:'기린',frame:'#f7d774',motif:['leaf','star']},
 {id:'monkey',cat:'동물',name:'원숭이',frame:'#e3bf91',motif:['banana','leaf']},
 {id:'tiger',cat:'동물',name:'호랑이',frame:'#f4b06a',motif:['paw','star']},
 {id:'dino',cat:'동물',name:'공룡',frame:'#9dd497',motif:['leaf','star']},
 {id:'unicorn',cat:'동물',name:'유니콘',frame:'#c6b3ee',motif:['star','heart']},
 {id:'car',cat:'탈것',name:'자동차',frame:'#9cc6ee',motif:['cloud','star']},
 {id:'bus',cat:'탈것',name:'버스',frame:'#f7d774',motif:['cloud','star']},
 {id:'police',cat:'탈것',name:'경찰차',frame:'#9cc6ee',motif:['star','cloud']},
 {id:'fire',cat:'탈것',name:'소방차',frame:'#f2a49b',motif:['star','cloud']},
 {id:'train',cat:'탈것',name:'기차',frame:'#a9d39e',motif:['cloud','star']},
 {id:'plane',cat:'탈것',name:'비행기',frame:'#9cc6ee',motif:['cloud','star']},
 {id:'rocket',cat:'탈것',name:'로켓',frame:'#c6b3ee',motif:['star','cloud']},
 {id:'ship',cat:'탈것',name:'배',frame:'#9cc6ee',motif:['fish','cloud']},
 {id:'excavator',cat:'중장비',name:'굴착기',frame:'#f7d774',motif:['cone','star']},
 {id:'dump',cat:'중장비',name:'덤프트럭',frame:'#f7c27a',motif:['cone','star']},
 {id:'mixer',cat:'중장비',name:'레미콘',frame:'#f7d774',motif:['cone','cloud']},
 {id:'forklift',cat:'중장비',name:'지게차',frame:'#f7c27a',motif:['cone','star']},
 {id:'crane',cat:'중장비',name:'크레인',frame:'#f7d774',motif:['cone','cloud']},
 {id:'dozer',cat:'중장비',name:'불도저',frame:'#f7c27a',motif:['cone','star']}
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
 const R=(x,y,w,h,r)=>()=>{g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()};
 const wheel=(x,y,r)=>{sh('#4b4f57',Cc(x,y,r));sh('#dfe3e8',Cc(x,y,r*.42))};
 const P=pts=>()=>{g.moveTo(...pts[0]);pts.slice(1).forEach(p=>g.lineTo(...p));g.closePath()};
 const GL='#cfeafb';
 if(id==='panda'){const c='#fdfdfd',k='#3d3d42';
  feet(k);sh(k,E(-19,26,6,9,.4));sh(k,E(19,26,6,9,-.4));sh(c,E(0,30,22,17));
  sh(k,Cc(-22,-28,10));sh(k,Cc(22,-28,10));sh(c,Cc(0,-4,30));
  sh(k,E(-11,-7,7,9,.5));sh(k,E(11,-7,7,9,-.5));
  if(!line){g.fillStyle='#fff';g.beginPath();g.arc(-10,-8,3.2,0,7);g.arc(10,-8,3.2,0,7);g.fill();dot(-10,-8,1.8);dot(10,-8,1.8)}else{dot(-10,-8,2.3);dot(10,-8,2.3)}
  sh(O,E(0,5,4,3));smile(9,4);cheek(-20,6);cheek(20,6)}
 else if(id==='penguin'){const c='#3b4a66';
  sh(c,E(-31,10,7,18,.35));sh(c,E(31,10,7,18,-.35));
  sh('#f6a35b',E(-11,47,9,4));sh('#f6a35b',E(11,47,9,4));
  sh(c,E(0,6,32,42));sh('#fff',E(0,14,22,31));
  dot(-10,-12,3.4);dot(10,-12,3.4);sh('#f6a35b',tri([-5,-5],[5,-5],[0,2]));cheek(-16,-2);cheek(16,-2)}
 else if(id==='lion'){const c='#f2c14e',m='#d9822b';
  feet(c);sh(c,E(0,30,22,17));sh('#fbe3a6',E(0,33,11,9));
  sh(m,()=>{for(let i=0;i<12;i++){const a=i*Math.PI/6;g.arc(Math.cos(a)*31,-4+Math.sin(a)*31,9,a-1.3,a+1.3)}g.closePath()});
  sh(c,Cc(-19,-24,6));sh(c,Cc(19,-24,6));sh(c,Cc(0,-4,26));
  sh('#fbe3a6',E(0,6,11,8));dot(-10,-8,3.4);dot(10,-8,3.4);sh('#8a5a3b',tri([-4,1],[4,1],[0,5]));stroke(()=>{g.moveTo(0,5);g.lineTo(0,8)});smile(8,4);cheek(-17,4);cheek(17,4)}
 else if(id==='elephant'){const c='#a9b8c9';
  sh(c,E(-30,-4,16,21,-.2));sh(c,E(30,-4,16,21,.2));
  if(!line){g.fillStyle='#f3c1cc';g.beginPath();g.ellipse(-30,-3,9,13,-.2,0,7);g.ellipse(30,-3,9,13,.2,0,7);g.fill()}
  feet(c);sh(c,E(0,30,22,17));sh(c,E(0,-4,25,25));
  thick(()=>{g.moveTo(0,4);g.quadraticCurveTo(-1,22,11,21)},c,9);
  dot(-10,-9,3.4);dot(10,-9,3.4);cheek(-16,2);cheek(16,2)}
 else if(id==='fox'){const c='#f08a3c',w='#fff6ec';
  sh(c,E(27,28,10,19,-.7));sh(w,E(33,17,5,6,-.7));
  feet(c);sh(c,E(0,30,22,17));sh(w,E(0,33,11,9));
  sh(c,tri([-26,-14],[-23,-46],[-6,-28]));sh(c,tri([26,-14],[23,-46],[6,-28]));
  if(!line){g.fillStyle='#5a3a2a';g.beginPath();g.moveTo(-22,-22);g.lineTo(-21,-37);g.lineTo(-12,-28);g.fill();g.beginPath();g.moveTo(22,-22);g.lineTo(21,-37);g.lineTo(12,-28);g.fill()}
  sh(c,E(0,-4,30,26));
  sh(w,()=>{g.moveTo(-29,0);g.quadraticCurveTo(-14,22,0,17);g.quadraticCurveTo(14,22,29,0);g.quadraticCurveTo(14,9,0,7);g.quadraticCurveTo(-14,9,-29,0);g.closePath()});
  dot(-11,-8,3.4);dot(11,-8,3.4);sh(O,E(0,9,3.4,2.6));smile(13,3)}
 else if(id==='chick'){const c='#ffd54f';
  sh('#f6a35b',E(-9,46,7,3.5));sh('#f6a35b',E(9,46,7,3.5));
  sh(c,E(-3,-31,4,8,-.4));sh(c,E(4,-32,4,8,.4));
  sh(c,Cc(0,8,36));sh('#f7c531',E(-27,14,8,13,.4));sh('#f7c531',E(27,14,8,13,-.4));
  dot(-11,0,3.4);dot(11,0,3.4);sh('#f6a35b',tri([-5,6],[5,6],[0,12]));cheek(-18,9);cheek(18,9)}
 else if(id==='pig'){const c='#f7b5c4';
  feet(c);sh(c,E(0,30,22,17));
  sh(c,tri([-24,-20],[-30,-42],[-8,-31]));sh(c,tri([24,-20],[30,-42],[8,-31]));
  sh(c,Cc(0,-4,30));sh('#f39bb0',E(0,6,11,8));dot(-4,6,1.8);dot(4,6,1.8);
  dot(-12,-11,3.4);dot(12,-11,3.4);smile(16,4);cheek(-20,4);cheek(20,4)}
 else if(id==='giraffe'){const c='#f6c453',sp='#d99a45';
  feet(c);sh(c,E(0,30,22,17));sh('#fbe3a6',E(0,33,11,9));sh(sp,E(-14,24,3.5,3));sh(sp,E(15,28,3,2.5));
  stroke(()=>{g.moveTo(-9,-28);g.lineTo(-11,-43);g.moveTo(9,-28);g.lineTo(11,-43)},lw*1.6);sh(sp,Cc(-11,-45,4.5));sh(sp,Cc(11,-45,4.5));
  sh(c,E(-29,-16,10,5,-.45));sh(c,E(29,-16,10,5,.45));
  sh(c,E(0,-6,27,29));sh(sp,E(-15,-22,4.5,3.5,.3));sh(sp,E(16,-20,3.5,3));sh(sp,E(-21,-3,3,2.5));sh(sp,E(20,-6,2.5,2));
  sh('#fbe3a6',E(0,11,15,10));dot(-5,9,1.5);dot(5,9,1.5);dot(-10,-9,3.4);dot(10,-9,3.4);smile(15,3);cheek(-19,3);cheek(19,3)}
 else if(id==='monkey'){const c='#a8724a',f='#f3d2a9';
  thick(()=>{g.moveTo(16,36);g.bezierCurveTo(42,40,44,10,32,8)},c,5);
  feet(c);sh(c,E(0,30,22,17));sh(f,E(0,33,11,9));
  sh(c,Cc(-29,-4,9));sh(c,Cc(29,-4,9));sh(f,Cc(-29,-4,5));sh(f,Cc(29,-4,5));
  sh(c,Cc(0,-4,28));stroke(()=>{g.moveTo(-3,-31);g.quadraticCurveTo(0,-39,5,-34)},lw);
  sh(f,()=>{g.moveTo(0,-12);g.bezierCurveTo(-6,-24,-25,-19,-21,-4);g.bezierCurveTo(-19,10,-10,19,0,19);g.bezierCurveTo(10,19,19,10,21,-4);g.bezierCurveTo(25,-19,6,-24,0,-12);g.closePath()});
  dot(-9,-6,3.4);dot(9,-6,3.4);dot(-2.5,5,1.3);dot(2.5,5,1.3);smile(10,5);cheek(-14,6);cheek(14,6)}
 else if(id==='tiger'){const c='#f39a3c',w='#fff5e6',k='#4a3426';
  thick(()=>{g.moveTo(18,30);g.quadraticCurveTo(38,30,36,10)},c,6);
  feet(c);sh(c,E(0,30,22,17));sh(w,E(0,33,11,9));
  sh(c,Cc(-21,-27,8));sh(c,Cc(21,-27,8));if(!line){g.fillStyle=w;g.beginPath();g.arc(-21,-27,4,0,7);g.arc(21,-27,4,0,7);g.fill()}
  sh(c,E(0,-4,30,27));sh(w,E(0,9,14,9));
  const st=(fn)=>{g.beginPath();fn();g.lineWidth=lw*1.5;g.strokeStyle=line?O:k;g.stroke()};
  st(()=>{g.moveTo(-6,-30);g.lineTo(-4,-22);g.moveTo(0,-31);g.lineTo(0,-23);g.moveTo(6,-30);g.lineTo(4,-22);g.moveTo(-30,-8);g.lineTo(-21,-6);g.moveTo(-29,0);g.lineTo(-22,0);g.moveTo(30,-8);g.lineTo(21,-6);g.moveTo(29,0);g.lineTo(22,0)});
  st(()=>{g.moveTo(-12,22);g.lineTo(-8,26);g.moveTo(12,22);g.lineTo(8,26)});
  dot(-11,-9,3.4);dot(11,-9,3.4);sh('#e07a7a',tri([-4,3],[4,3],[0,7]));stroke(()=>{g.moveTo(0,7);g.lineTo(0,10)});smile(10,4);cheek(-19,4);cheek(19,4)}
 else if(id==='bus'){const c='#ffc83d';
  sh(c,R(-46,-26,92,48,10));
  if(!line){g.fillStyle='#f29e3c';g.fillRect(-45,8,90,5)}
  [-38,-20,-2,16].forEach(x=>sh(GL,R(x,-18,14,15,3)));sh(GL,R(33,-18,10,22,3));
  stroke(()=>{g.moveTo(-40,4);g.lineTo(28,4)},lw*.7);sh('#fff3b0',E(43,12,2.5,3.5));
  wheel(-26,24,10);wheel(26,24,10)}
 else if(id==='police'){const c='#ffffff';
  sh('#e84a3c',R(-9,-34,9,7,2));sh('#3b82f6',R(0,-34,9,7,2));
  sh(c,()=>{g.moveTo(-26,2);g.lineTo(-18,-22);g.quadraticCurveTo(-16,-27,-11,-27);g.lineTo(14,-27);g.quadraticCurveTo(19,-27,21,-22);g.lineTo(30,2);g.closePath()});
  sh(GL,P([[-19,0],[-13,-19],[0,-19],[0,0]]));sh(GL,P([[4,0],[4,-19],[16,-19],[23,0]]));
  sh(c,R(-46,0,92,26,10));if(!line){g.fillStyle='#3b82f6';g.fillRect(-45,12,90,7)}
  sh('#ffd166',E(40,8,4.5,4));wheel(-26,26,11);wheel(26,26,11)}
 else if(id==='fire'){const c='#e84a3c';
  sh('#d5dbe2',R(-42,-36,58,7,2));stroke(()=>{for(let x=-36;x<14;x+=8){g.moveTo(x,-36);g.lineTo(x,-29)}},lw*.6);
  sh(c,R(-46,-28,64,48,6));sh('#f2f2f2',Cc(-22,-4,9));sh('#bfc6ce',Cc(-22,-4,4));
  sh(c,()=>{g.moveTo(18,20);g.lineTo(18,-18);g.lineTo(32,-18);g.quadraticCurveTo(46,-18,47,-2);g.lineTo(47,20);g.closePath()});
  sh(GL,()=>{g.moveTo(23,-12);g.lineTo(32,-12);g.quadraticCurveTo(40,-12,41,-3);g.lineTo(23,-3);g.closePath()});
  sh('#5aa9e6',R(24,-25,10,6,2));if(!line){g.fillStyle='#fff';g.fillRect(-45,8,91,4)}
  wheel(-28,23,10);wheel(30,23,10)}
 else if(id==='train'){
  sh('#eef1f4',Cc(30,-42,7));sh('#eef1f4',Cc(40,-50,9));
  sh('#555b66',R(22,-30,10,22,2));
  sh('#3c8d5a',R(-12,-10,56,30,9));sh('#ffd166',Cc(43,6,5));
  sh('#d94b4b',R(-46,-32,38,52,5));sh(GL,R(-38,-24,22,16,3));
  sh('#555b66',R(-46,18,92,7,2));wheel(-30,28,9);wheel(0,28,9);wheel(28,28,9)}
 else if(id==='plane'){const c='#5aa9e6';
  sh(c,tri([-44,-6],[-40,-32],[-26,-6]));
  sh('#eef4fb',()=>{g.moveTo(-44,-6);g.lineTo(30,-6);g.quadraticCurveTo(48,-4,48,4);g.quadraticCurveTo(46,12,30,12);g.lineTo(-40,12);g.quadraticCurveTo(-48,12,-46,4);g.closePath()});
  sh(GL,()=>{g.moveTo(33,-4);g.quadraticCurveTo(44,-3,45,2);g.lineTo(33,2);g.closePath()});
  [-24,-14,-4,6,16].forEach(x=>sh(c,Cc(x,2,2.8)));
  sh(c,P([[-8,6],[12,6],[-4,34],[-16,34]]));sh(c,P([[-40,4],[-30,4],[-40,16],[-46,16]]))}
 else if(id==='rocket'){
  sh('#ffb347',()=>{g.moveTo(-9,30);g.quadraticCurveTo(0,54,9,30);g.closePath()});
  sh('#e84a3c',P([[-13,8],[-28,32],[-11,30]]));sh('#e84a3c',P([[13,8],[28,32],[11,30]]));
  sh('#f2f4f7',()=>{g.moveTo(0,-48);g.quadraticCurveTo(22,-28,14,30);g.lineTo(-14,30);g.quadraticCurveTo(-22,-28,0,-48);g.closePath()});
  sh('#e84a3c',()=>{g.moveTo(0,-48);g.quadraticCurveTo(10,-40,13,-30);g.quadraticCurveTo(0,-26,-13,-30);g.quadraticCurveTo(-10,-40,0,-48);g.closePath()});
  sh('#5aa9e6',Cc(0,-4,9));if(!line){g.fillStyle='rgba(255,255,255,.7)';g.beginPath();g.arc(-3,-7,3,0,7);g.fill()}
  stroke(()=>{g.moveTo(-12,20);g.lineTo(12,20)},lw*.7)}
 else if(id==='ship'){
  sh('#3b82f6',R(-4,-36,12,22,2));if(!line){g.fillStyle='#fff';g.fillRect(-3,-30,10,4)}
  sh('#ffffff',R(-26,-16,44,22,4));[-18,-6,6].forEach(x=>sh(GL,Cc(x,-5,4)));
  sh('#e84a3c',P([[-46,6],[46,6],[34,28],[-34,28]]));if(!line){g.fillStyle='#fff';g.fillRect(-42,11,84,4)}
  stroke(()=>{g.moveTo(-48,36);for(let x=-48;x<=48;x+=12){g.quadraticCurveTo(x+3,31,x+6,36);g.quadraticCurveTo(x+9,41,x+12,36)}},lw*.8)}
 else if(id==='excavator'){const c='#ffc83d';
  thick(()=>{g.moveTo(6,2);g.lineTo(26,-34);g.lineTo(42,-10)},c,9);
  sh('#4b4f57',()=>{g.moveTo(36,-14);g.lineTo(49,-14);g.lineTo(47,4);g.quadraticCurveTo(39,5,36,-4);g.closePath()});
  sh('#4b4f57',R(-42,18,64,18,9));[-31,-18,-5,9].forEach(x=>sh('#9aa1aa',Cc(x,27,5)));
  sh(c,R(-38,-2,52,22,4));sh(c,R(-32,-30,26,30,4));sh(GL,R(-28,-26,18,16,2))}
 else if(id==='dump'){const c='#ffc83d';
  sh('#a47148',()=>{g.moveTo(-42,-22);g.quadraticCurveTo(-30,-38,-18,-26);g.quadraticCurveTo(-8,-40,4,-22);g.closePath()});
  sh('#f39c32',P([[-46,-22],[8,-22],[8,12],[-40,12]]));stroke(()=>{g.moveTo(-36,-12);g.lineTo(0,-12);g.moveTo(-34,0);g.lineTo(0,0)},lw*.6);
  sh(c,()=>{g.moveTo(12,12);g.lineTo(12,-16);g.lineTo(30,-16);g.quadraticCurveTo(45,-16,47,0);g.lineTo(47,12);g.closePath()});
  sh(GL,()=>{g.moveTo(17,-10);g.lineTo(30,-10);g.quadraticCurveTo(39,-10,40,-1);g.lineTo(17,-1);g.closePath()});
  sh('#4b4f57',R(-44,12,91,8,2));wheel(-32,24,10);wheel(-10,24,10);wheel(32,24,10)}
 else if(id==='mixer'){const c='#ffc83d';
  sh('#9aa1aa',P([[-34,10],[-30,-6],[-24,10]]));sh('#9aa1aa',P([[0,10],[4,-6],[8,10]]));
  sh('#eef1f4',E(-16,-8,30,18,-.18));
  sh('#f39c32',P([[-30,-20],[-22,-24],[-10,8],[-18,10]]));sh('#f39c32',P([[-8,-24],[0,-25],[8,2],[0,5]]));
  sh(c,()=>{g.moveTo(16,12);g.lineTo(16,-16);g.lineTo(31,-16);g.quadraticCurveTo(45,-16,47,0);g.lineTo(47,12);g.closePath()});
  sh(GL,()=>{g.moveTo(21,-10);g.lineTo(31,-10);g.quadraticCurveTo(39,-10,40,-1);g.lineTo(21,-1);g.closePath()});
  sh('#4b4f57',R(-44,12,91,8,2));wheel(-30,24,10);wheel(-8,24,10);wheel(32,24,10)}
 else if(id==='forklift'){const c='#ffc83d';
  sh('#4b4f57',R(14,-42,6,64,1));sh('#4b4f57',R(18,16,28,4,1));
  sh('#c98b5a',R(22,-8,22,24,2));stroke(()=>{g.moveTo(33,-8);g.lineTo(33,16)},lw*.6);
  stroke(()=>{g.moveTo(-28,-2);g.lineTo(-28,-32);g.moveTo(-2,-2);g.lineTo(-2,-32)},lw*1.4);sh('#4b4f57',R(-32,-36,34,5,2));
  sh(c,R(-38,-4,50,26,5));sh('#4b4f57',R(-38,-4,10,26,3));
  wheel(-24,24,10);wheel(4,24,9)}
 else if(id==='crane'){const c='#ffc83d';
  thick(()=>{g.moveTo(-18,-2);g.lineTo(38,-46)},'#f39c32',8);
  stroke(()=>{g.moveTo(38,-46);g.lineTo(38,-16)},lw*.8);stroke(()=>{g.moveTo(38,-16);g.lineTo(38,-10);g.arc(34,-10,4,0,Math.PI*.9)},lw*1.2);
  sh(c,R(-46,-2,74,22,4));sh(c,R(-30,-16,20,16,3));sh(GL,R(-27,-13,14,10,2));
  sh(c,()=>{g.moveTo(28,20);g.lineTo(28,-8);g.lineTo(38,-8);g.quadraticCurveTo(47,-8,48,4);g.lineTo(48,20);g.closePath()});
  sh(GL,P([[31,-4],[39,-4],[44,4],[31,4]]));wheel(-34,24,9);wheel(-12,24,9);wheel(30,24,9)}
 else if(id==='dozer'){const c='#ffc83d';
  stroke(()=>{g.moveTo(8,6);g.lineTo(32,20)},lw*2.4);
  sh('#c7ccd3',()=>{g.moveTo(30,-12);g.quadraticCurveTo(42,6,32,34);g.lineTo(42,34);g.quadraticCurveTo(50,6,40,-12);g.closePath()});
  sh('#4b4f57',R(-40,16,62,20,10));[-29,-16,-3,10].forEach(x=>sh('#9aa1aa',Cc(x,26,5)));
  sh(c,R(-36,-6,46,24,4));sh('#4b4f57',R(0,-26,4,20,1));sh(c,R(-32,-32,26,28,3));sh(GL,R(-28,-28,18,14,2))}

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
 else if(kind==='banana'){g.moveTo(-9,-6);g.quadraticCurveTo(-6,10,10,7);g.quadraticCurveTo(-2,4,-5,-7);g.closePath();fin('#f7d24a')}
 else if(kind==='cone'){g.moveTo(-6,8);g.lineTo(-2,-9);g.lineTo(2,-9);g.lineTo(6,8);g.closePath();fin('#f39c32');g.beginPath();g.rect(-9,8,18,3);fin('#f39c32')}
 else if(kind==='snow'){g.restore();g.save();g.translate(cx,cy);g.scale(k,k);g.lineCap='round';g.strokeStyle=line?O:col;g.lineWidth=line?lw:2.4;g.beginPath();for(let i=0;i<3;i++){const a=i*Math.PI/3;g.moveTo(Math.cos(a)*9,Math.sin(a)*9);g.lineTo(-Math.cos(a)*9,-Math.sin(a)*9)}g.stroke()}
 else if(kind==='sun'){for(let i=0;i<8;i++){const a=i*Math.PI/4;g.moveTo(Math.cos(a)*8,Math.sin(a)*8);g.lineTo(Math.cos(a)*10.5,Math.sin(a)*10.5)}g.lineWidth=lw||1.2;g.strokeStyle=line?O:col;g.stroke();g.beginPath();g.arc(0,0,6,0,7);fin()}
 g.restore();
}
window.WSCHAR={LIST,draw,motif,get:id=>LIST.find(c=>c.id===id)||LIST[0]};
})();
