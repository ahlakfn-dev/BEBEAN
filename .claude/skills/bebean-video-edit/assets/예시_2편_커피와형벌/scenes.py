# 자료화면 시간표: (시작, 끝, 그림, 방식, 이름표, 작은 설명)
import os
PH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_그래픽', '사진')
def S(t0, t1, key, mode='side', label=None, sub=None, **kw):
    return dict(t0=t0, t1=t1, key=key, mode=mode, label=label, sub=sub, **kw)
_ALL = [
 S(3.5, 9.0, 'istanbul_lorck', 'full', label='이스탄불 · 16세기 그림', focus=(0.5, 0.2)),
 S(12.3, 15.7, 'waterskin_old', 'full', focus=(0.5, 0.7)),
 S(26.4, 30.2, 'mecca', label='메카', sub='이슬람의 성지 · 19세기 그림'),
 S(30.4, 35.7, 'mamluk1511', label='당시의 관리들', sub='1511년 맘루크 시대 그림'),
 S(38.8, 46.9, 'coffeehouse_cairo'),
 S(56.9, 64.5, 'coffeehouse_ottoman', label='오스만 커피하우스', sub='19세기 그림'),
 S(74.4, 78.7, 'meddah', crop=(0, 0.05, 1, 0.75)),
 S(78.8, 86.5, 'donkey'),
 S(86.6, 95.9, 'coffeehouse_cairo', crop=(0.2, 0.25, 0.95, 1)),
 S(98.9, 102.8, 'istanbul_seraglio', label='이스탄불', sub='오스만 제국의 수도'),
 S(102.9, 108.9, 'murad4_b', label='무라트 4세', sub='오스만 제국 술탄 · 재위 1623–1640'),
 S(109.0, 112.4, 'janissary_a', label='예니체리', sub='술탄의 친위 부대'),
 S(112.5, 115.1, 'osman2', label='오스만 2세', sub='무라트 4세의 형 · 1622년 사망'),
 S(115.2, 120.4, 'janissary_c', label='예니체리', sub='술탄의 친위 부대'),
 S(128.9, 133.3, 'coffeehouse_va'),
 S(137.1, 142.2, 'janissary_b'),
 S(143.8, 150.4, 'istanbul_lorck', label='이스탄불', sub='16세기 그림'),
 S(154.8, 159.5, 'chibouk'),
 S(167.8, 172.1, 'murad4_c', label='무라트 4세', sub='오스만 제국 술탄 · 재위 1623–1640'),
 S(172.2, 177.5, 'meddah', crop=(0, 0.3, 1, 1)),
 S(186.0, 192.9, 'koprulu', label='쾨프륄뤼 메흐메트 파샤', sub='오스만 제국 대재상 · 1656–1661'),
 S(193.0, 200.2, 'aivazovsky', crop=(0, 0.35, 1, 1)),
 S(205.5, 212.4, 'coffeehouse_ottoman', crop=(0.25, 0.3, 1, 1)),
 S(212.6, 219.6, 'falak', label='팔라카', sub='발바닥 매질 · 19세기 말 페르시아 사진'),
 S(219.74, 224.6, 'falak_1872', 'full', label='페르시아의 발바닥 매질 · 1872년 삽화'),
 S(224.6, 229.4, 'falak_1872', 'full', crop=(0.08, 0.2, 0.78, 0.98), label='페르시아의 발바닥 매질 · 1872년 삽화'),
 S(229.4, 234.095, 'falak', 'full', crop=(0.1, 0.12, 0.9, 1), label='페르시아의 발바닥 매질 · 19세기 말 사진'),
 S(240.6, 243.2, 'waterskin_old'),
 S(243.3, 248.4, 'sack1560', label='자루에 넣어 빠뜨리는 형벌', sub='유럽 판화 · 1560년 장면'),
 S(248.6, 255.8, 'bosphorus', label='보스포루스 해협', sub='이스탄불 앞바다'),
 S(263.6, 266.0, 'frederick2', label='프리드리히 2세', sub='프로이센 왕 · 재위 1740–1786'),
 S(266.1, 268.8, 'gustav3', label='구스타프 3세', sub='스웨덴 왕 · 재위 1771–1792'),
 S(270.0, 273.1, 'roaster_baghdad'),
 S(273.2, 276.3, 'r_stove'),
 S(276.4, 283.7, 'dutchships', label='네덜란드 무역선', sub='1599년 그림'),
 S(283.8, 288.7, 'thaler', crop=(0.22, 0.25, 0.74, 0.78)),
 S(302.3, 305.1, 'roaster_tin'),
 S(305.2, 308.0, 'r_asturias'),
 S(310.2, 313.2, 'r_alter'),
 S(313.3, 316.3, 'r_sundern', crop=(0, 0.35, 1, 1)),
 S(319.8, 323.4, 'r_kafferoster'),
 S(323.5, 327.1, 'r_1809'),
 S(327.2, 331.4, 'kaffeeriecher', label='커피 냄새 단속꾼', sub='1892년 독일 잡지 삽화'),
 S(331.5, 336.0, 'thaler', crop=(0.22, 0.25, 0.74, 0.78), label='10탈러 ≈ 약 80만 원', sub='1탈러 ≈ 8만 원 · 독일연방은행 1810년 기준 어림'),
 S(336.1, 341.6, 'kaffeeriecher', crop=(0.1, 0.1, 0.9, 0.8)),
 S(345.1, 352.3, 'prison', label='슈판다우 요새', sub='프로이센 시대의 요새 감옥 · 참고 사진'),
 S(356.9, 360.3, 'gustav3', label='구스타프 3세', sub='스웨덴 왕 · 재위 1771–1792'),
 S(360.5, 367.3, 'coffeepot'),
]
_ALL = [s for s in _ALL if s]
SCENES = [s for s in _ALL if os.path.exists(os.path.join(PH, s['key'] + '.jpg'))]
MISSING = sorted({s['key'] for s in _ALL if s not in SCENES})
if __name__ == '__main__':
    tot = sum(s['t1'] - s['t0'] for s in SCENES); print('장면', len(SCENES), '· 자료 시간', round(tot, 1), '초 /', 378.6, '=', round(tot / 378.6 * 100), '%', '· 없는 그림', MISSING)
    ev = sorted((s['t0'], s['t1']) for s in SCENES); p = 0
    for a, b in ev:
        if a - p > 15: print('  얼굴만 15초 넘음:', round(p, 1), '~', round(a, 1), round(a - p, 1))
        p = max(p, b)
    if 378.6 - p > 15: print('  얼굴만 15초 넘음:', round(p, 1), '~ 끝')
