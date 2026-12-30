# 調べ物（2026-12-31）：横向きの iPhone で、画面の上の端のどの高さを押すと、「触れた」は届くのに「クリック」が来ないか（iOS 26 の Safari。本の画面の帯のボタンが押せなかった）。場所は iPhone 17（874×402）
. ./_kiroku.sh
# 1) 何も無い小さなページ。印：c0＝ふつう、c1＝viewport-fit=cover（読む画面と同じ）、h＝中身が短くて巻けない
python3 - <<'P'
for n,vp,h in (('c0','',3000),('c1',',viewport-fit=cover',3000),('h1',',viewport-fit=cover',0)):
    open(f'/tmp/osu/{n}.html','w').write(f'''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1{vp}"><title>{n}</title><style>html,body{{margin:0;{"height:100%;overflow:hidden" if not h else ""}}}button{{position:fixed;left:0;top:0;width:100%;height:100%;border:0;background:#dfe;font-size:30px;touch-action:manipulation}}</style><div style="height:{h}px"></div><button>{n}</button><script>(()=>{{const n=(k,x)=>{{new Image().src='/S?'+encodeURIComponent(['?{n}',Math.round(performance.now()),k,x||''].join(' '))}};for(const k of ['touchstart','touchend','touchcancel','click'])addEventListener(k,e=>{{const t=e.changedTouches?e.changedTouches[0]:e;n(k,Math.round(t.clientX)+','+Math.round(t.clientY)+' 窓'+innerWidth+'x'+innerHeight+' 巻'+Math.round(scrollY))}},{{capture:true,passive:true}})}})()</script>''')
P
T=""; for y in 0.02 0.05 0.07 0.1 0.12 0.15 0.2 0.3; do T="$T;point 0.3 $y;at 0.7"; done
WAIT=6; for k in c0 c1 h1; do U="http://localhost:8124/$k.html"; go $k "at 0.5;turn landscape;at 3$T;swipe up;at 2$T;turn portrait;at 2$T"; kiroku $k; done
# 2) 読む画面：帯のボタンの、上・真ん中・下の高さ。めくる前と、横になぞってめくった後
WAIT=15; U="http://localhost:8124/ja/?y"; M="point 0.134 0.89;at 0.5"; E="at 0.8;point 0.8 0.6;at 5.6"
go y "tap any 本;at 3;turn landscape;at 3;$M;point 0.294 0.07;$E;$M;point 0.294 0.1;$E;$M;point 0.294 0.035;$E;swipe left;at 2;$M;point 0.294 0.07;$E;swipe left;at 2;$M;point 0.294 0.07;$E;$M;point 0.177 0.07;at 3"; kiroku y
