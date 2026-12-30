# 調べ物（2026-12-31）：横向きの iPhone で、「メニュー」で帯を出して、すぐ共有を押すと小窓が出るか。人が押す速さで（名前で探すと何秒もかかり、帯が5秒で隠れる）。場所は iPhone 17（874×402）の物
. ./_kiroku.sh
U="http://localhost:8124/ja/?y"; go y "tap any 本;at 3;swipe left;at 1.6;turn landscape;at 3;$(for i in 1 2 3 4; do printf 'point 0.134 0.89;at 0.5;point 0.294 0.07;at 1;point 0.8 0.6;at 5.6;'; done)at 0.1"; kiroku y
