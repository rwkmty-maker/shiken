# 29言語の、中央に寄せた行の全部（冒頭・題・格言・支援の枠など、折込も開いて）が、本当に真ん中にあるかを、試験機の Safari の中で測る（rev.340）。
# 測り方はページ自身と同じ（src/script.js の INK-START〜INK-END。okuru.sh が iphone/ink.js に写す）。右から左の言語（ar）は測れない。縦と横で1回ずつ。結果は out/chuuou.txt
U0="$U"
P=/tmp/kp/page; mkdir -p $P/chuuou; INK=$PWD/ink.js python3 - <<'PY'
import os
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read(); ink=open(os.environ['INK'],encoding='utf-8').read()
js='''<script>addEventListener('load',function(){var d=document,Z=function(t){return new Promise(function(r){setTimeout(r,t)})},M=(function(){'''+ink+''';return inkMeasure})();
function log(x){return fetch('/CHUU?'+encodeURIComponent(innerWidth+'x'+innerHeight+' '+x)).catch(function(){})}
async function all(){await Z(9000);var ls=[].map.call(d.querySelectorAll('input[name=lang]'),function(i){return i.id}).filter(function(x){return x!=='L-ar'});
 for(var k=0;k<ls.length;k++){d.getElementById(ls[k]).click();await Z(700);var m=d.querySelector('main.cur:not([hidden])');[].forEach.call(d.querySelectorAll('main'),function(x){if(getComputedStyle(x).display!=='none')m=x});
  [].forEach.call(m.querySelectorAll('details'),function(x){x.open=true});await d.fonts.ready;await Z(900);
  var n=0,bad=[];for(var t=0;t<2;t++){var r=M(m);n=r.length;r.forEach(function(x){if(Math.abs(x.dx)>1)bad.push(t+' '+x.tag+' '+x.dx+' '+x.text.slice(0,30))});await Z(300)}
  var g=[].filter.call(m.querySelectorAll('.lede .s,h1'),function(e){var q=[].map.call(e.querySelectorAll('.k'),function(c){return c.getBoundingClientRect()});return q.length===2&&Math.abs(q[0].top-q[1].top)<4&&[].some.call(e.querySelectorAll('.k'),function(c,i){return i&&c.querySelector('.ic')&&c.querySelector('.ic').getBoundingClientRect().left<q[0].right-20})}).length;
  await log(m.id+' '+n+'行 外れ '+bad.length+' 重なり '+g+' '+JSON.stringify(bad.slice(0,8)))}
 await log('END')}
all();var W=innerWidth;addEventListener('resize',function(){if(innerWidth!==W){W=innerWidth;all()}})})</script>'''
i=s.rindex('</body>'); open('/tmp/kp/page/chuuou/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
U="http://localhost:8000/chuuou/"; go chuuou "at 130;turn landscape;at 130;turn portrait;at 1"   # 29言語で約90秒。機械が遅い時の余裕を足した（足りないと、最後の言語を測っている途中で向きが変わり、外れに見える）
python3 -c "
import re,urllib.parse
for l in open('/tmp/http.txt',encoding='utf-8',errors='replace'):
    m=re.search(r'GET /CHUU\?(\S+)',l)
    if m: print(urllib.parse.unquote(m.group(1)))" | tee "$O/chuuou.txt" | cut -c1-300
U="$U0"   # 次の並びは、元のページから
