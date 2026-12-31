# 受け取った html を iPhone・iPad で開いた時の、script の動かないプレビュー（クイックルック。メール・LINE・「ファイル」と同じ部品）で、どう見えて、何が押せるか（rev.341）。run.sh から
goq() { # 印 ファイル 動きの並び（UI/ql.swift）。QL=「1 2」で、小さいページ（1）と、開くだけ（2）
  echo "$1 の前の混み具合 $(sysctl -n vm.loadavg | awk '{print int($2)}')" | tee -a "$O/log.txt"   # 100 を超える時の1組目だけ、押した事がまれに失われる（2026-12-31・2027-01-01、2回。札はどれでも。ページの不具合ではない）
  TEST_RUNNER_TAG=$1 TEST_RUNNER_FILE=$2 TEST_RUNNER_STEPS="$3" TEST_RUNNER_OUT=$O xcodebuild test-without-building -project Tap.xcodeproj -scheme UI -destination "id=$ID" -derivedDataPath dd -only-testing:UI/Q 2>&1 | tee /tmp/xt.txt | grep -E "KEKKA|error: -" | cut -c1-2500 | tee -a "$O/log.txt"
  grep -q "TEST EXECUTE SUCCEEDED" /tmp/xt.txt || { DAME="$DAME $1"; grep -vE "^ *$|^    (export|cd) " /tmp/xt.txt | tail -12 | cut -c1-400 | tee -a "$O/log.txt"; }; }
# 3：本物のページで、絵本の札 → 下へ → 帯が題の棒の下に残っているか、そこで言語・元のページ・絵本 → 横にして、見開きの左右の帯で、言語・元のページ・絵本。札には読み上げ名が無いので、同じ高さの「日本語」「English」を目印に、左からの pt で押す
case "$DEV" in iPad*) A=68 B=168 C=249 D=350;; *) A=47 B=146 C=94 D=184;; esac
for q in ${QL:-3}; do case $q in
1) goq ql1 "$PWD/shirabe/ql1.html" "at 6;tree;tap 絵本;at 2;tap 元の頁;at 2;tap 下へ;at 2;mae;swipe down;swipe down;swipe down;tap サイト;at 3;mae;tree;at 4" ;;
2) goq ql2 /tmp/kp/page/ja/index.html "at 4;at 12;at 25;tree" ;;
3) goq ql3 /tmp/kp/page/ja/index.html "at 25;basho 日本語;yoko $B 日本語;at 4;swipe up;at 2;swipe up;at 2;basho 日本語;tap English;at 3;swipe up;at 2;yoko $A English;at 3;yoko $B English;at 3;swipe up;at 1;turn landscape;at 4;swipe up;at 2;basho 日本語;tap 日本語;at 3;yoko $C 日本語;at 3;yoko $D 日本語;at 3;swipe up;at 2;swipe up;at 2" ;;
esac; done
