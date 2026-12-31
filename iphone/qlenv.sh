# 調べ物（rev.341）：script の動かないプレビューで、題の棒の下の端（ページの見える所の上の端）を、CSS だけで知る方法があるか。env(safe-area-inset-top)・vh の4種類・貼り付く物・固定の物の場所を、縦・横、巻く前・後で書き出す。ql4＝ふつう、ql5＝viewport-fit=cover を <noscript> の中の meta で足した形
QL=0; . ./ql.sh
for q in ql4 ql5; do goq $q "$PWD/shirabe/$q.html" "at 5;basho Q;swipe up;swipe up;at 2;basho Q;tree;turn landscape;at 4;basho Q" ; done
