# 表示を全部見る（元のページ・本・絵本 × 縦・横・90度回した時、小窓・目次・言語）。日本語のページの、読み上げ名で押す
go a_ue "at 1;tap link ページの末尾へ;at 2.5;tap link ページの先頭へ;at 2;tap any 共有;at 1;point 0.5 0.76;at 0.5;tap any 印刷;at 1;point 0.5 0.76;turn landscape;at 2.5;tap any 共有;at 1;point 0.8 0.9;tap link ページの末尾へ;at 2.5;turn portrait;at 2"
go b_hon "tap any 本;at 0.6;at 3;swipe left;at 1.8;maybe button メニュー;at 0.6;tap any 共有;at 1;point 0.5 0.76;at 0.5;maybe button メニュー;tap any 印刷;at 1;point 0.5 0.76;maybe button メニュー;tap button 目次;at 1.2;tap button 目次;swipe up;at 2;turn landscape;at 3;swipe left;at 1.8;maybe button メニュー;at 0.8;tap any 共有;at 1;point 0.9 0.6;swipe up;at 2;turn portrait;at 2.5;maybe button メニュー;tap any オリジナル;at 1.5"
go c_ehon "tap any 絵本;at 0.6;at 3;swipe left;at 2;tap any 共有;at 1;point 0.5 0.76;tap button 横にすると、大きく読めます;at 2.5;swipe up;at 2;naka maybe メニュー;at 0.8;naka any 共有;at 1;point 0.1 0.9;at 0.8;naka maybe メニュー;at 0.8;naka any 全画面;at 2;turn landscape;at 3;swipe left;at 2;swipe up;at 2;turn portrait;at 2.5"
# 帯は3秒で隠れるので、iPhone では、名前で探さずに（何秒もかかる）、場所ですぐ押す（2027-01-01）
case "$DEV" in iPad*) LG='maybe button メニュー;tap any Language';; *) LG='point 0.115 0.82;at 0.5;point 0.9 0.105';; esac
go d_yoko "turn landscape;at 2.5;tap any 絵本;at 3.5;swipe left;at 2;maybe button メニュー;at 0.8;tap any 本;at 3;swipe left;at 1.8;turn portrait;at 2.5;$LG;at 1.5"
