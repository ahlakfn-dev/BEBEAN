// node shot.js 장면 출력폴더 시각...        (한 장씩)
// node shot.js 장면 출력폴더 range 시작 끝   (30fps 전체)
const{chromium}=require('playwright'),fs=require('fs');(async()=>{const[s,o,...r]=process.argv.slice(2);const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.log('ERR',e.message);process.exit(1)});await p.goto('file://'+__dirname+'/page.html');await p.evaluate(()=>Promise.all([document.fonts.load('700 30px Pretendard'),document.fonts.load('800 30px Pretendard')]));
await p.evaluate(k=>{window.SMALL=k},{imp:.92,vary:.92,dose:.72}[s]||0);let T=r.map(Number),range=r[0]=='range';if(range){const n=Math.round((r[2]-r[1])*30);T=[...Array(n)].map((_,i)=>+r[1]+i/30)}fs.mkdirSync(o,{recursive:true});
for(let i=0;i<T.length;i+=20){const d=await p.evaluate(([s,q])=>q.map(t=>{SC[s].f(t);return cv.toDataURL('image/png').slice(22)}),[s,T.slice(i,i+20)]);d.forEach((x,j)=>fs.writeFileSync(`${o}/${range?String(i+j).padStart(5,'0'):s+'_'+T[i+j]}.png`,Buffer.from(x,'base64')))}
await b.close()})()
