# 調べ物（rev.340）：iPhone を横にした時、全画面に重ねた物（position:fixed;inset:0）が画面の左右の端まで届くのは、どの書き方か
#   前の作りは「開いた後に viewport-fit=cover を足す」。iOS 26 は右の端に届かず左へずれ、iOS 18 は左右とも届かないのに env(safe-area-inset-*) だけ入った（写真で見つけた）
#   v＝a 前の作り（横の時だけ足す）／ b 開いた時に縦でも足す／ c 初めから付けておく／ d 足した後に倍率の字も変える／ e meta を作り直す／ f 開いた時に縦でも足し（b と同じ）、横に巻かれたままなら戻す（scrollTo(0,…)）／ g 足さずに、重ねた物を外へ広げる
#   2026-12-29 の結果（iPhone 17 Pro・iOS 26）：a・d・e は、横に −62 巻かれたまま（scrollX=-62。触った場所と部品の場所の数字が62ずれる）。b は、縦で開いてから横にすれば正しい・横で開くと a と同じ。c はどちらも正しい
#   画面の下の端（0.92）を押すと閉じる（指定を戻した後、元のページが元どおりか）。ページが測った値は /k?… を取りに行く形でサーバーの記録（/tmp/http.txt）に残し、最後に log.txt へ写す
P=/tmp/kp/page; U0="$U"; mkdir -p $P/hashi; cat > $P/hashi/index.html <<'H'
<!DOCTYPE html><html lang=ja><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>hashi</title>
<style>html,body{margin:0;background:#eef0eb}body{min-height:3000px;font:16px/1.5 sans-serif}#p{position:fixed;visibility:hidden;padding:env(safe-area-inset-top,0) env(safe-area-inset-right,0) env(safe-area-inset-bottom,0) env(safe-area-inset-left,0)}
#y{position:fixed;inset:0;z-index:9;color:#fff;background:linear-gradient(90deg,#c22 0 12px,#15332d 12px calc(50% - 1px),#fff calc(50% - 1px) calc(50% + 1px),#15332d calc(50% + 1px) calc(100% - 12px),#25c calc(100% - 12px))}#y pre{margin:20px 90px;font:11px/1.35 monospace;white-space:pre-wrap}</style>
<button style="width:100%;height:100vh;font:14px/1.3 monospace">open</button><div id=p></div>
<script>var V=(location.search.match(/v=(\w)/)||[])[1],q=(location.search.match(/q=(\w+)/)||[])[1],M=document.querySelector('meta[name=viewport]'),B=M.content,C=B+',viewport-fit=cover',L=matchMedia('(orientation:landscape)'),y=null,n=0,t0=performance.now();
if(V=='c')M.content=C;
function rep(w){var r=y?y.getBoundingClientRect():{left:0,right:0,top:0,bottom:0},s=getComputedStyle(document.getElementById('p')),v=visualViewport,a=[V,q,w,'t'+Math.round(performance.now()-t0),'in'+innerWidth+'x'+innerHeight,'cl'+document.documentElement.clientWidth,'vv'+Math.round(v.width)+'@'+Math.round(v.offsetLeft)+','+Math.round(v.pageLeft),'sc'+screen.width+'x'+screen.height,'y'+[r.left,r.top,r.right,r.bottom].map(Math.round),'env'+[s.paddingLeft,s.paddingTop,s.paddingRight,s.paddingBottom].map(parseFloat),'sx'+Math.round(scrollX)+','+Math.round(scrollY)].join('_');new Image().src='/k?'+(++n)+'_'+a;if(y)y.firstChild.textContent+=a+'\n';else document.querySelector('button').innerText+='\n'+a}
function kaeru(){if(!y)return;var on=V=='b'||V=='c'||V=='f'||(V!='g'&&L.matches),w=on?C:B;if(V=='c')return;if(V=='g'){var d=L.matches?Math.max(0,(Math.max(screen.width,screen.height)-innerWidth)/2):0;y.style.left=y.style.right=-d+'px';return}
if(M.content==w)return;if(V=='e'){var m=document.createElement('meta');m.name='viewport';m.content=w;M.replaceWith(m);M=m}else M.content=w;if(V=='d')requestAnimationFrame(function(){M.content=w.replace('scale=1','scale=1.001')});}
function naosu(e){if(V=='f'&&y&&scrollX)  {rep('naosu_'+e.type);scrollTo(0,scrollY)}}addEventListener('resize',naosu);addEventListener('scroll',naosu);visualViewport.addEventListener('resize',naosu);visualViewport.addEventListener('scroll',naosu);
document.querySelector('button').onclick=function(){y=document.createElement('div');y.id='y';y.appendChild(document.createElement('pre'));document.body.appendChild(y);kaeru();rep('open');[100,600,1500,3000].forEach(function(t){setTimeout(function(){rep('a'+t)},t)});y.addEventListener('pointerdown',function(e){if(e.clientY>innerHeight*.85){y.remove();y=null;M.content=B;n+=100;rep('close');[100,1500].forEach(function(t){setTimeout(function(){rep('c'+t)},t)});return}rep('DOWN'+Math.round(e.clientX)+','+Math.round(e.clientY)+'sx'+Math.round(e.screenX))})};
L.addEventListener('change',function(){kaeru();rep('turn');[600,1800].forEach(function(t){setTimeout(function(){rep('u'+t)},t)})});addEventListener('resize',function(){if(V=='g')kaeru();rep('resize')});</script>
H
for v in ${V:-f g b}; do
  U="http://localhost:8000/hashi/?v=$v&q=yoko"; WAIT=4 go hy_$v "turn landscape;at 2;point 0.5 0.6;at 3.5;point 0.25 0.6;at 0.6;swipe up;at 1.8;point 0.5 0.92;at 2;turn portrait;at 1.5"
  U="http://localhost:8000/hashi/?v=$v&q=tate"; WAIT=4 go ht_$v "point 0.5 0.5;at 1;turn landscape;at 3;point 0.25 0.6;at 0.6;point 0.5 0.92;at 2;turn portrait;at 1.5"
done
grep -o '/k?[^ ]*' /tmp/http.txt >> "$O/log.txt"; U="$U0"
