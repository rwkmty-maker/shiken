# iPhone を横にした時の、本物のページの確かめ（rev.340）：読む画面が左右の端まで届くか、触った場所と部品の場所が合うか、閉じた後に元のページが横にずれて残らないか
#   ページの写しに、1秒ごとに大きさと場所を知らせる一行を足す（/k?… を取りに行く形でサーバーの記録に残し、最後に log.txt へ写す）。
#   読み方：in＝窓の幅、sx＝横の巻き（いつも 0 が正しい）、y＝読む画面の左右、top＝上の帯の左右、book＝本の真ん中（in の半分が正しい）、env＝切り欠きの幅
P=/tmp/kp/page; U0="$U"; mkdir -p $P/yoko; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>addEventListener('load',function(){var p=document.createElement('div'),n=0,last='';p.style.cssText='position:fixed;visibility:hidden;padding:0 env(safe-area-inset-right,0px) 0 env(safe-area-inset-left,0px)';document.body.appendChild(p);var T=(location.search.match(/t=(\\w+)/)||[])[1];
function R(q){var e=document.querySelector(q);if(!e)return'-';var r=e.getBoundingClientRect();return Math.round(r.left)+'~'+Math.round(r.right)}
function rep(w){var s=getComputedStyle(p),b=document.querySelector('.y-book'),r=b&&b.getBoundingClientRect(),a=[T,w,'in'+innerWidth+'x'+innerHeight,'sx'+Math.round(scrollX)+','+Math.round(scrollY),'y'+R('.y'),'top'+R('.y-top'),'book'+(r?Math.round((r.left+r.right)/2):'-'),'env'+parseFloat(s.paddingLeft)+','+parseFloat(s.paddingRight),'no'+((document.querySelector('.y-no')||{}).textContent||'-').replace(/[^0-9]+/g,'.')].join('_');if(w=='t'&&a===last)return;if(w=='t')last=a;new Image().src='/k?'+(++n)+'_'+a}
setInterval(function(){rep('t')},700);addEventListener('pointerdown',function(e){var q=e.target.closest('button,.y-stage');rep('DOWN'+Math.round(e.clientX)+','+Math.round(e.clientY)+'='+(q?q.className||q.dataset.k:'-').replace(/ /g,'.'))},true)})</script>'''
i=s.index('</head>'); open('/tmp/kp/page/yoko/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
U="http://localhost:8000/yoko/?t=yoko"; go yk_yoko "turn landscape;at 2;swipe up;at 1.5;tap any 絵本;at 4;maybe button メニュー;at 0.7;tap button 共有;at 1.2;point 0.5 0.75;at 0.6;swipe left;at 2;maybe button メニュー;tap any オリジナル;at 2.5;turn portrait;at 2"
U="http://localhost:8000/yoko/?t=tate"; go yk_tate "swipe up;at 1.5;tap any 本;at 4;turn landscape;at 3;maybe button メニュー;at 0.7;tap button 共有;at 1.2;point 0.5 0.75;at 0.6;swipe left;at 2;maybe button メニュー;tap any オリジナル;at 2.5;turn portrait;at 2"
grep -o '/k?[^ ]*' /tmp/http.txt >> "$O/log.txt"; U="$U0"
