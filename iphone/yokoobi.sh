# 横向きの iPhone で、上の端のボタンが押せるか（2026-12-31）。Safari が棒を隠している時、上の端 30〜50px は「棒を出す所」に使われ、押した（click）が来ない（src/pdfui.js の osu で直した）。
# 帯は5秒で隠れるので、名前で探さずに、場所ですぐ押す。場所は iPhone 17（874×402）の物。Safari のタブは1つだけにしておく（2つ以上あると、横で棒が隠れない）
. ./_kiroku.sh
U="http://localhost:8124/ja/?y"; M="point 0.134 0.89;at 0.5"; E="at 1;point 0.8 0.6;at 5.6"
# 初めに、Safari の「再読み込み」を押す（初めの1回は、遅い試験機で時間切れになっている事がある）。次の1回（point 0.5 0.55）は、何も無い所を押しておく（Safari を起動した直後の1回目のタップは、click が来ない事がある）
# 読む画面：共有（真ん中・下の方・上の方の高さ）→ 印刷 → 言語 → 絵本 → 元のページ。その後、元のページの上の端のボタン（共有・小窓の1行目・本）
WAIT=60; go y "point 0.72 0.934;at 12;point 0.5 0.55;at 2;tap any 本;at 3;swipe left;at 1.6;turn landscape;at 3;$M;point 0.294 0.07;$E;$M;point 0.294 0.1;$E;$M;point 0.294 0.035;$E;$M;point 0.33 0.07;$E;$M;point 0.93 0.07;at 1.5;point 0.4 0.6;at 5.6;$M;point 0.177 0.07;at 4;$M;point 0.05 0.07;at 3;point 0.09 0.19;at 1;point 0.09 0.05;at 0.7;point 0.8 0.6;at 1"; kiroku y
