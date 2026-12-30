#!/usr/bin/env python3
# 인도네시아 앱: 베트남어 전용 자료 자리에 빈 모양만 둔다 (없는 파일 404 막기). 이미 있는 파일은 건드리지 않음.
import json, os, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; os.chdir(R)
shape = {'days.json': {'prep': [], 'days': []}, 'news_days.json': {'days': []}, 'news.json': {'items': []}, 'order.json': {'vols': []},
         'weekly.json': {'rounds': []}, 'grammar.json': {'note': '', 'books': []}, 'sib.json': {}, 'know.json': {}, 'tonetest.json': {'items': []}}
for n, v in shape.items():
    p = pathlib.Path('data') / n
    if not p.exists() or p.read_text() in ('{}', ''): p.write_text(json.dumps(v))
