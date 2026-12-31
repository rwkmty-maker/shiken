#!/bin/bash
# iPhone の試験機を起動し、U のページを Safari で開いて、ボタンを1つずつ本当にタップする（GitHub の Mac の機械から。Mac でも動く）。結果は out/（画像と log.txt）
mkdir -p out; O=$PWD/out; cd "$(dirname "$0")"
# IOS=26：macos-15 の機械で、iOS 26 の試験機を使う（macos-26 の機械が空かない時。2026-12-30）。その版の Xcode も要る
[ -z "$IOS" ] || { X=$(ls -d /Applications/Xcode_"$IOS"*.app | sort -V | tail -1); [ -n "$X" ] || exit 1; export DEVELOPER_DIR=$X/Contents/Developer; }
{ sw_vers -productVersion; xcodebuild -version | head -1; } | tee "$O/log.txt"
# 機械：DEV（例 "iPhone 17"、"iPhone SE (3rd generation)"、"iPad (A16)"）。その名前の機械が無ければ作る。OS=macos-15 の時は、入っている中で一番古い iOS、ほかは一番新しい iOS
read ID NAME < <(xcrun simctl list -j | DEV="${DEV:-iPhone 17}" python3 -c "
import json,os,subprocess,sys
d=json.load(sys.stdin); want=os.environ['DEV']; v=lambda r:[int(x) for x in r['version'].split('.')]
rs=sorted([r for r in d['runtimes'] if r['isAvailable'] and r['name'].startswith('iOS')],key=v); I=os.environ.get('IOS'); rs=[r for r in rs if not I or r['version'].split('.')[0]==I]; r=rs[0 if os.environ.get('OS')=='macos-15' and not I else -1]
x=[x for x in d['devices'].get(r['identifier'],[]) if x['name']==want]
if x: u=x[0]['udid']
else:
    t=[t for t in d['devicetypes'] if t['name']==want]
    if not t: sys.exit('この名前の機械は無い：'+want+'。在る物：'+', '.join(t['name'] for t in d['devicetypes'] if 'iPhone' in t['name'] or 'iPad' in t['name']))
    u=subprocess.run(['xcrun','simctl','create',want,t[0]['identifier'],r['identifier']],capture_output=True,text=True,check=True).stdout.strip()
print(u,'iOS'+r['version']+'_'+want.replace(' ','_'))")
[ -n "$ID" ] || exit 1; echo "$NAME $U" | tee -a "$O/log.txt"
okiru() { xcrun simctl boot $ID; perl -e 'alarm 300; exec @ARGV' xcrun simctl bootstatus $ID > /tmp/boot.txt 2>&1 || { tail -3 /tmp/boot.txt; echo "試験機が5分で起動しない（機械の側）" | tee -a "$O/log.txt"; exit 1; }; }   # ふつう1〜3分
okiru; xcrun simctl spawn $ID defaults write -g AppleLanguages -array ja-JP; xcrun simctl spawn $ID defaults write -g AppleLocale -string ja_JP; xcrun simctl shutdown $ID; okiru   # 日本の人の iPhone と同じ言語に
which xcodegen >/dev/null || brew install xcodegen >/dev/null 2>&1
xcodegen generate -q; xcodebuild build-for-testing -project Tap.xcodeproj -scheme UI -destination "id=$ID" -derivedDataPath dd -quiet 2>&1 | tail -20
# 起動したての試験機は、裏の仕事で機械がいっぱいで、初めのページが60秒で「サーバが応答を停止しています」になる事がある（2026-12-31、iOS 26.5）。混み具合が下がるのを見てから始める（長くて6分）
for i in $(seq 36); do l=$(sysctl -n vm.loadavg | awk '{print int($2)}'); [ "$l" -lt 6 ] && break; sleep 10; done; echo "混み具合 ${l}、待った秒 $((i*10-10))" | tee -a "$O/log.txt"
go() { # 印 動きの並び（UI/t.swift の STEPS）
  xcrun simctl openurl $ID "$U"; sleep ${WAIT:-15}
  TEST_RUNNER_TAG=$1 TEST_RUNNER_STEPS="$2" TEST_RUNNER_OUT=$O xcodebuild test-without-building -project Tap.xcodeproj -scheme UI -destination "id=$ID" -derivedDataPath dd -only-testing:UI/T 2>&1 | tee /tmp/xt.txt | grep -E "KEKKA|error: -" | cut -c1-900 | tee -a "$O/log.txt"; [ ${PIPESTATUS[0]} = 0 ] && return; DAME="$DAME $1"
  grep -q KEKKA /tmp/xt.txt || { echo "台本が1行も動かずに終わった（$1）。xcodebuild の終わりの所："; grep -vE "^ *$|^    (export|cd) " /tmp/xt.txt | tail -12 | cut -c1-400; } | tee -a "$O/log.txt"; }   # DAME：だめだった組（押す物が無い・Safari が起動しない など）
for K in ${KIND:-hyouji r339}; do . ./$K.sh; done   # 動きの並び（iphone/<名前>.sh。空白で区切って、いくつでも）
for f in "$O"/*.png; do sips -Z ${PX:-1100} "$f" >/dev/null; done
[ -z "$DAME" ] || { echo "だめだった組：$DAME（上の「無い」か error の行。写真は撮れた所まで在る）" | tee -a "$O/log.txt"; exit 1; }
