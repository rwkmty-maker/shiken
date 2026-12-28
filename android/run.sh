#!/bin/bash
# Android の試験機の Chrome で U を開き、t.mjs の並びで触って撮る（.github/workflows/android.yml から）。結果は out/
mkdir -p out; adb root; sleep 3; adb wait-for-device
adb shell 'echo "_ --disable-fre --no-default-browser-check --no-first-run" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
adb shell dumpsys package com.android.chrome | grep -m1 versionName | tee out/log.txt; adb shell getprop ro.build.version.release | tee -a out/log.txt
adb shell settings put system accelerometer_rotation 0; adb shell settings put system user_rotation 0
adb shell wm size 540x1200; adb shell wm density 210; adb shell settings put global hide_error_dialogs 1; for a in com.google.android.apps.messaging com.google.android.googlequicksearchbox com.google.android.youtube; do adb shell pm disable-user --user 0 $a; done; sleep 40   # CSS の大きさは同じ（411×914）まま、描く点を4分の1に（2コアの機械では、画面の係が固まった）。起動の後の忙しさが収まるのを待つ
adb shell pm grant com.android.chrome android.permission.POST_NOTIFICATIONS; adb shell settings put secure immersive_mode_confirmations confirmed   # 初めての時だけ出る案内2つ（お知らせの許可・全画面の説明）を、読んだ後の状態に
adb reverse tcp:8000 tcp:8000   # http://localhost:8000/ を、機械の中の配る所へ（iphone/page.sh）
adb shell am force-stop com.android.chrome; adb shell am start -W -a android.intent.action.VIEW -d "$U" com.android.chrome; for i in $(seq 90); do adb shell cat /proc/net/unix | grep -q chrome_devtools_remote && break; sleep 2; done; echo "Chrome の口が開くまで $((i*2)) 秒" | tee -a out/log.txt; adb exec-out screencap -p > out/00_hajime.png; sleep 25; adb exec-out screencap -p > out/00_hajime2.png
adb forward tcp:9222 localabstract:chrome_devtools_remote; node android/t.mjs 2>&1 | tee -a out/log.txt
