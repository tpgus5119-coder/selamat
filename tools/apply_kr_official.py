#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원본(data/_src)의 한글 발음을 전부 국어원 표기로 다시 쓴다: 낱말 tsv 5열 + gram_v*.json 예문 kr. 쓰기: python3 tools/apply_kr_official.py"""
import sys, glob, re, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
from kr_official import official_word, official_text, variants
PREF = re.compile(r'^(me|mem|men|meng|meny|pe|pem|pen|peng|per|ber|be|ter|te|se|ke|de)(?=[^aeiou])')
DICT = {}
def word(vi, hint=''):
    parts = re.split(r'(\s+|-)', vi.strip())
    hs = re.split(r'\s+|-', hint.strip()) if hint else []
    wi = 0; out = []
    for p in parts:
        if not p or re.fullmatch(r'\s+|-', p): out.append(' '); continue
        w = re.sub(r"[^A-Za-z]", '', p)
        if not w: continue
        h = hs[wi] if len(hs) == len(re.split(r'\s+|-', vi.strip())) else ''
        wi += 1
        r = official_word(w, h) if h else DICT.get(w.lower()) or heur(w)
        DICT.setdefault(w.lower(), r); out.append(r)
    return re.sub(r'\s+', ' ', ''.join(out)).strip()
def heur(w):
    vs = variants(w)
    if len(vs) == 1: return vs[0]
    want_eu = bool(PREF.match(w.lower()))
    # 첫 e 만 접두어 규칙, 나머지는 에
    cands = [(v, v) for v in vs]
    best = None
    for v in vs:
        # 첫 음절이 으이면 접두어 규칙과 맞는지
        first_eu = 'ㅡ' in ''.join(ch for ch in v[:1] if ch) if False else None
    return vs[0] if not want_eu else vs[-1]
tot = ch = 0
for f in sorted(glob.glob(str(R / 'data/_src/*.tsv'))):
    out = []
    for l in open(f, encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if len(c) > 5 and c[1] and re.search('[가-힣]', c[4]):
            n = word(c[1], c[4]); tot += 1
            if n != c[4]: ch += 1
            c[4] = n
        out.append('\t'.join(c))
    open(f, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
sent = sch = 0
def walk(o):
    global sent, sch
    if isinstance(o, dict):
        if isinstance(o.get('vi'), str) and isinstance(o.get('kr'), str) and o['kr']:
            n = ' '.join(word(t) for t in o['vi'].split() if re.sub(r"[^A-Za-z]", '', t)); sent += 1
            if n != o['kr']: sch += 1
            o['kr'] = n
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for x in o: walk(x)
for f in sorted(glob.glob(str(R / 'data/_src/gram_v*.json'))):
    d = json.load(open(f, encoding='utf-8')); walk(d)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'낱말 {tot} 중 {ch} 바뀜 · 예문 {sent} 중 {sch} 바뀜')
