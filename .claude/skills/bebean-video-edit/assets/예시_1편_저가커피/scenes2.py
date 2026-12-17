# 2:00 이후 그래픽 (그래픽표 11~42번 줄). overlay_full.py 안에서 exec로 불러온다.
P4="아케인아르카(26.4)__DSC02512.JPG";P5="다니당 파주(26.10)__DSC04376.JPG";P7="백담원(26.8)__DSC03477.JPG";P8="밀몽(26.11)__DSC04763.JPG"
P9="다니당 파주(26.10)__DSC04379.JPG";P10="다니당 파주(26.10)__DSC04383.JPG";P11="다니당 파주(26.10)__DSC04374.JPG";P12="다니당 파주(26.10)__DSC04388.JPG";P16="밀몽(26.11)__DSC04603.JPG"
for k,fn in {"m9":P9,"m10":P10,"m12":P12,"m11":P11,"d4":P4,"d5":P5,"d16":P16,"d7":P7}.items(): IMG[k]=cover(fn,340,300)
for k,fn in {"t1":P1,"t2":P2,"t14":P14,"t6":P6}.items(): IMG[k]=cover(fn,96,96)
for k,fn in {"q2":P2,"q8":P8,"q6":P6}.items(): IMG[k]=cover(fn,190,170)
IMG["b1"]=cover(P1,420,460); IMG["b2"]=cover(P2,420,460); IMG["big1"]=cover(P1,520,620)
MID=(150,150,147,255); DARK=(70,70,68,255)
def src(c,t,t0,txt): c.pop(t0,t,(1860,880),txt,font("Medium",24),GRAY,"rs")
def row(c,t,y,t0,lab,t1,val,big=False,x0=380,x1=1540):
    c.pop(t0,t,(x0,y),lab,font("SemiBold",40),DARK)
    c.pop(t1,t,(x1,y-(14 if big else 0)),val,font("ExtraBold" if big else "Bold",68 if big else 46),INK,"ra")
def hline(c,t,t0,y,x0=380,x1=1540):
    if t>=t0: e=ease(t0,t,0.35); c.rect((x0,y,x0+int((x1-x0)*e),y+4),INK)
def seq(c,t,y,parts,f):
    ws=[c.d.textlength(p,font=f) for p,_ in parts]; x=W/2-sum(ws)/2
    for (p,t0),w in zip(parts,ws): c.pop(t0,t,(int(x),y),p,f,anchor="lm"); x+=w
def cards(c,t,items,y=250):
    n=len(items); x0=(W-(n*340+(n-1)*50))//2
    for i,(k,nm,v,t0) in enumerate(items):
        x=x0+i*390
        if t<t0: continue
        c.paste(IMG[k],(x,y),t0,t)
        c.pop(t0,t,(x+170,y+326),nm,font("SemiBold",32),DARK,"ma")
        if v: c.pop(t0+0.1,t,(x+170,y+374),v,font("ExtraBold",56),INK,"ma")
def wf(c,t,items,cw=150,gap=55):
    base=800; sc=520/1144; n=len(items); x0=(W-(n*cw+(n-1)*gap))//2; run=0
    c.rect((x0-30,base,x0+n*(cw+gap)-gap+30,base+3),LG)
    for i,(nm,v,t0,lab) in enumerate(items):
        x=x0+i*(cw+gap); big=i==n-1
        if t<t0: continue
        e=ease(t0,t,0.4)
        if i==0 or big:
            top=base-v*sc; c.rect((x,min(base-1,base-(v*sc)*e),x+cw,base),INK); run=v if i==0 else run
        else:
            top=base-run*sc; c.rect((x,top,x+cw,max(top+1,top+v*sc*e)),(189,189,186,255)); run-=v
        c.pop(t0,t,(x+cw//2,(top if v>0 else base)-(30 if big else 24)),lab,font("ExtraBold",64 if big else 38),anchor="ms")
        c.text((x+cw//2,base+22),nm,font("SemiBold",28),INK if big else (90,90,88,255),e,"ma")
        if big: c.rect((x-6,base+64,x+cw+6,base+70),INK)

def s12(c,t):
    title(c,t,135.3,"메뉴 하나당 재료비")
    cards(c,t,[("c1","아메리카노","800원",135.3),("c2","라떼·스무디 등","1,170원",138.67),("c3","디저트","1,500원",141.27),("c4","케이크","3,400원",143.09)],y=220)
    c.pop(146.68,t,(W//2,730),"× 한 달 판매량을 모두 더하면",font("Medium",40),GRAY,"ma")
    c.pop(148.88,t,(W//2,790),"월 재료비 약 495만 원",font("ExtraBold",76),INK,"ma")
def s13(c,t):
    title(c,t,150.8,"실제 매출 1,040만 원 중 재료비")
    x0,L,y=360,1200,400
    if t>=150.87:
        e=ease(150.87,t,0.4); c.rect((x0,y,x0+int(L*e),y+130),(225,224,220,255),8)
        c.pop(150.87,t,(x0+L,y+160),"1,040만 원",font("Bold",44),DARK,"ra")
    if t>=152.27:
        e=ease(152.27,t,0.6); c.rect((x0,y,x0+int(L*495/1040*e),y+130),INK,8)
        c.pop(152.27,t,(x0,y+160),"재료비 495만 원",font("ExtraBold",56))
    c.pop(153.41,t,(W//2,700),"매출의 약 48%",font("ExtraBold",96),anchor="mm")
def s14(c,t):
    title(c,t,155.31,"세 번째로 빠지는 돈 · 카드 수수료")
    c.pop(158.58,t,(W//2,270),"연매출 3억 원 이하 매장의 신용카드 수수료",font("Medium",40),GRAY,"ma")
    c.pop(160.98,t,(W//2,325),"0.4%",font("ExtraBold",96),anchor="ma")
    row(c,t,500,162.52,"카드 수수료 (1,144만 원 × 0.4%)",164.02,"약 4만 6천 원")
    row(c,t,590,166.25,"잘못 뽑아서 버리는 잔",168.67,"약 1만 5천 원")
    hline(c,t,170.29,670); row(c,t,700,170.29,"합계",170.29,"약 6만 원",True)
    src(c,t,160.98,"출처: 금융위원회 2026년 상반기 카드 우대수수료율")
def s15(c,t):
    title(c,t,172.3,"매출에서 부가세·재료비·수수료를 빼면")
    wf(c,t,[("매출",1144,173.0,"1,144만"),("부가세",104,176.52,"−104만"),("재료비",495,177.56,"−495만"),("수수료 등",6,178.14,"−6만"),("남은 돈",539,178.94,"539만")],cw=180,gap=90)
MEN=[("t1","아메리카노",156,184.97),("t2","라떼·스무디 등",207,187.72),("t14","디저트",94,189.31),("t6","케이크",82,191.13)]
def s16(c,t):
    if t<192.48:
        title(c,t,181.15,"남은 539만 원, 어느 메뉴가 벌어 왔나")
        for k,(im,nm,v,t0) in enumerate(MEN):
            y=270+k*140; tl=182.0+k*0.4
            if t<tl: continue
            c.paste(IMG[im],(300,y),tl,t); c.pop(tl,t,(420,y+48),nm,font("SemiBold",38),DARK,"lm")
            if t<t0: continue
            pass
            e=ease(t0,t,0.5); bw=int(800*v/207*e); c.rect((760,y+18,760+max(1,bw),y+78),INK)
            c.pop(t0+0.2,t,(760+int(800*v/207)+24,y+48),f"{v}만 원",font("ExtraBold",46),INK,"lm")
    else:
        title(c,t,192.48,"한 잔에 버는 돈")
        for x,im,nm,v,t0 in ((450,"b1","아메리카노","약 1,000원",192.48),(1050,"b2","라떼·스무디 등","약 2,000원",195.03)):
            if t<t0: continue
            c.paste(IMG[im],(x,230),t0,t); c.pop(t0,t,(x+210,720),nm,font("SemiBold",36),DARK,"ma"); c.pop(t0+0.1,t,(x+210,772),v,font("ExtraBold",64),INK,"ma")
def donut(c,t,cx,cy,t0,frac,lab,num):
    r=190
    c.d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(225,224,220,255),width=56)
    if t>=t0:
        e=ease(t0,t,0.7); c.d.arc((cx-r,cy-r,cx+r,cy+r),-90,-90+360*frac*e,fill=INK,width=56)
        c.pop(t0,t,(cx,cy),num,font("ExtraBold",88),anchor="mm")
    c.pop(t0-0.6,t,(cx,cy+r+40),lab,font("Bold",42),anchor="ma")
def s17(c,t):
    title(c,t,197.46,"아메리카노가 차지하는 몫")
    donut(c,t,640,470,200.58,0.40,"팔린 개수","40%"); donut(c,t,1280,470,202.36,0.29,"벌어 온 돈","29%")
    c.pop(206.66,t,(W//2,800),"많이 팔리는 메뉴 ≠ 많이 남는 메뉴",font("Bold",46),anchor="ma")
def s19(c,t):
    title(c,t,219.35,"네 번째로 빠지는 돈 · 고정비")
    c.pop(222.14,t,(W//2,225),"한 잔도 안 팔아도 나가는 돈",font("Medium",40),GRAY,"ma")
    row(c,t,360,226.53,"임대료·관리비",227.37,"150만 원")
    row(c,t,470,228.57,"인터넷·수도·전기·포스기 등",231.25,"40만 원")
    row(c,t,580,232.79,"수리비·세무 기장료·보험료 등",236.4,"20만 원")
    if 220.73<=t<226.4: c.pop(220.73,t,(W//2,520),"한 달 530만 원",font("ExtraBold",110),anchor="mm")
def s20(c,t):
    title(c,t,237.78,"인건비 · 직원 1명")
    row(c,t,290,238.84,"일하는 시간",241.41,"하루 6시간 × 26일 = 156시간")
    row(c,t,380,243.87,"2027년 최저시급",245.11,"10,700원")
    row(c,t,470,246.37,"주휴수당까지 넣으면",248.03,"시간당 12,840원")
    row(c,t,560,249.86,"월급 (156시간 × 12,840원)",249.86,"약 200만 원")
    row(c,t,650,251.29,"4대 보험·퇴직금 적립",254.69,"약 40만 원")
    hline(c,t,255.97,730); row(c,t,760,255.97,"인건비",255.97,"240만 원",True)
    src(c,t,243.87,"출처: 최저임금위원회 2027년 적용 최저임금")
def s22(c,t):
    title(c,t,262.14,"감가상각비")
    c.pop(263.94,t,(W//2,225),"가게를 열 때 한 번에 쓴 돈",font("Medium",40),GRAY,"ma")
    cards(c,t,[("m9","커피 머신","",268.03),("m10","그라인더","",269.59),("m12","인테리어","",270.15),("m11","쇼케이스","",271.96)],y=300)
    c.pop(275.85,t,(W//2,700),"모두 합쳐 약 4,800만 원 (가정)",font("ExtraBold",72),anchor="ma")
def s25(c,t):
    title(c,t,286.8,"머신·인테리어의 가치")
    x0,x1,y0,y1=420,1500,280,640
    c.rect((x0,y1,x1,y1+3),LG); c.rect((x0,y0,x0+3,y1),LG)
    for i in range(6): c.text((x0+(x1-x0)*i//5,y1+18),"처음" if i==0 else f"{i}년",font("Medium",30),GRAY,1,"ma")
    c.text((x0-20,y0),"4,800만",font("SemiBold",30),DARK,1,"ra")
    if t>=286.8:
        e=max(0,min(1,(t-286.8)/4.4)); xe=x0+(x1-x0)*e; ye=y0+(y1-y0)*e
        c.d.line((x0,y0,xe,ye),fill=INK,width=10); c.d.ellipse((xe-14,ye-14,xe+14,ye+14),fill=INK)
    c.pop(291.77,t,(x1,y1-70),"5년 뒤 0원",font("ExtraBold",52),INK,"rs")
    c.pop(296.0,t,(x1,y1-150),"→ 다시 인테리어해야 할 수도",font("Bold",44),DARK,"rs")
    seq(c,t,790,[("4,800만 원 ",300.45),("÷ 60개월 ",301.99),("= 매달 80만 원",303.91)],font("ExtraBold",64))
def s28(c,t):
    title(c,t,324.11,"다섯 번째로 빠지는 돈 · 소득세")
    if 326.31<=t<330.38: c.pop(326.31,t,(W//2,520),"소득세 0원?",font("ExtraBold",110),anchor="mm")
    seq(c,t,380,[("남은 돈 539만 원 ",330.38),("− 고정비 530만 원 ",331.61),("= 9만 원",332.99)],font("Bold",60))
    c.pop(332.05,t,(W//2,470),"고정비 530만 = 임대료 등 150 + 공과금 40 + 기타 20 + 인건비 240 + 감가상각비 80",font("Medium",30),GRAY,"ma")
    c.pop(334.71,t,(W//2,600),"한 달 순이익",font("SemiBold",44),DARK,"ma"); c.pop(335.23,t,(W//2,660),"9만 원",font("ExtraBold",140),anchor="ma")
def s29(c,t):
    title(c,t,336.85,"종합소득세 (매년 5월)")
    row(c,t,290,340.01,"1년 순이익",341.55,"9만 원 × 12 = 108만 원")
    row(c,t,380,343.60,"세율 (가장 낮은 구간)",344.18,"6%")
    row(c,t,470,348.92,"1년 세금 (108만 원 × 6%)",349.86,"약 7만 원")
    row(c,t,560,350.66,"한 달로 나누면",351.10,"약 6천 원")
    hline(c,t,354.30,640); row(c,t,670,354.30,"공제를 받으면",355.52,"사실상 0원",True)
    src(c,t,344.18,"출처: 국세청 종합소득세율 (과세표준 1,400만 원 이하 6%)")
def s30(c,t):
    title(c,t,361.57,"월매출 1,144만 원에서 남는 돈")
    wf(c,t,[("매출",1144,362.2,"1,144만"),("부가세",104,365.5,"−104만"),("재료비",495,365.9,"−495만"),("수수료 등",6,366.3,"−6만"),("고정비",530,366.7,"−530만"),("소득세",0,367.0,"0"),("남는 돈",9,367.30,"9만 원")])
def s32(c,t):
    title(c,t,380.89,"같은 매장, 다른 선택")
    c.rect((958,260,962,820),LG)
    c.pop(381.57,t,(520,330),"사장님이 매일 나와서 일하면",font("SemiBold",40),DARK,"ma"); c.pop(382.27,t,(520,430),"+9만 원",font("ExtraBold",120),anchor="ma")
    c.pop(383.43,t,(520,600),"= 사장님 일한 값 전부",font("Medium",38),GRAY,"ma")
    c.pop(385.85,t,(1400,330),"직원을 한 명 더 쓰면",font("SemiBold",40),DARK,"ma"); c.pop(387.80,t,(1400,600),"인건비 240만 원 더",font("Medium",38),GRAY,"ma")
    c.pop(389.58,t,(1400,430),"−230만 원",font("ExtraBold",120),anchor="ma")
SEG2=[("부가세",182,419.81,(205,205,201,255)),("재료비",800,421.75,(120,120,118,255)),("수수료·버리는 잔",18,422.75,(170,170,167,255)),("고정비",930,424.51,(60,60,58,255)),("남는 돈",70,428.54,INK)]
def s34(c,t):
    title(c,t,410.30,"아메리카노 한 잔 2,000원을 나누면")
    x0,L,y=310,1300,300
    c.rect((x0,y,x0+L,y+110),(235,234,230,255),8)
    c.pop(410.5,t,(x0+L,y+130),"2,000원",font("Bold",40),DARK,"ra")
    if t<419.81:
        c.pop(414.59,t,(W//2,560),"한 잔 팔면 얼마가 남을까?",font("ExtraBold",72),anchor="mm")
        c.pop(416.81,t,(W//2,660),"고정비는 메뉴별 매출 비중대로 나눔",font("Medium",40),GRAY,"mm")
    acc=0
    for k,(nm,v,t0,col) in enumerate(SEG2):
        w=round(L*v/2000); yy=480+k*64
        if t>=t0:
            e=ease(t0,t,0.4); c.rect((x0+acc,y,x0+acc+max(2,int(w*e)),y+110),col)
            c.rect((x0,yy+10,x0+28,yy+38),col); c.pop(t0,t,(x0+48,yy),f"{nm}  {v}원",font("ExtraBold" if k==4 else "Bold",44 if k==4 else 40))
        acc+=w
    if t>=428.54:
        e=ease(428.54,t,0.3); xa=x0+L-round(L*70/2000)//2; c.d.polygon([(xa,y-14-int(10*e)),(xa-14,y-40),(xa+14,y-40)],fill=INK)
    for i,(k,nm) in enumerate((("q2","라떼"),("q8","디저트"),("q6","케이크"))):
        t0=435.31+i*0.6; x=1000+i*215
        if t<t0: continue
        c.paste(IMG[k],(x,500),t0,t); c.pop(t0,t,(x+95,684),nm,font("SemiBold",30),DARK,"ma")
    c.pop(437.71,t,(1310,760),"같이 팔려서 고정비를 나눠 낸 덕분",font("Bold",38),INK,"ma")
def s36(c,t):
    title(c,t,440.44,"아메리카노가 버는 돈 vs 고정비")
    x0,L=420,1200
    c.pop(440.84,t,(x0,300),"아메리카노가 한 달에 버는 돈",font("SemiBold",38),DARK)
    if t>=442.24: e=ease(442.24,t,0.5); c.rect((x0,360,x0+int(L*156/530*e),450),INK); c.pop(442.24,t,(x0,470),"156만 원",font("ExtraBold",52),INK)
    c.pop(443.27,t,(x0,560),"고정비",font("SemiBold",38),DARK)
    if t>=443.27: e=ease(443.27,t,0.5); c.rect((x0,620,x0+int(L*e),710),(170,170,167,255)); c.pop(444.25,t,(x0+L,730),"530만 원",font("ExtraBold",52),INK,"ra")
    if t>=446.73:
        xl=x0+L//3
        for yy in range(350,730,24): c.rect((xl-2,yy,xl+2,yy+12),INK)
        c.pop(446.73,t,(xl+30,476),"← 고정비의 3분의 1에도 못 미침",font("ExtraBold",44))
def s37(c,t):
    if t<454.79:
        c.paste(IMG["big1"],(300,230))
        c.pop(448.83,t,(900,380),"아메리카노",font("ExtraBold",96)); c.pop(450.59,t,(900,520),"손님을 데려오는 미끼 상품",font("Bold",52))
    else:
        title(c,t,454.79,"가게를 먹여 살리는 메뉴")
        cards(c,t,[("d4","크로플","",455.63),("d5","쿠키","",457.93),("d16","케이크","",458.38),("d7","샌드위치","",465.85)],y=240)
        c.pop(461.60,t,(W//2,720),"아메리카노가 쌀수록 함께 파는 게 중요",font("ExtraBold",60),anchor="ma")
def person(c,x,y,fill):
    c.d.ellipse((x-26,y-90,x+26,y-38),fill=fill); c.d.rounded_rectangle((x-42,y-28,x+42,y+70),30,fill=fill)
def s38(c,t):
    title(c,t,469.38,"손님 10명 중 1명이 쿠키 하나 더")
    for i in range(10):
        x=W//2+(i-4.5)*130; on=i==9 and t>=471.51
        person(c,x,400,INK if on else (205,205,201,255))
    if t>=472.37: c.pop(472.37,t,(int(W//2+4.5*130),500),"+ 쿠키 1",font("Bold",34),INK,"ma")
    c.pop(474.19,t,(W//2,610),"하루 쿠키 6개 더",font("Bold",56),DARK,"ma")
    c.pop(476.76,t,(W//2,700),"한 달 +19만 원",font("ExtraBold",96),anchor="ma")
def s39(c,t):
    title(c,t,478.75,"또 하나는 가격")
    row(c,t,280,479.65,"아메리카노 가격",481.57,"2,000원 → 2,300원")
    row(c,t,370,483.11,"한 잔에 벌어 오는 돈",485.25,"1,000원 → 약 1,270원")
    row(c,t,460,487.80,"판매량이 그대로면 한 달",489.60,"+42만 원",True)
    x0=700
    if t>=490.88:
        c.pop(490.88,t,(380,640),"지금 남는 돈",font("SemiBold",36),DARK); e=ease(490.88,t,0.4); c.rect((x0,632,x0+int(800*9/42*e),692),(170,170,167,255)); c.pop(490.88,t,(x0+int(800*9/42)+20,662),"9만 원",font("Bold",40),INK,"lm")
    if t>=492.28:
        c.pop(492.28,t,(380,740),"가격만 올려서 생기는 차이",font("SemiBold",36),DARK); e=ease(492.28,t,0.5); c.rect((x0+300,732,x0+300+int(500*e),792),INK); c.pop(492.86,t,(x0+820,762),"+42만 원",font("ExtraBold",44),INK,"lm")
def memos2(c,t):
    B42=font("Bold",42); M34=font("Medium",34)
    memo(c,t,122.70,135.30,[(123.11,"투샷 기준",B42,INK),(128.15,"저가 원두(1kg 2만~2만 1천 원)면",M34,GRAY),(133.29,"재료비 조금 낮아짐",B42,INK)])
    memo(c,t,305.87,324.11,[(305.87,"감가상각비를 안 잡으면",M34,GRAY),(306.91,"장부에는 돈이 남지만",B42,INK),(309.53,"5년 뒤 바꿀 돈이 없음",B42,INK),(317.55,"권리금도 5년(60개월)으로",B42,INK)])
    memo(c,t,374.03,380.89,[(374.89,"하루 100잔 팔아도",B42,INK),(375.61,"겨우 본전",B42,INK)])
    memo(c,t,392.0,409.81,[(392.73,"직원 2명으로 오토 운영",B42,INK),(396.25,"매달 200~300만 원 손해",B42,INK),(401.94,"사장님 건강보험·국민연금도",B42,INK)])
    memo(c,t,494.16,513.62,[(494.40,"알려 드린 숫자는 모두 예시",M34,GRAY),(501.93,"하루 12~13시간 · 주 6일",B42,INK),(509.55,"순이익 약 250만 원",B42,INK)])
    memo(c,t,513.62,999,[(513.62,"이 굴레에서 벗어나려면",M34,GRAY),(516.12,"아메리카노 가격 올리기",B42,INK),(525.69,"다음 영상에서",M34,GRAY)])
SCENES2=[(135.30,150.80,s12),(150.80,155.20,s13),(155.20,172.30,s14),(172.30,181.10,s15),(181.10,197.40,s16),(197.40,212.90,s17),
 (219.35,237.78,s19),(237.78,261.66,s20),(261.66,278.47,s22),(286.80,305.87,s25),(324.11,336.80,s28),(336.80,357.0,s29),(361.57,374.03,s30),
 (380.89,392.0,s32),(409.81,440.44,s34),(440.44,448.59,s36),(448.59,469.38,s37),(469.38,478.75,s38),(478.75,494.16,s39)]
