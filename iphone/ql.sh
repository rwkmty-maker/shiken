# 受け取った html を iPhone・iPad で開いた時の、script の動かないプレビュー（クイックルック。メール・LINE・「ファイル」と同じ部品）で、どう見えて、何が押せるか（rev.341）。run.sh から
goq() { # 印 ファイル 動きの並び（UI/ql.swift）
  TEST_RUNNER_TAG=$1 TEST_RUNNER_FILE=$2 TEST_RUNNER_STEPS="$3" TEST_RUNNER_OUT=$O xcodebuild test-without-building -project Tap.xcodeproj -scheme UI -destination "id=$ID" -derivedDataPath dd -only-testing:UI/Q 2>&1 | tee /tmp/xt.txt | grep -E "KEKKA|error: -" | cut -c1-2500 | tee -a "$O/log.txt"
  grep -q "TEST EXECUTE SUCCEEDED" /tmp/xt.txt || { DAME="$DAME $1"; grep -vE "^ *$|^    (export|cd) " /tmp/xt.txt | tail -12 | cut -c1-400 | tee -a "$O/log.txt"; }; }
for q in ${QL:-1 2}; do case $q in
1) goq ql1 "$PWD/shirabe/ql1.html" "at 6;tree;tap 絵本;at 2;tap 元の頁;at 2;tap 下へ;at 2;mae;swipe down;swipe down;swipe down;tap サイト;at 3;mae;tree;at 4" ;;
2) goq ql2 /tmp/kp/page/ja/index.html "at 4;at 12;at 25;tree" ;;
esac; done
