# 크게 확대할 곳: 시작 끝 | x y 배율 | 무엇   (x,y는 화면 속 물건 자리 0~1, 따라다니지 않음, 카드·자막·진행순서는 확대 안 함)
T='''
7.2 9.6 | .345 .56 2.0 | 머신의 23초 숫자
30.9 33.0 | .60 .45 1.8 | 저울에 올리고 영점
34.9 38.3 | .49 .40 1.8 | 원두 받기
39.4 42.6 | .46 .57 2.0 | 저울 숫자 19g
44.6 46.5 | .62 .58 1.7 | 레벨링·탬핑
53.27 54.95 | .42 .38 2.0 | 저울 영점
57.6 59.7 | .245 .42 2.2 | 추출 시간 숫자
60.2 64.0 | .42 .74 2.2 | 저울의 추출량 숫자
86.2 89.6 | .35 .40 2.2 | 추출 시간 42초
95.7 97.77 | .43 .38 1.7 | 그라인더 눈금 7.4
130.33 134.5 | .50 .30 1.7 | 그라인더 눈금
261.6 266.0 | .46 .55 1.4 | 원두 봉투
314.0 316.7 | .54 .45 1.8 | 바스켓 끼우기
331.8 335.5 | .49 .55 1.8 | 숫자 없는 바스켓
340.2 342.7 | .48 .47 1.9 | 저울 영점
376.73 380.0 | .53 .66 1.9 | 저울에 올린 원두
383.6 385.9 | .70 .57 1.7 | 탬핑
400.63 402.6 | .30 .32 2.0 | 프리 버튼
435.0 437.4 | .25 .38 2.2 | 추출 시간 숫자
438.0 441.27 | .38 .77 2.2 | 저울의 추출량 숫자
501.4 504.5 | .53 .60 2.0 | 물 180g
525.07 526.6 | .33 .50 1.4 | 원두 봉투
537.47 540.6 | .18 .55 1.6 | 진한 커피와 에스프레소
562.6 565.8 | .47 .55 1.5 | 커피 잔
569.8 572.6 | .46 .58 1.5 | 커피 잔
581.47 584.6 | .43 .60 1.5 | 커피 잔
610.0 613.6 | .50 .30 1.6 | 그라인더 눈금
692.67 695.6 | .50 .22 1.7 | 그라인더 눈금 8.4
776.9 779.9 | .53 .72 1.7 | 가루 빼서 버리기
788.6 792.0 | .57 .64 1.9 | 저울 숫자 20.3g
796.17 798.9 | .52 .36 1.9 | 프리 버튼
816.8 819.73 | .24 .53 2.2 | 추출 시간 23초
840.9 843.53 | .57 .48 2.0 | 크레마 색
873.4 877.0 | .28 .70 1.5 | 커피 잔
898.0 900.3 | .42 .50 1.7 | 그라인더
902.0 904.6 | .34 .63 1.9 | 머신 버튼
957.9 963.8 | .47 .34 2.0 | 그라인더 작동 시간 숫자
986.37 988.87 | .50 .38 2.0 | 6.3초로 맞추기
995.33 999.07 | .49 .66 1.7 | 원두 받기
1047.6 1051.0 | .28 .33 1.9 | 1번 버튼 누르기
1061.2 1071.9 | .44 .70 2.0 | 저울 숫자가 40g까지
1106.7 1108.3 | .40 .70 2.0 | 저울 숫자 20g
1114.83 1116.5 | .43 .70 1.7 | 레벨링
1127.3 1128.9 | .42 .53 1.9 | 1번 버튼 누르기
1152.1 1153.5 | .25 .33 2.2 | 추출 시간 23초
'''
import json
R='/home/user/BEBEAN/';FPS=30;NF=36259;FULL=(0.,0.,1.)
CUT=[0];[CUT.append(CUT[-1]+round((b-a)*30)) for _,a,b in json.load(open(R+'작업/02_컷/cuts_확정_v1.json'))]
G=[(l.split()[0],float(l.split()[1]),float(l.split()[2])) for l in open(R+'작업/03_그래픽/시간표.txt') if l.strip()]
Z=[]
for no,l in enumerate(T.strip().split('\n'),1):
    p,q,r=[x.strip() for x in l.split('|')];a,b=map(float,p.split());k=dict(no=no,a=a,b=b,K=tuple(map(float,q.split())),name=r,E=13)
    for s in'ab':
        f=round(k[s]*FPS);c=min(CUT,key=lambda c:abs(c-f));k['hard'+s]=abs(c-f)<=13;k['f'+s]=c if k['hard'+s] else f
    Z.append(k)
ez=lambda x:0 if x<=0 else 1 if x>=1 else x*x*(3-2*x)
mix=lambda p,q,k:tuple(x+(y-x)*k for x,y in zip(p,q))
def win(x,y,z):
    w=1/z;return min(max(x-.5*w,0),1-w),min(max(y-.47*w,0),1-w),w
def build():
    W={}
    for z in Z:
        w=win(*z['K'])
        for f in range(z['fa'],z['fb']):
            c=w
            if not z['harda']:c=mix(FULL,c,ez((f-z['fa']+1)/z['E']))
            if not z['hardb']:c=mix(FULL,c,ez((z['fb']-f)/z['E']))
            W[f]=c
    return W
if __name__=='__main__':
    W=build();print(len(Z),'곳',round(len(W)/30),'초')
    print('확대 안에 컷',[(z['no'],round(c/30,2)) for z in Z for c in CUT if z['fa']<c<z['fb']])
    print('카드와 겹침',[(z['no'],n) for z in Z for n,a,b in G if a*30<z['fb'] and b*30>z['fa']])
    import sys;sys.path.insert(0,R+'작업/06_진행순서')
    try:
        from order import SEC;T2=[(a/30,b/30) for a,b,_ in SEC]
        print('제목과 카드·확대 겹침',[(t,z['no']) for a,b,t in SEC for z in Z if a<z['fb'] and b>z['fa']],[(t,n) for a,b,t in SEC for n,x,y in G if a<y*30 and b>x*30])
    except ImportError:T2=[]
    L=sorted([(a,b) for _,a,b in G]+[(z['fa']/30,z['fb']/30) for z in Z]+T2);e=0
    for a,b in L+[(NF/30,NF/30)]:
        if a-e>12:print('자막만 %.1f초 (%.1f~%.1f)'%(a-e,e,a),'15초 넘음' if a-e>15 else '')
        e=max(e,b)
