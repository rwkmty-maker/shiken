# 横向きの iPhone で、上の端のボタンが押せるか（2026-12-31）。**iPhone 17（iOS 26）だけで流す**（iPhone 16 では Safari の棒が残り、場所が合わず、棒のボタンを押してしまう。2027-01-01）。Safari が棒を隠している時、上の端 30〜50px は「棒を出す所」に使われ、押した（click）が来ない（src/pdfui.js の osu で直した）。
# 帯は3秒で隠れるので、名前で探さずに、場所ですぐ押す。場所は iPhone 17（874×402）の物。Safari のタブは1つだけにしておく（2つ以上あると、横で棒が隠れない）
. ./_kiroku.sh
U="http://localhost:8124/ja/?y"; M="point 0.134 0.89;at 0.5"; E="at 1;point 0.8 0.6;at 5.6"
# 初めの1回（point 0.5 0.55）は、何も無い所を押しておく（Safari を起動した直後の1回目のタップは、click が来ない事がある）
# 読む画面：共有 → 印刷 → 言語 → 絵本 → 元のページ。その後、元のページの上の端のボタン（共有・小窓の1行目・本）。上から14px の所（0.035）は、Safari が自分の棒を出して、ページには何も届かない（2026-12-31、iOS 26.5）
go y "yomikomi 本;point 0.5 0.55;at 2;tap any 本;at 3;swipe left;at 1.6;turn landscape;at 3;$M;point 0.294 0.07;$E;$M;point 0.33 0.07;$E;$M;point 0.86 0.07;at 1.5;point 0.4 0.6;at 5.6;$M;point 0.229 0.07;at 5;$M;point 0.112 0.07;at 3;tap any 共有;at 1;point 0.8 0.6;at 1;tap any 絵本;at 5"; kiroku y
