// 5편: 저울 옆모습. 숫자는 그리지 않고 engine.py가 촬영 화면의 저울 표시창을 펴서 몸통(97,640,430x91) 위에 얹는다
function side5(){rr(126,-130,70,34,8);fs(C.steel2);rr(180,-142,194,56,26);fs(C.cream);poly([[-132,-150],[132,-150],[118,0],[-118,0]],C.steel);g.fillStyle='rgba(255,255,255,.6)';g.fillRect(-98,-124,20,100);rr(-150,-170,300,28,10);fs(C.steel2)}
SC.scale5={a:510,b:545,f:t=>{const G=674,Y=558;
 const pr=Math.max(S(t,516.8,517)*(1-S(t,517.15,517.35)),S(t,518.8,519.1)*(1-S(t,519.8,520.1))),fin=S(t,516,516.7)*(1-S(t,520.2,520.8)),cl5=S(t,521.3,522.1)*(1-S(t,528.5,529.2)),ti=S(t,533.4,534.5)*(1-S(t,539.5,540.6));
 g.save();g.translate(0,G);g.scale(1.17,1.17);g.translate(0,-G);
 if(cl5>0){const x=440+(1-cl5)*520;for(let i=0;i<3;i++){rr(x+i*7,G-30-i*27,190-i*16,28,12);fs(['#5B4334','#6E5242','#7F6150'][i])}}
 rr(-14,Y,460,22,8);fs('#3a3f45');rr(0,Y+20,432,G-Y-20,10);fs('#121416');
 g.save();g.translate(mix(195,440,ti),Y-3-26*Math.sin(Math.PI*ti));g.rotate(.563*ti);g.translate(-20*ti,0);side5();g.restore();
 if(fin>0){const x=462+(1-fin)*520-18*pr;rr(x+120,Y+6,230,104,42);fs('#F2C9A5');rr(x,Y+34,190,44,22);fs('#F2C9A5');g.fillStyle='#F2C9A5';g.fillRect(x+124,Y+38,60,36);if(pr>.05){g.save();g.globalAlpha*=pr;arrow(x+150,Y-30,x+30,Y-30,C.yel,20);g.restore()}}
 g.restore()}};
