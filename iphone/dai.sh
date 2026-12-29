# 調べ物（rev.340）：iPhone を横に回した時、冒頭の題が「あなたで／はない。」と途中で折れる訳。題の中が書き変わるたびに、その時の幅を記録する（読み方：html＝<html> の箱の幅、h1＝題の箱の幅、fs＝題の字の大きさ、[…]＝固定した行）
P=/tmp/kp/page; U0="$U"; mkdir -p $P/dai; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>document.addEventListener('DOMContentLoaded',function(){var n=0,D=document,h=D.querySelector('main.cur h1')||D.querySelector('h1');
function W(e){return Math.round(e.getBoundingClientRect().width*10)/10}
function rep(w){var a=[w,'t'+Math.round(performance.now()),'in'+innerWidth+'x'+innerHeight,'vv'+Math.round(visualViewport.width),'cl'+D.documentElement.clientWidth,'html'+W(D.documentElement),'body'+W(D.body),'h1'+W(h),'par'+W(h.parentElement),'fs'+getComputedStyle(h).fontSize,'rem'+getComputedStyle(D.documentElement).fontSize,'br'+h.querySelectorAll('.icb').length,'one'+h.hasAttribute('data-one'),'['+[].map.call(h.querySelectorAll('.k'),function(k){return W(k)+':'+[].map.call(k.querySelectorAll('.ic'),function(x){return x.textContent+W(x)}).join('+')}).join('|')+']'].join('_');new Image().src='/k?'+(++n)+'_'+encodeURIComponent(a)}
rep('dcl');['resize','orientationchange','load'].forEach(function(e){addEventListener(e,function(){rep(e)})});D.addEventListener('haba',function(){rep('haba')});
new MutationObserver(function(){rep('mut')}).observe(h,{childList:true,subtree:true,attributes:true});new ResizeObserver(function(){rep('ro')}).observe(D.documentElement);new ResizeObserver(function(){rep('roh1')}).observe(h);
[1000,3000].forEach(function(t){setTimeout(function(){rep('at'+t)},t)});addEventListener('scroll',function(){clearTimeout(window.__s);window.__s=setTimeout(function(){rep('scroll')},300)})})</script>'''
i=s.index('</head>'); open('/tmp/kp/page/dai/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
U="http://localhost:8000/dai/"; go dai_t "at 1;turn landscape;at 2;swipe up;at 2;turn portrait;at 2;turn landscape;at 2"
python3 -c "
import re,urllib.parse
for l in open('/tmp/http.txt',encoding='utf-8',errors='replace'):
    m=re.search(r'GET /k\?(\S+)',l)
    if m: print('DAI',urllib.parse.unquote(m.group(1)))" >> "$O/log.txt"; U="$U0"
