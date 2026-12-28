# 調べ物（rev.340）：読む画面の言語のボタン（見える札の上に、透明な select）を押した時、iOS 26 で白い四角にならない書き方はどれか
P=/tmp/kp/page; U0="$U"; mkdir -p $P/sel; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>addEventListener('DOMContentLoaded',function(){var V=(location.search.match(/v=(\\w)/)||[])[1],st=document.createElement('style');st.textContent={a:'',b:'.y .y-lang{opacity:1!important;color:transparent!important;background:transparent!important}',c:'.y .y-lang{opacity:.01!important}',d:'.y .y-lang{opacity:1!important;color:transparent!important;background:#15332d01!important;border-radius:12px}'}[V];document.head.appendChild(st)})</script>'''
i=s.index('</head>'); open('/tmp/kp/page/sel/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
for v in a b c d; do U="http://localhost:8000/sel/?v=$v"; go sel_$v "tap any 本;at 5;maybe button メニュー;tap any Language;at 0.2;at 0.7;at 1.5;at 3"; done; U="$U0"
