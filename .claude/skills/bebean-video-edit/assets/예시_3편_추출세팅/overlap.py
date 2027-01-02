# 카드·줄·자막 칸 겹침과 자막 규칙을 숫자로
import sys,numpy as np
sys.path[:0]=['작업/05_확대','작업/06_진행순서']
import zooms as z,order
from burn import C,strip
from PIL import Image
S='/tmp/claude-0/s/702362075120/scratchpad/trk/';b=max(Image.open(f'{S}{round((a+b)/2*30):05d}.png').getbbox()[3] for _,a,b in z.G)+76
t=min(Image.open(f'{S}{f:05d}.png').getbbox()[1] for _,a,e in z.G for f in range(round(a*30)+15,round(e*30)-15,45))+76
print('카드 위끝',t,'진행순서 줄 아래끝',order.BY+order.BH,'| 카드 아래끝',b,'자막 위끝',944,'| 자막 가장 넓은 칸',max(strip(s).getbbox()[2]-strip(s).getbbox()[0] for *_,s in C))
ln=lambda s:sum(.5 if ord(c)<128 else 1 for c in s)
print(len(C),'줄 | 22자 초과',sum(ln(s)>22 for *_,s in C),'| 16자 초과',sum(ln(s)>16 for *_,s in C),'| 초당 12자 초과',sum(ln(s)/((e-a)/30)>12.01 for a,e,s in C),'| 0.83초 미만',sum(e-a<25 for a,e,_ in C),'| 간격 2프레임 미만',sum(q[0]-p[1]<2 for p,q in zip(C,C[1:])),'| 줄 끝 부호',sum(s[-1] in '.,' for *_,s in C),'| 1초 안쪽 깜빡임',sum(2<q[0]-p[1]<30 for p,q in zip(C,C[1:])))
