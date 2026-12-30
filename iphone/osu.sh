# 調べ物（2026-12-30）：「本」「絵本」のボタンを押した事が、ページに届いて、本当に開くか。届いた知らせ（触れた・離れた・クリック・開いた）を、ページから配る所へ送って log.txt に残す
#   iPad で1度だけ、押したのに開かなかった（元のページのまま）ため。前半は Safari を毎回起動し直す（KAI 回）、後半は開いたまま、閉じて押し直す
PG=/tmp/kp/page/ja/index.html; rm -rf /tmp/osu; mkdir -p /tmp/osu/ja; python3 - "$PG" <<'P'
import sys; s=open(sys.argv[1],encoding='utf-8').read(); a='<head>'; assert s.count(a)==1
j='''<script>(()=>{const Q=location.search,n=(k,x)=>{new Image().src='/S?'+encodeURIComponent([Q,Math.round(performance.now()),k,x||''].join(' '))};
for(const k of ['touchstart','touchend','touchcancel','pointerdown','pointerup','pointercancel','mouseover','mousedown','click'])addEventListener(k,e=>{const b=e.target.closest&&e.target.closest('button,a,input');n(k,(b?(b.getAttribute('aria-label')||b.textContent).slice(0,20):e.target.nodeName)+(k=='click'?' '+Math.round(e.clientX)+','+Math.round(e.clientY):''))},{capture:true,passive:true});
for(const k of ['DOMContentLoaded','load','pageshow','pagehide','popstate','error','blur','focus'])addEventListener(k,e=>n(k,e.message));document.addEventListener('visibilitychange',()=>n('vis',document.visibilityState));
let c='';new MutationObserver(()=>{const h=document.documentElement.className;if(h!==c){c=h;n('html',h)}}).observe(document.documentElement,{attributes:true,attributeFilter:['class']})})()</script>'''
open('/tmp/osu/ja/index.html','w',encoding='utf-8').write(s.replace(a,a+j))
P
( cd /tmp/osu && python3 -m http.server 8124 >/dev/null 2>/tmp/osu.txt & ); sleep 1; WAIT=${WAIT:-15}
kiroku() { python3 -c "
import re,urllib.parse
for m in re.finditer(r'GET /S\?(\S+)',open('/tmp/osu.txt').read()): print('S',urllib.parse.unquote(m.group(1)))" | grep "^S ?$1 " | cut -c1-160 >> "$O/log.txt"; }
for i in $(seq 1 ${KAI:-6}); do xcrun simctl terminate $ID com.apple.mobilesafari 2>/dev/null; sleep 2; U="http://localhost:8124/ja/?a$i"; go a$i "tap any 本;at 3;tap any オリジナル;at 2;tap any 絵本;at 3"; kiroku a$i; done
U="http://localhost:8124/ja/?b"; go b "$(for i in 1 2 3; do printf 'tap any 本;at 2.5;tap any オリジナル;at 1.5;tap any 絵本;at 2.5;tap any オリジナル;at 1.5;'; done)at 0.1"; kiroku b
