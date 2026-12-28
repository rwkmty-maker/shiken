#!/bin/bash
# 手元（Linux）で、古い iPhone・iPad（iOS 18.5）と同じ版の WebKit を入れて、29言語の中央の行を測る（rev.340）。試験機（Mac）を待たずに、数分で分かる
#   bash iphone/temoto.sh [幅x高さ …]        例：bash iphone/temoto.sh 393x659 820x1106 1180x746
# 普段の検査（tools/check_center_ink.py など）の WebKit は最新だけなので、iOS 18 の崩れ（bo・my・km・lo の2行目が画面の外へ、冒頭の3文が重なる）を見つけられなかった。
# これで見つからない物もある（日本語の冒頭の崩れは、iPad の試験機でだけ出た）ので、試験機でも iphone/chuuou.sh を回す
set -e; cd "$(dirname "$0")/../.."; H=$PWD; W=${TMPDIR:-/tmp}/webkit185; mkdir -p "$W"
[ -d "$W/node_modules/playwright" ] || (cd "$W" && npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm i playwright@1.53.0 >/dev/null 2>&1)
export PLAYWRIGHT_BROWSERS_PATH="$W/b"; ls "$W"/b/webkit* >/dev/null 2>&1 || (cd "$W" && npx playwright install webkit >/dev/null 2>&1)
rm -rf /tmp/kp; mkdir -p /tmp/kp/page/ja "$W/s"; cp "$H/.build/full/ja/index.html" /tmp/kp/page/ja/
python3 - "$H" "$W/s" <<'P'
import re,sys
H,S=sys.argv[1:]; s=open(H+'/src/script.js',encoding='utf-8').read()
open(S+'/ink.js','w',encoding='utf-8').write(re.sub(r'/\*.*?\*/','',s[s.index('/* INK-START'):s.index('/* INK-END */')],flags=re.S))
c=open(H+'/iphone/chuuou.sh',encoding='utf-8').read(); i=c.index('P=/tmp/kp/page'); open(S+'/gen.sh','w',encoding='utf-8').write(c[i:c.index('\nPY\n',i)+4])
P
(cd "$W/s" && bash gen.sh); (cd /tmp/kp/page && exec python3 -m http.server 8011 >/dev/null 2>&1) & SV=$!; trap "kill $SV" EXIT; sleep 1
cat > "$W/ch.js" <<'J'
const {webkit}=require('playwright');
(async()=>{ const b=await webkit.launch(); console.log('WebKit',b.version()); let bad=0;
 for(const z of process.argv.slice(2)){ const [w,h]=z.split('x').map(Number), c=await b.newContext({viewport:{width:w,height:h},isMobile:true,hasTouch:true}), g=await c.newPage(); let end; const p=new Promise(r=>end=r);
  g.on('request',r=>{const u=decodeURIComponent(r.url()); if(u.includes('/CHUU?')){const t=u.split('/CHUU?')[1]; if(t.endsWith('END'))end(); else if(!t.includes('外れ 0 重なり 0')){bad++;console.log(t.slice(0,400))}}});
  await g.goto('http://localhost:8011/chuuou/'); await p; console.log(z,'済み。ここまでの問題',bad); await c.close(); }
 await b.close(); console.log('PROBLEMS',bad); process.exit(bad?1:0) })();
J
cd "$W" && node ch.js ${@:-393x659 820x1106 1180x746}
