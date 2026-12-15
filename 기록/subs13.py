import json,sys,os
sys.path.insert(0,'작업/완성v13'); from tmap import tmap
FPS=30000/1001
S=json.load(open('작업/자막v12/자막_v12.json')); O=[]
DROP={'전 이 가방에','추출에 필요한 장비들을','넣고 다닙니다'}
for a,b,c in S:
    if c in DROP: continue
    if c=='이 카페는 맛있는데요?': c='디카페인은 맛있는데요?'
    na=round(tmap(a/FPS)*FPS); O.append([na,na+(b-a),c])
FIX=json.load(open('작업/완성v13/끝자막.json')) if os.path.exists('작업/완성v13/끝자막.json') else {}
for x in O:
    if x[2] in FIX: x[0],x[1]=[round(v*FPS) for v in FIX[x[2]]]
for x,y in zip(O,O[1:]):
    if x[1]>y[0]-2: x[1]=y[0]-2
bad=[x for x in O if x[1]-x[0]<20]; print('자막',len(O),'20프레임 미만',bad,'최소 틈',min(y[0]-x[1] for x,y in zip(O,O[1:])))
for x in O[-5:]: print(round(x[0]/FPS,2),round(x[1]/FPS,2),x[2])
os.makedirs('작업/자막v13',exist_ok=True); json.dump(O,open('작업/자막v13/자막_v13.json','w'),ensure_ascii=False)
def tc(f):
    t=f/FPS; return '%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,round(t%1*1000)%1000)
open('작업/자막v13/자막_v13.srt','w').write(''.join(f'{i+1}\n{tc(x[0])} --> {tc(x[1])}\n{x[2]}\n\n' for i,x in enumerate(O)))
