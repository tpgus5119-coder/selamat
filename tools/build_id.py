#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BIPA 1~4권 낱말(data/_src/words_v*.tsv, 교재 글층에서 뽑아 직접 뜻·예문을 붙임) → data/gybm.json (앱이 읽는 틀 그대로).
권 차례 → 같은 낱말은 처음 나온 곳에만. Unit 마다 15개씩 끊어 레슨으로. 쓰기: python3 tools/build_id.py"""
import json, pathlib, unicodedata as U
R = pathlib.Path(__file__).resolve().parent.parent
T = {5: ['Papan Tulis|수업 필기'], 1: ['Salam|인사', 'Perkenalan Ni Luh|소개', 'Keluargaku|우리 가족', 'Ulang Tahunku|내 생일', 'Liburanku|내 휴가', 'Aktivitas Harianku|하루 일과', 'Hobi Kami|우리 취미', 'Sifat-Sifat Temanku|친구의 성격', 'Arah, Letak, dan Lokasi|방향·위치', 'Pengalaman Meli|멜리의 경험'],
     2: ['Alat Musik Kesukaan|좋아하는 악기', 'Pekerjaan Saya|내 직업', 'Pengumuman|안내 방송', 'Belanja di Pasar|시장 쇼핑', 'Makanan Kesukaan|좋아하는 음식', 'Lingkungan Rumahku|우리 동네', 'Olahraga Kesukaanku|좋아하는 운동', 'Naik Transportasi Umum|대중교통', 'Cerita Liburanku|휴가 이야기', 'Obat dan Penyakit|약과 질병'],
     3: ['Ucapan Selamat, Harapan, dan Doa|축하·소망·기도', 'Pelestarian Alam|자연 보전', 'Film Favorit|좋아하는 영화', 'Makanan Sehat|건강 음식', 'Aktivitas Sehari-hari|일상 활동', 'Surat Keluhan|항의 편지', 'Pahlawan Indonesia|인도네시아 영웅', 'Peristiwa Alam|자연 현상', 'Dongeng Favorit|좋아하는 동화', 'Hari Libur|공휴일'],
     4: ['Profesi|직업', 'Surat Pembaca|독자 투고', 'Tempat Bersejarah|역사 유적', 'Media dan Berita|매체와 뉴스', 'Hari Besar Nasional|국가 기념일', 'Pariwisata|관광', 'Kesehatan|건강', 'Cerita Rakyat|민담', 'Lingkungan|환경', 'Tokoh Nasional|국가 인물']}
N = lambda s: U.normalize('NFC', s).strip()
seen = set(); units = {}
for v in (1, 2, 3, 4, 5):
    for fn in ((f'words_v{v}a', f'words_v{v}b', f'fill_v{v}') if v < 5 else ('words_pt',)):
        if not (R / f'data/_src/{fn}.tsv').exists(): continue
        for l in (R / f'data/_src/{fn}.tsv').read_text(encoding='utf-8').splitlines():
            c = l.split('\t')
            if len(c) < 7 or not c[0].strip().isdigit(): continue
            u, w, pos, ko, kr, ex, exko = int(c[0]), N(c[1]).lower().strip(' .,;!?'), c[2], c[3].strip(), c[4].strip(), N(c[5]), c[6].strip()
            if not w or not ko or w in seen: continue
            seen.add(w)
            d = {'vi': w, 'ko': ko, 'pos': pos, 'kr_read': kr}
            if ex and exko and w.split()[0][:4] in ex.lower(): d['ex'] = {'vi': ex, 'ko': exko}; d['ex_src'] = 'claude_new'
            units.setdefault((v, u), []).append(d)
lessons = []; CH = {}
for (v, u), ws in sorted(units.items()):
    t, tk = (T[v][u - 1].split('|') if 1 <= u <= 10 else ('Prawacana', '서문(글자·숫자)'))
    nm = t if u == 0 else (t if sum(1 for vv in T for x in T[vv] if x.split('|')[0] == t) == 1 else f'{t} ({v})')
    if u == 0: nm = 'Prawacana (서문)'
    n = max(1, round(len(ws) / 15))
    for i in range(n):
        chunk = ws[i::n] if False else ws[i * len(ws) // n:(i + 1) * len(ws) // n]
        lessons.append({'title': nm + (f' · {i + 1}부' if n > 1 else ''), 'sub': tk, 'words': chunk})
    if v < 5: CH[f'{v}-{u}'] = {'t': nm, 'ko': tk, 'g': []}
G = {'note': 'BIPA 1~4권 낱말 (tools/build_id.py)', 'sources': [{'key': 'main', 'label': '메인 교재', 'sub': 'Sahabatku Indonesia BIPA 1~4', 'lessons': lessons}]}
(R / 'data/gybm.json').write_text(json.dumps(G, ensure_ascii=False, indent=1), encoding='utf-8')
print('레슨', len(lessons), '낱말', sum(len(l['words']) for l in lessons), '예문', sum(1 for l in lessons for w in l['words'] if w.get('ex')))

# days.json 은 비워 둔다 — 낱말은 '교재'(gybm.json main) 한 곳에만 둔다(중복 금지)
(R / 'data/days.json').write_text(json.dumps({'meta': {}, 'prep': [], 'tonedrill': [], 'voweldrill': [], 'ruledrill': [], 'days': [], 'eardrill': {}}), encoding='utf-8')
(R / 'data/textbook_ch.json').write_text(json.dumps({'note': '', 'ch': CH, 'rounds': []}, ensure_ascii=False), encoding='utf-8')

# 단어 시험(반 구분 없음) — Unit 하나가 시험 한 벌: 낱말 40개 + 예문 10개 (daily22.json 꼴)
tests = []
byu = {}
for l in lessons: byu.setdefault(l['title'].split(' · ')[0], []).extend(l['words'])
for key, (v, u) in zip(byu, sorted(units)):
    ws = [w for w in byu[key]]
    pick = ws[::max(1, len(ws) // 40)][:40]
    sents = [w for w in ws if w.get('ex')][::max(1, len(ws) // 10)][:10]
    tests.append({'key': f'u{v}_{u}', 'cls': 'A', 'date': f'BIPA {v} · {key}', 'label': f'BIPA {v} {key} 단어 시험',
      'words': [{'vi': w['vi'], 'ko': w['ko'], 'kr_read': w['kr_read'], 'ex': {**w['ex'], 'kr': ''} if w.get('ex') else None, 'dir': 'to_ko'} for w in pick],
      'sents': [{'no': i + 1, 'dir': 'to_ko', 'vi': w['ex']['vi'], 'ko': w['ex']['ko'], 'alt': [], 'kr': '', 'gram': [], 'src': 'claude_new'} for i, w in enumerate(sents)]})
(R / 'data/daily22.json').write_text(json.dumps({'note': '', 'tests': tests}, ensure_ascii=False), encoding='utf-8')
print('시험', len(tests))
