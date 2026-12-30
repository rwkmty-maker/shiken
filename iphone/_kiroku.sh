# 日本語のページに、届いた知らせ（触れた・離れた・クリック）と画面の印（読む画面の class・小窓の有り無し）を書き出す仕掛けを足して、8124 番で配る。kiroku <印> で log.txt に写す。osu.sh・yokoobi.sh から
PG=/tmp/kp/page/ja/index.html; rm -rf /tmp/osu; mkdir -p /tmp/osu/ja; python3 - "$PG" <<'P'
import sys; s=open(sys.argv[1],encoding='utf-8').read(); a='<head>'; assert s.count(a)==1
j='''<script>(()=>{const Q=location.search,n=(k,x)=>{new Image().src='/S?'+encodeURIComponent([Q,Math.round(performance.now()),k,x||''].join(' '))};
for(const k of ['touchstart','touchend','touchcancel','pointerdown','pointerup','pointercancel','mouseover','mousedown','click'])addEventListener(k,e=>{const b=e.target.closest&&e.target.closest('button,a,input');n(k,(b?(b.getAttribute('aria-label')||b.textContent).slice(0,20):e.target.nodeName+'.'+(e.target.className||''))+(e.clientX!==undefined?' '+Math.round(e.clientX)+','+Math.round(e.clientY):''))},{capture:true,passive:true});
for(const k of ['DOMContentLoaded','load','pageshow','pagehide','popstate','error','blur','focus'])addEventListener(k,e=>n(k,e.message));document.addEventListener('visibilitychange',()=>n('vis',document.visibilityState));
let c='';new MutationObserver(()=>{const y=document.querySelector('.y'),h=document.documentElement.className+' | '+(y?y.className:'')+(document.querySelector('.bub')?' | 小窓':'');if(h!==c){c=h;n('html',h)}}).observe(document.documentElement,{attributes:true,attributeFilter:['class'],childList:true,subtree:true})})()</script>'''
open('/tmp/osu/ja/index.html','w',encoding='utf-8').write(s.replace(a,a+j))
P
( cd /tmp/osu && python3 -m http.server 8124 >/dev/null 2>/tmp/osu.txt & ); sleep 1; WAIT=${WAIT:-15}
kiroku() { python3 -c "
import re,urllib.parse
for m in re.finditer(r'GET /S\?(\S+)',open('/tmp/osu.txt').read()): print('S',urllib.parse.unquote(m.group(1)))" | grep "^S ?$1 " | cut -c1-200 >> "$O/log.txt"; }
