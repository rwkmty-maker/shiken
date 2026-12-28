# 調べ物（2026-12-24、rev.338 の前）：横向きの Safari の帯は、なぞると消えるか・印刷の窓を出す方法はどれか。小さなページ（shirabe/t.html）を、この機械の中で配って開く。run.sh から
( cd shirabe && python3 -m http.server 8123 >/dev/null 2>&1 & ); H=http://localhost:8123; WAIT=5
U=$H/t.html?1; go tate "log;at 1;swipe up;at 1.5;log;swipe up;at 1.5;log;turn landscape;at 2.5;log;swipe up;at 1.5;log;swipe up;at 1.5;log;swipe left;at 1;log;turn portrait;at 2;log"
for i in 2 3 4 5; do xcrun simctl openurl $ID "$H/t.html?$i"; sleep 3; done
U=$H/t.html?6; go yoko "turn landscape;at 2.5;log;swipe up;at 0.4;at 1.5;log;swipe down;at 1.5;log;swipe up;at 1.5;log;point 0.5 0.5;at 1.5;log"
for k in ppage popen popen2 pframe pimg pshare plong; do U=$H/t.html?$k; go $k "tap button $k;at 6;log;tree;esc;at 2;log"; done
