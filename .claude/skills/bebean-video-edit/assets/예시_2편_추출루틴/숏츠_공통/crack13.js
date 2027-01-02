// 아래쪽 그림판 1080x1020 (화면 y 900~1920). 유튜브 버튼에 가리지 않게 중요한 그림은 y 90~740, x 60~930 안에 둔다
// t는 가로 완성본의 시각(초)
function at(L,t){for(let i=L.length-1;i>=0;i--)if(t>=L[i][0]){const a=L[i],b=L[Math.max(0,i-1)],k=S(t,a[0],a[0]+.5);return [1,2,3].map(j=>mix(b[j],a[j],k))}return L[0].slice(1)}
// [시각, 볼 곳 x, 볼 곳 y, 배율]  화면 가운데(495,420)에 그곳이 온다
const CAM=[[0,495,470,1.28],[1250.9,495,420,1],[1256.5,430,430,1.9],[1259.6,495,420,1],[1267.5,495,440,1.3],[1277.1,500,544,1.45]];
function pane(t){g.clearRect(0,0,1080,1020);g.fillStyle=C.blue;g.fillRect(0,0,1080,1020);
 const X=495,Y=325,w=420,d=185,B=Y+d,H=132,hit=1246.15,imp=t>hit?Math.exp(-(t-hit)*4)*Math.sin((t-hit)*50):0,ap=S(t,1245.5,hit),cr=S(t,1247.1,1248.7),wt=S(t,1250.8,1251.4),run=P(t,1251.6,1253.4),ov=S(t,1260.6,1266),out=P(t,1254.2,1255),fi=P(t,1255,1279),pl=S(t,1273.4,1275);
 const [cx,cy,k]=at(CAM,t);g.save();g.translate(495,420);g.scale(k,k);g.translate(-cx,-cy);
 // 받침대
 rr(-900,742,2800,600,0);fs('#2b2f33',7);for(let i=0;i<24;i++){g.fillStyle='#14171a';rr(-420+i*78,764,52,16,8);g.fill()}
 const dy=wt>0?0:58*(1-ap);head(X,Y-(wt>0?82:24)+imp*7,440);if(wt>0)rain(X,Y-82,330,86,t,C.cold,9);
 g.save();g.translate(imp*12,dy+imp*5);
 const p1=jag(X-70,B-H,B+3,3,5),p2=[[p1[2][0],p1[2][1]],[X-128,B-70],[X-122,B-42],[X-152,B-16]],p3=[[p1[3][0],p1[3][1]],[X-20,B-62],[X+10,B-30],[X+44,B-20]];
 filter(X,Y,w,d,(L,R)=>{if(wt>0){g.fillStyle=C.cold;g.fillRect(L,B-H-38*wt,w,d)}
  bed(L,R,B,q=>H,{n:620,tone:i=>{const q=Math.abs(rnd(i)*w-(w/2-70)),b=rnd(i*3)<.5?C.cofL:'#7a4826';if(q<42)return ov>0?col(rnd(i*3)<.5?C.cofL:C.cofD,'#120702',ov):b;return pl>0?col(rnd(i*3)<.5?C.cofL:C.cof,'#D9B07A',pl*.75):b},body:'#7a4a2a'});
  if(cr>0&&wt<1)for(const p of[p1,p2,p3]){const q=part(p,p==p1?cr:S(cr,.4,1));g.beginPath();q.forEach((v,i)=>i?g.lineTo(...v):g.moveTo(...v));g.lineJoin='round';g.lineWidth=17;g.strokeStyle=C.ink;g.stroke();g.lineWidth=7;g.strokeStyle=C.cream;g.stroke()}
  if(run>0)flow(part(p1,run),17,C.cold,t)});g.restore();
 if(t>hit&&t<hit+.7){const k=1-P(t,hit,hit+.7);for(const s of[-1,1]){g.save();g.globalAlpha*=k;g.translate(X+s*278,Y-10);const q=[];for(let i=0;i<16;i++){const r=i%2?18:46;q.push([r*Math.cos(i*.3927),r*Math.sin(i*.3927)])}poly(q,C.yel,5);g.restore()}}
 if(out>0){const pale=S(t,1262,1277);flow([[X,B+96],[X,mix(B+96,738-62*fi,out)]],13,col('#7A4320','#E2B06A',pale),t);cup(X,B+136,62*fi,col('#5A3218','#D9A860',pale))}
 g.restore();
 // 글자표는 확대와 상관없이 제자리
 const on=(a,b=9e9)=>O(t,a,a+.3)*(1-P(t,b-.15,b));
 tag(495,668,'커피 퍽 = 눌러 담은 원두',{al:'c',sz:42,k:on(1244.5,1247)});
 tag(495,664,'크랙',{al:'c',sz:50,c:C.yel,k:on(1247.3,1250.7)});
 tag(60,640,'틈으로만 흐름',{sz:42,c:C.yel,k:on(1251.7,1259.2)});
 tag(60,640,'나머지는 덜 추출',{sz:38,k:on(1259.5,1265.2)});
 tag(70,636,'채널링',{sz:54,c:C.yel,k:on(1265.4,1269.8)});
 const k1=on(1270,1277),k2=on(1273.6,1277);
 if(k1>0){lead(250,636,404,440,k1);tag(70,630,'너무 많이 추출',{sz:38,c:C.yel,k:k1})}
 if(t>1271.5)tag(70,702,'쓴맛',{sz:42,k:on(1271.5,1277)});
 if(k2>0){lead(810,636,650,440,k2);tag(925,630,'덜 추출',{al:'r',sz:38,c:C.yel,k:k2})}
 if(t>1275.2)tag(925,702,'연한 맛',{al:'r',sz:42,k:on(1275.2,1277)});
 tag(70,456,'연한 맛',{sz:50,k:on(1278.9)});tag(925,456,'쓴맛',{al:'r',sz:50,k:on(1279.5)});
}
