# 調べ物（rev.340）：iPadOS 18 の Safari で、元のページの冒頭の3つの文が崩れる。字の位置を、変わるたびに書き出す。直し方の候補も並べて試す
U0="$U"
P=/tmp/kp/page; mkdir -p $P/lede; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>(function(){var V=(location.search.match(/v=(\\w)/)||[])[1]||'a',n=0,T0=Date.now(),last='';
var css={a:'',b:'.v2 .lede .s{text-wrap:wrap!important}',c:'.v2 .lede,.v2 .lede .s{text-wrap:wrap!important}',d:'.v2 .lede .k{display:inline!important;white-space:nowrap}',e:'.v2 .hero .lede .s{animation:none!important}',f:'#ja.v2 .lede{word-break:keep-all!important}'}[V];
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
function R(r){return [r.left,r.top,r.width].map(function(x){return Math.round(x*10)/10})}
function look(why){var o=[].map.call(document.querySelectorAll('#ja .lede .s'),function(s,i){return [R(s.getBoundingClientRect()),[].map.call(s.querySelectorAll('.k'),function(k){var c=k.querySelector('.ic'),q=[];
 if(!i){var w=document.createTreeWalker(k,4),t,r=document.createRange();while((t=w.nextNode()))for(var j=0;j<t.data.length;j++){r.setStart(t,j);r.setEnd(t,j+1);var z=r.getClientRects();q.push(z.length?[Math.round(z[0].left),Math.round(z[0].top),z.length]:0)}}
 return [R(k.getBoundingClientRect()),c?c.style.left:'-',q]})]});
 var x=JSON.stringify(o);if(x===last)return;last=x;fetch('/LOG?'+V+'.'+(n++)+'.'+(Date.now()-T0)+'.'+why+'.'+document.fonts.status+'.'+innerWidth+'x'+innerHeight+'.'+document.documentElement.className+'.'+encodeURIComponent(x)).catch(function(){})}
document.addEventListener('DOMContentLoaded',function(){look('dcl');new MutationObserver(function(){look('mut')}).observe(document.querySelector('#ja .lede'),{childList:true,subtree:true,attributes:true})});
setInterval(function(){look('int')},250);document.fonts.addEventListener('loadingdone',function(){look('font')});document.fonts.ready.then(function(){look('ready')})})()</script>'''
i=s.index('</head>'); open('/tmp/kp/page/lede/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
for v in a b c d e f; do U="http://localhost:8000/lede/?v=$v"; go lede_$v "at 6;tap button 共有;at 1;point 0.5 0.76;at 1.5"; done
U="http://localhost:8000/ja/"; go moto "at 1;at 7"
python3 -c "
import re,urllib.parse
for l in open('/tmp/http.txt',encoding='utf-8',errors='replace'):
    m=re.search(r'GET /LOG\?(\S+)',l)
    if m: print(urllib.parse.unquote(m.group(1)))" > "$O/lede.txt"; wc -l "$O/lede.txt"
U="$U0"   # 次の並びは、元のページから
