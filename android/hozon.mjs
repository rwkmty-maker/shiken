// 画像の保存（KIND=hozon）：本と絵本の全ページを保存し、端末の中のファイルと、写真の一覧（MediaStore）の、撮った日時の順・入れた順を見る
export default async ({ p, W, shot, win, st, tap, menu, sh, mado }) => {
  const q = () => p.evaluate(() => (document.querySelector('.bub .gt') || {}).textContent), t0 = Date.now(), T = () => (Date.now() - t0) / 1000;
  await mado('.tools [data-k=share]', ['book.img', 'ehon.img']); shot('mado'); await tap('.bub .go'); await W(8000); shot('hozon1');
  const files = () => sh('adb shell ls -la /sdcard/Download/ 2>&1 | tail -80').toString();
  for (let i = 0; i < 40; i++) { const x = await q(), xml = sh('adb shell uiautomator dump /sdcard/u.xml >/dev/null 2>&1; adb shell cat /sdcard/u.xml').toString(), b = [...xml.matchAll(/text="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"/g)].filter(m => /^(Allow|Download|Continue|許可|ダウンロード)$/.test(m[1])); console.log(T(), x, files().split('\n').filter(l => /jpg/.test(l)).length, '枚', b.map(m => m[1]));
    if (b.length) { shot('kyoka'); const m = b[b.length - 1]; sh(`adb shell input tap ${(+m[2] + +m[4]) / 2} ${(+m[3] + +m[5]) / 2}`); } if (x === undefined && !b.length) break; await W(5000); }
  await W(15000); shot('ato'); await st('保存の後'); console.log(files()); sh('adb shell cmd media_scanner scan /sdcard/Download || true', { stdio: 'ignore' }); await W(4000);
  const c = o => sh(`adb shell "content query --uri content://media/external/images/media --projection _display_name:datetaken:date_added:date_modified --sort '${o}'"`).toString(); console.log('撮った日時の順\n' + c('datetaken')); console.log('入れた順\n' + c('_id').replace(/, date\S+/g, ''));
};
