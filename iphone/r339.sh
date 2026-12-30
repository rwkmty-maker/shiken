# ふつうの確かめ（rev.339 の画面）。左上の共有・印刷は「小窓を出すボタン」（aria-haspopup）なので、iPhone では button でなく any で探す。小窓の中の実行のボタンは button。日本語のページの、読み上げ名で押す（i18n/pdf_ui.json）。run.sh から
go hon "at 0;tree;tap any 本;at 3;swipe left;at 1.6;maybe button メニュー;at 0.8;tap any 印刷;at 1;point 0.5 0.76;at 0.8;turn landscape;at 2.5;maybe button メニュー;at 0.8;tap any 共有;at 1;turn portrait;at 2;point 0.5 0.76;at 0.8;maybe button メニュー;at 0.8;tap any オリジナル;at 1.5"
for i in 1 2 3; do xcrun simctl openurl $ID "$U?$i"; sleep 6; done   # タブを増やす（横向きの Safari に、タブの列が出る）
go ehon "tap any 絵本;at 3;swipe left;at 1.8;tap button 横にすると、大きく読めます;at 2.5;tap button メニュー;at 0.8;tap any 共有;at 1;point 0.5 0.76;at 0.8"
go shashin "tap any 共有;at 1;tap any 全部入りhtml;tap any 心の正体(画像);tap any 絵本(画像);at 0.6;tap button 共有;at 5;at 45;tree;maybe button 画像 ✓;at 4;sheet Save |を保存|@0.39,0.89;at 3;allow;at 20;app com.apple.mobileslideshow;at 6;at 9"
python3 - "$HOME/Library/Developer/CoreSimulator/Devices/$ID/data/Media/PhotoData/Photos.sqlite" <<'P' | tee -a "$O/log.txt"   # 「写真」の中の並び：撮った日時の順と、足した順
import sqlite3,sys
c=sqlite3.connect(f'file:{sys.argv[1]}?mode=ro',uri=True)
r=c.execute("select b.ZORIGINALFILENAME,datetime(a.ZDATECREATED+978307200,'unixepoch','localtime'),a.ZADDEDDATE,a.Z_PK from ZASSET a join ZADDITIONALASSETATTRIBUTES b on b.ZASSET=a.Z_PK order by a.ZADDEDDATE desc,a.Z_PK desc limit 52").fetchall()[::-1]; r.sort(key=lambda x:x[1])   # 名前は iOS が付け直すので、新しく足した52枚を見る
print('写真',len(r),'枚'); print('撮った日時の順',[(x[0],x[1]) for x in r]); print('足した順',[x[0] for x in sorted(r,key=lambda x:(x[2],x[3]))])
P
go insatsu "tap any 印刷;at 1;tap any 絵本;at 0.5;tap button 印刷;at 6;at 25;tree;esc;at 2"
