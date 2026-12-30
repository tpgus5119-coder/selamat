#!/usr/bin/env python3
# data/_src/gram_v1~4.json → data/grammar.json (BIPA 문법 카드 합치기)
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
books = []
for v in (1, 2, 3, 4):
    b = json.load(open(R / f'data/_src/gram_v{v}.json'))
    b['bai'] = sorted([x for x in b['bai'] if x.get('g')], key=lambda x: x['no'])
    for x in b['bai']:
        for c in x['g']:
            for e in c.get('ex', []): e.setdefault('krs', e.get('kr', ''))
    books.append(b)
json.dump({'note': 'BIPA 1~4권 Tata Bahasa', 'books': books}, open(R / 'data/grammar.json', 'w'), ensure_ascii=False)
print([(b['book'], len(b['bai']), sum(len(x['g']) for x in b['bai'])) for b in books])
