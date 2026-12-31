# 調べ物（rev.341、2026-12-31）：iPhone 17（iOS 26.5）のプレビューで、絵本を見せている時に「English」を押しても切り替わらなかった（iPhone 16 の iOS 18.5 では切り替わる。同じ帯の3つの絵は、iOS 26 でも効く）。どこで・いつ効かないか：元のページ → 絵本を開いた直後 → 下へ動かした後 → 横。iPhone 17（幅 402）用の場所
QL=0; . ./ql.sh
goq ql6 /tmp/kp/page/ja/index.html "at 25;yoko 340 日本語;at 3;yoko 266 日本語;at 3;yoko 146 日本語;at 3;yoko 340 日本語;at 3;yoko 266 日本語;at 3;swipe up;at 2;yoko 340 日本語;at 3;yoko 340 日本語;at 3;yoko 266 日本語;at 3;turn landscape;at 4;yoko 765 日本語;at 3;yoko 690 日本語;at 3"
