# 調べ物（rev.340）：横のまま本・絵本を開いた時、読む画面が端まで広がるまでに何ミリ秒かかるか。どこで止まっているか
#   ページの写しに、毎コマ（requestAnimationFrame）大きさを見て、変わった時と、150ミリ秒より長く止まった時だけ知らせる一行を足す
#   読み方：<押してからのミリ秒>_<何が>_in 窓の幅_y 読む画面の左右_sx 横の巻き_no ページの数字
P=/tmp/kp/page; U0="$U"; mkdir -p $P/osoi; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>(function(){var t0=0,last='',pr=0,q=[],T=(location.search.match(/t=(\\w+)/)||[])[1];
function st(){var e=document.querySelector('.y'),r=e&&e.getBoundingClientRect();return'in'+innerWidth+'x'+innerHeight+'_y'+(r?Math.round(r.left)+'~'+Math.round(r.right):'-')+'_sx'+Math.round(scrollX)+'_no'+((document.querySelector('.y-no')||{}).textContent||'-').replace(/ /g,'').replace('/','of')}
function put(w,s){q.push(T+'_'+Math.round(performance.now()-t0)+'_'+w+'_'+s)}
addEventListener('pointerup',function(e){if(e.target.closest('.vs')){t0=performance.now();put('UP',st())}},true);
addEventListener('resize',function(){put('resize',st())},true);if(window.visualViewport)visualViewport.addEventListener('resize',function(){put('vvresize',st())});
(function f(){var n=performance.now(),s=st();if(t0&&n-pr>150)put('GAP'+Math.round(n-pr),s);else if(s!==last&&t0)put('f',s);last=s;pr=n;requestAnimationFrame(f)})();
setInterval(function(){if(q.length){fetch('/k?'+q.splice(0,8).join('__')).catch(function(){})}},300)})()</script>'''
i=s.index('</head>'); open('/tmp/kp/page/osoi/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
U="http://localhost:8000/osoi/?t=ehon"; go os_ehon "turn landscape;at 2;swipe up;at 1.5;tap any 絵本;at 0.3;at 0.8;at 6"
U="http://localhost:8000/osoi/?t=hon"; go os_hon "turn landscape;at 2;swipe up;at 1.5;tap any 本;at 0.3;at 0.8;at 6"
grep -o '/k?[^ ]*' /tmp/http.txt | sed 's#/k?##; s#__#\n#g' >> "$O/log.txt"; U="$U0"
