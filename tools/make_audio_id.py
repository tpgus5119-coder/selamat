#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gybm.json 의 낱말·예문 소리를 맥 내장 인도네시아 목소리(Damayanti, 무료·오프라인)로 만든다 → audio/m/n/<sha1 앞 12>.mp3, data/audio_index.json.
(edge-tts id-ID 는 서버가 거절해 7천 개를 못 만든다 — 2026-12-30.) 있는 건 건너뜀. 쓰기: python3 tools/make_audio_id.py"""
import json, hashlib, os, pathlib, subprocess, tempfile, unicodedata as U
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent; os.chdir(R)
G = json.load(open('data/gybm.json'))
t = []
for s in G['sources']:
    for l in s['lessons']:
        for w in l['words']:
            t.append(w['vi'])
            if w.get('ex'): t.append(w['ex']['vi'])
texts = list(dict.fromkeys(U.normalize('NFC', x.strip()) for x in t if x.strip()))
h = lambda x: hashlib.sha1(x.encode()).hexdigest()[:12]
P = lambda x: f'audio/m/n/{h(x)}.mp3'
os.makedirs('audio/m/n', exist_ok=True)
def one(x):
    p = P(x)
    if os.path.exists(p) and os.path.getsize(p) > 1500: return
    with tempfile.TemporaryDirectory() as d:
        a = f'{d}/a.aiff'
        subprocess.run(['say', '-v', 'Damayanti', '-r', '150', '-o', a, x], check=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.15:stop_threshold=-45dB', '-ac', '1', '-ar', '32000', '-b:a', '24k', p], check=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(one, texts))
idx = {x: h(x) for x in texts if os.path.exists(P(x)) and os.path.getsize(P(x)) > 1500}
json.dump(idx, open('data/audio_index.json', 'w'), ensure_ascii=False)
print('색인', len(idx), '/', len(texts))
