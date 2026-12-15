# v11 시각 → v12 시각. 현장 소리 조각은 (클립, 원본 시각)으로, 나레이션은 문장 시작으로 맞춘다
import json
D='작업/컷v7'
P=json.load(open(f'{D}/pieces.json')); TL=json.load(open(f'{D}/timeline.json')); ST=TL['starts']
P0=json.load(open(f'{D}/pieces_v11.json')); TL0=json.load(open(f'{D}/timeline_v11.json')); ST0=TL0['starts']
L=[l for b in TL['narr'] for l in b['lines']]; L0=[l for b in TL0['narr'] for l in b['lines']]
assert [l['text'] for l in L]==[l['text'] for l in L0]
def tmap(t):
    j=max(i for i in range(len(P0)) if ST0[i]<=t+1e-6); x=P0[j]
    if x['k'] in('n','card'):
        for l,l0 in zip(L,L0):
            if l0['s']-1e-6<=t<l0['e']: return t+l['s']-l0['s']
    src=x['a']+(t-ST0[j])
    for i,y in enumerate(P):
        if y['k']==x['k'] and y.get('clip')==x.get('clip') and y['a']-0.02<=src<y['a']+y['d']+0.02: return ST[i]+src-y['a']
    raise SystemExit(f'못 옮김 {t} {x}')
