# 調べ物（rev.340）：横のまま本・絵本を開いて閉じた時、読む画面が端まで広がる・元のページが元の幅に戻るまでに何ミリ秒かかるか。どこで止まっているか
#   ページの写しに、毎コマ（requestAnimationFrame）大きさを見て、変わった時と、150ミリ秒より長く止まった時だけ知らせる一行を足す
#   読み方：<押してからのミリ秒>_<何が>_in 窓の幅_y 読む画面の左右_sx 横の巻き_no ページの数字
P=/tmp/kp/page; U0="$U"; mkdir -p $P/osoi; python3 - <<'PY'
s=open('/tmp/kp/page/ja/index.html',encoding='utf-8',newline='').read()
js='''<script>(function(){var t0=0,last='',pr=0,q=[],T=(location.search.match(/t=(\\w+)/)||[])[1];
function st(){var e=document.querySelector('.y'),r=e&&e.getBoundingClientRect();return'in'+innerWidth+'x'+innerHeight+'_y'+(r?Math.round(r.left)+'~'+Math.round(r.right):'-')+'_sx'+Math.round(scrollX)+'_no'+((document.querySelector('.y-no')||{}).textContent||'-').replace(/ /g,'').replace('/','of')+(document.documentElement.classList.contains('yomu')?'_yomu':'')+(function(){var h=document.querySelector('main.cur h1'),b=h&&h.getBoundingClientRect();return b?'_h1:'+Math.round(b.left)+'~'+Math.round(b.right):''})()}
function put(w,s){q.push(T+'_'+Math.round(performance.now()-t0)+'_'+w+'_'+s)}
addEventListener('pointerup',function(e){if(e.target.closest('.vs')){t0=performance.now();put('UP',st())}},true);
addEventListener('resize',function(){put('resize',st())},true);if(window.visualViewport)visualViewport.addEventListener('resize',function(){put('vvresize',st())});
var A={};function wrap(o,k,nm){var f=o&&o[k];if(!f)return;o[k]=function(){var a=performance.now();try{return f.apply(this,arguments)}finally{A[nm]=(A[nm]||0)+performance.now()-a}}}
wrap(HTMLCanvasElement.prototype,'getContext','ctx');wrap(CanvasRenderingContext2D.prototype,'getImageData','gid');wrap(CanvasRenderingContext2D.prototype,'drawImage','dimg');wrap(CanvasRenderingContext2D.prototype,'fill','fill');wrap(HTMLElement.prototype,'focus','focus');
['compileShader','linkProgram','getProgramParameter','getShaderParameter','texImage2D','drawArrays','getError','bufferData','getAttribLocation','getUniformLocation'].forEach(function(k){wrap(window.WebGLRenderingContext&&WebGLRenderingContext.prototype,k,'gl');wrap(window.WebGL2RenderingContext&&WebGL2RenderingContext.prototype,k,'gl')});
wrap(window,'atob','atob');wrap(window.JSON,'parse','json');wrap(window.WebAssembly||{},'compile','wasm');
new MutationObserver(function(){if(t0)put('dom'+(document.querySelector('.yw')?'_yw':'')+(document.querySelector('.y')?'_y':''),st()+Object.keys(A).map(function(k){return'_'+k+Math.round(A[k])}).join(''))}).observe(document.documentElement,{childList:true,subtree:true});
(function f(){var n=performance.now(),s=st();if(t0&&n-pr>150)put('GAP'+Math.round(n-pr),s);else if(s!==last&&t0)put('f',s);last=s;pr=n;requestAnimationFrame(f)})();
setInterval(function(){if(q.length){fetch('/k?'+q.splice(0,8).join('__')).catch(function(){})}},300)})()</script>'''
i=s.index('</head>'); open('/tmp/kp/page/osoi/index.html','w',encoding='utf-8',newline='').write(s[:i]+js+s[i:])
PY
U="http://localhost:8000/osoi/?t=ehon"; go os_ehon "turn landscape;at 2;swipe up;at 1.5;tap any 絵本;at 0.3;at 0.8;at 6;maybe button メニュー;tap any オリジナル;at 0.1;at 2"
U="http://localhost:8000/osoi/?t=hon"; go os_hon "turn landscape;at 2;swipe up;at 1.5;tap any 本;at 0.3;at 0.8;at 6;maybe button メニュー;tap any オリジナル;at 0.1;at 2"
grep -o '/k?[^ ]*' /tmp/http.txt | sed 's#/k?##; s#__#\n#g' >> "$O/log.txt"; U="$U0"
