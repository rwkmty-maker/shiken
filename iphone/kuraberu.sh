# 調べ物（2026-12-31）：直す前（page/old）と直した後（page/ja）のページで、同じ所を押し比べる。記録の仕掛け（_kiroku.sh）の有り無しも分ける。n＝新しい、o＝前、k＝記録あり
. ./_kiroku.sh; mkdir -p /tmp/osu/old; python3 - <<'P'
s=open('/tmp/osu/ja/index.html',encoding='utf-8').read(); i=s.index('<script>(()=>{const Q='); j=s.index('</script>',i)+9; o=open('/tmp/kp/page/old/index.html',encoding='utf-8').read(); open('/tmp/osu/old/index.html','w',encoding='utf-8').write(o.replace('<head>','<head>'+s[i:j],1))
P
T="tap any 本;at 3;at 0.1"
for r in 1 2; do
  for x in "n 8000 ja" "o 8000 old" "nk 8124 ja" "ok 8124 old"; do set -- $x; xcrun simctl terminate $ID com.apple.mobilesafari 2>/dev/null; sleep 3; U="http://localhost:$2/$3/?$1$r"; WAIT=25; go $1$r "$T"; [ $2 = 8124 ] && kiroku $1$r; done
done
