#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""인도네시아어(말레이인도네시아어) → 한글: 국립국어원 외래어 표기법(문화관광부 고시 2004-11) 규칙대로.
표 · 세칙 제1항(유음·비음 앞 파열음에 으) · 제2항 sy · 제3항 dj→j tj→c.  e 는 규정이 '에, 으' 둘 다라 둘 다 맞는 것으로 본다(E).
쓰기: python3 tools/kr_official.py [비교 | 낱말…]"""
import re, itertools, sys
L = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
V = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
T = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
def syl(o, v, t=''):
    return chr(0xAC00 + (L.index(o) * 21 + V.index(v)) * 28 + T.index(t))
ON = {'b': 'ㅂ', 'c': 'ㅊ', 'd': 'ㄷ', 'f': 'ㅍ', 'g': 'ㄱ', 'h': 'ㅎ', 'j': 'ㅈ', 'k': 'ㅋ', 'kh': 'ㅎ', 'gh': 'ㄱ', 'l': 'ㄹ', 'm': 'ㅁ', 'n': 'ㄴ',
      'p': 'ㅍ', 'q': 'ㅋ', 'r': 'ㄹ', 's': 'ㅅ', 't': 'ㅌ', 'v': 'ㅂ', 'x': 'ㅅ', 'z': 'ㅈ', 'ng': 'ㅇ', 'ny': 'ㄴ', 'sy': 'ㅅ'}
CODA = {'b': 'ㅂ', 'd': 'ㅅ', 'f': 'ㅂ', 'g': 'ㄱ', 'k': 'ㄱ', 'kh': 'ㄱ', 'gh': 'ㄱ', 'l': 'ㄹ', 'm': 'ㅁ', 'n': 'ㄴ', 'ng': 'ㅇ', 'ny': 'ㄴ', 'p': 'ㅂ', 'q': 'ㄱ', 't': 'ㅅ'}
STOP = {'b', 'p', 't', 'd', 'k', 'g', 'kh', 'gh', 'q', 'f'}
LIQNAS = {'l', 'r', 'm', 'n'}
VOW = {'a': 'ㅏ', 'e': 'E', 'i': 'ㅣ', 'o': 'ㅗ', 'u': 'ㅜ'}
def tok(w):
    w = w.lower().replace('dj', 'j').replace('tj', 'c').replace('sh', 'sy')
    out, i = [], 0
    while i < len(w):
        two = w[i:i + 2]
        if two in ('ng', 'ny', 'sy', 'kh', 'gh'): out.append(('C', two)); i += 2
        elif w[i] in VOW: out.append(('V', w[i])); i += 1
        elif w[i].isalpha(): out.append(('C', w[i])); i += 1
        else: i += 1
    return out
def onset_vowel(c, v):
    """자음+모음 → 음절. v 는 a e i o u. e 는 'E' 표식(에/으)"""
    if c in ('w', 'y'):
        m = {('w', 'a'): '와', ('w', 'i'): '위', ('w', 'e'): '웨', ('w', 'o'): '워', ('w', 'u'): '우', ('y', 'a'): '야', ('y', 'i'): '이', ('y', 'e'): '예', ('y', 'o'): '요', ('y', 'u'): '유'}
        return m[(c, v)]
    if c == 'ng' : return '응' + (syl('ㅇ', VOW[v]) if v != 'e' else '\0ㅇ')   # 표: 응 — 모음 앞 '응아'
    if c == 'sy':
        m = {'a': '샤', 'e': '셰', 'i': '시', 'o': '쇼', 'u': '슈'}; return m[v]
    if c == 'ny':
        m = {'a': '냐', 'e': '녜', 'i': '니', 'o': '뇨', 'u': '뉴'}; return m[v]
    o = ON[c]
    return '\0' + o if v == 'e' else syl(o, VOW[v])
def eu(c):                                   # 자음 + 으
    if c in ('w', 'y'): return None
    return syl(ON[c], 'ㅡ')
def conv(w):
    t = tok(w)
    if not t: return ''
    out = []
    i, n = 0, len(t)
    def put_cons_alone(c):
        out.append(eu(c) if c not in ('s',) else '스')
    # 모음 위치
    vs = [k for k, x in enumerate(t) if x[0] == 'V']
    if not vs: return ''.join(eu(c) or '' for _, c in t)
    # 첫 모음 앞 자음들
    k = 0
    def run_before(vi):                      # t[k:vi] 자음 묶음 → (앞쪽 독립 음절들, 코다, 다음 음절 onset)
        pass
    pos = 0
    pend_onset = None
    res = []                                 # 음절 문자열 리스트 (마지막 음절 코다를 붙일 수 있게 [o,v,t] 로)
    def emit_alone(c):
        if c == 'h': return
        res.append(eu(c) if c != 's' else '스')
    # 첫 자음 무리
    first = vs[0]
    cl = [x[1] for x in t[:first]]
    for c in cl[:-1]: emit_alone(c)
    onset = cl[-1] if cl else None
    for idx, vi in enumerate(vs):
        v = t[vi][1]
        # 현재 음절 만들기
        if onset is None: s = '\0ㅇ' if v == 'e' else syl('ㅇ', VOW[v])
        else: s = onset_vowel(onset, v)
        res.append([s])                      # 리스트: 코다를 붙일 수 있음
        nxt = vs[idx + 1] if idx + 1 < len(vs) else len(t)
        cl = [x[1] for x in t[vi + 1:nxt]]
        last_run = idx + 1 >= len(vs)
        if last_run:
            # 어말 자음 무리: 첫 자음이 코다 가능하면 코다, 나머지는 으-음절
            rest = cl
            if rest and rest[0] in CODA and not (len(rest) > 1 and rest[0] in STOP and rest[1] in LIQNAS):
                res[-1].append(CODA[rest[0]]); rest = rest[1:]
            elif rest and rest[0] == 'h': rest = rest[1:]
            for c in rest: emit_alone(c)
            onset = None
        else:
            if not cl: onset = None; continue
            onset = cl[-1]; mid = cl[:-1]
            if cl == ['ng'] and len(res[-1]) == 1: res[-1].append('ㅇ'); onset = None; continue   # 모음 사이 ng = 앞 음절 받침 ㅇ (bonang 보낭)
            if cl == ['l'] and len(res[-1]) == 1: res[-1].append('ㄹ')   # 모음 사이 l = ㄹㄹ (Bali 발리)
            j = 0
            while j < len(mid):
                c = mid[j]; nx = mid[j + 1] if j + 1 < len(mid) else onset
                if j == 0 and c in CODA and not (c in STOP and nx in LIQNAS) and c not in ('s',):
                    res[-1].append(CODA[c])
                elif c == 'h': pass
                else: emit_alone(c)
                j += 1
    out = []
    for x in res:
        if isinstance(x, str): out.append(x)
        else:
            s = x[0]
            if len(x) > 1:                   # 코다 붙이기
                if s.startswith('\0'): s = '\0' + s[1] + '|' + x[1]
                else: s = s[:-1] + chr(ord(s[-1]) + T.index(x[1]))
            out.append(s)
    return ''.join(out)
def variants(w):
    """\0 표식(에/으 둘 다)을 풀어 후보 문자열 모두"""
    s = conv(w)
    parts = re.split(r'(\0[ㄱ-ㅎ](?:\|[ㄱ-ㅎ])?)', s)
    slots = [p for p in parts if p.startswith('\0')]
    if len(slots) > 6: slots = slots[:6]
    res = []
    for combo in itertools.product('에으', repeat=len(slots)):
        k = 0; o = ''
        for p in parts:
            if p.startswith('\0'):
                on, _, co = p[1:].partition('|')
                o += syl(on, 'ㅔ' if combo[k] == '에' else 'ㅡ', co) if k < len(combo) else p; k += 1
            else: o += p
        res.append(o)
    return res
if __name__ == '__main__':
    for w in sys.argv[1:]: print(w, variants(w))

# ── e 고르기: 규정이 '에, 으' 둘 다라 한 가지로 정해야 한다 ──
def _tense(s):
    o = ''
    for ch in s:
        c = ord(ch) - 0xAC00
        if not 0 <= c < 11172: o += ch; continue
        a, b, t = L[c // 588], V[(c % 588) // 28], T[c % 28]
        a = {'ㄲ': 'ㅋ', 'ㄸ': 'ㅌ', 'ㅃ': 'ㅍ'}.get(a, a); b = 'ㅡ' if b == 'ㅓ' else b
        o += chr(0xAC00 + (L.index(a) * 21 + V.index(b)) * 28 + T.index(t))
    return o
def official_word(w, hint=''):
    """낱말 하나. hint = 지금 적힌 발음(있으면 e 를 에/으 중 거기에 가까운 쪽으로)"""
    vs = variants(w) or ['']
    if len(vs) == 1: return vs[0]
    h = _tense(re.sub(r'[\s\-]', '', hint))
    return min(vs, key=lambda c: (sum(1 for a, b in zip(_tense(c), h) if a != b) + abs(len(c) - len(h)), -c.count('으')))
def official_text(s, hint=''):
    """문장 → 낱말마다 변환해 띄어 쓴다. 글자 없는 토큰(숫자·부호)은 건너뛴다"""
    out = []
    for tk in s.split():
        w = re.sub(r"[^A-Za-z]", '', tk.replace("'", ''))
        if not w: continue
        out.append(official_word(w))
    return ' '.join(out)
