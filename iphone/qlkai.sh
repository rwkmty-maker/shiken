# 調べ物（rev.341、2027-01-01）：iPhone 17（iOS 26.5）のプレビューで、絵本を2回なぞった後の「English」が、1回だけ効かなかった（qlgengo.sh の7回は全部効いた）。押す直前に basho（読み上げの情報をページ全部から取る。重い）を動かしていたのが違い。それが原因かを、同じ並びを何回も試して数える
# a：前と同じ（basho → tap）　b：basho 無し（tap）　c：basho 無し、なぞって 0.4秒後に場所で押す（人の速さ）　d：basho → 場所で押す
QL=0; . ./ql.sh
kai() { local s="at 25;yoko 146 日本語;at 4"; for i in 1 2 3 4; do s="$s;swipe up;at 2;swipe up;$2;at 3;yoko 266 日本語;at 3"; done; goq $1 /tmp/kp/page/ja/index.html "$s"; }
for k in 1 2; do
kai qa$k "at 2;basho 日本語;tap English"
kai qb$k "at 2;tap English"
kai qc$k "at 0.4;yoko 340 日本語"
kai qd$k "at 2;basho 日本語;yoko 340 日本語"
done
