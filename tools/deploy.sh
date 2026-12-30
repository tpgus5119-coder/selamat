#!/bin/bash
# 인도네시아 앱 배포 — 올릴 파일만 골라 커밋·푸시 (저장소: tpgus5119-coder/selamat). 쓰기: bash tools/deploy.sh "메시지"
set -e
cd ~/짜오짜오/인도네시아-어플
V=$(date +%s | shasum | cut -c1-8)
sed -i '' -E "s/(src=\"(app|pitch|mouth|judge|pet)\.js)\?v=[0-9a-f]+/\1?v=$V/; s/(href=\"style\.css)\?v=[0-9a-f]+/\1?v=$V/" index.html
sed -i '' -E "s/const V = 'id-[0-9a-f]+'/const V = 'id-$V'/" sw.js
git add index.html app.js style.css sw.js manifest.json icon*.png pet.js mouth.js judge.js pitch.js hd.json privacy.html .gitignore
git add data/*.json
[ -d audio ] && git add audio
git add tools/*.py tools/*.sh
git commit -q -m "${1:-update}" || echo "바뀐 것 없음"
git push -q origin HEAD:main
echo "판 $V"
