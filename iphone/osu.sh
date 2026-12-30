# 調べ物（2026-12-30）：「本」「絵本」のボタンを押した事が、ページに届いて、本当に開くか。届いた知らせ（触れた・離れた・クリック・開いた）を、ページから配る所へ送って log.txt に残す
#   iPad で1度だけ、押したのに開かなかった（元のページのまま）ため。前半は Safari を毎回起動し直す（KAI 回）、後半は開いたまま、閉じて押し直す
. ./_kiroku.sh
for i in $(seq 1 ${KAI:-6}); do xcrun simctl terminate $ID com.apple.mobilesafari 2>/dev/null; sleep 2; U="http://localhost:8124/ja/?a$i"; go a$i "tap any 本;at 3;tap any オリジナル;at 2;tap any 絵本;at 3"; kiroku a$i; done
U="http://localhost:8124/ja/?b"; go b "$(for i in 1 2 3; do printf 'tap any 本;at 2.5;tap any オリジナル;at 1.5;tap any 絵本;at 2.5;tap any オリジナル;at 1.5;'; done)at 0.1"; kiroku b
