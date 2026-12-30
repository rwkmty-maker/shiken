#!/bin/bash
# iPhone の試験機を起動し、U のページを Safari で開いて、ボタンを1つずつ本当にタップする（GitHub の Mac の機械から。Mac でも動く）。結果は out/（画像と log.txt）
mkdir -p out; O=$PWD/out; cd "$(dirname "$0")"
{ sw_vers -productVersion; xcodebuild -version | head -1; } | tee "$O/log.txt"
# 機械：DEV（例 "iPhone 17"、"iPhone SE (3rd generation)"、"iPad (A16)"）。その名前の機械が無ければ作る。OS=macos-15 の時は、入っている中で一番古い iOS、ほかは一番新しい iOS
read ID NAME < <(xcrun simctl list -j | DEV="${DEV:-iPhone 17}" python3 -c "
import json,os,subprocess,sys
d=json.load(sys.stdin); want=os.environ['DEV']; v=lambda r:[int(x) for x in r['version'].split('.')]
rs=sorted([r for r in d['runtimes'] if r['isAvailable'] and r['name'].startswith('iOS')],key=v); r=rs[0 if os.environ.get('OS')=='macos-15' else -1]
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
go() { # 印 動きの並び（UI/t.swift の STEPS）
  xcrun simctl openurl $ID "$U"; sleep ${WAIT:-15}
  TEST_RUNNER_TAG=$1 TEST_RUNNER_STEPS="$2" TEST_RUNNER_OUT=$O xcodebuild test-without-building -project Tap.xcodeproj -scheme UI -destination "id=$ID" -derivedDataPath dd 2>&1 | grep -E "KEKKA|error: -" | cut -c1-900 | tee -a "$O/log.txt"; [ ${PIPESTATUS[0]} = 0 ] || DAME="$DAME $1"; }   # DAME：だめだった組（押す物が無い・Safari が起動しない など）
for K in ${KIND:-hyouji r339}; do . ./$K.sh; done   # 動きの並び（iphone/<名前>.sh。空白で区切って、いくつでも）
for f in "$O"/*.png; do sips -Z ${PX:-1100} "$f" >/dev/null; done
[ -z "$DAME" ] || { echo "だめだった組：$DAME（上の「無い」か error の行。写真は撮れた所まで在る）" | tee -a "$O/log.txt"; exit 1; }
