// 印刷だけを確かめる（KIND=insatsu）。印刷の窓が出ている間と、戻った時の知らせの順番も残す
export default async ({ p, W, shot, win, st, tap, menu, sh }) => {
  await p.evaluate(keep => { const t0 = performance.now(), L = m => console.warn('知らせ', m, Math.round(performance.now() - t0), document.visibilityState, document.hasFocus(), 'kami=' + !!document.getElementById('kami'));
    if (keep) addEventListener('afterprint', e => { L('afterprint を止めた'); e.stopImmediatePropagation(); }, true);
    for (const t of ['beforeprint', 'afterprint', 'blur', 'focus', 'pagehide', 'pageshow', 'resize']) addEventListener(t, () => L(t)); for (const t of ['visibilitychange', 'freeze', 'resume']) document.addEventListener(t, () => L(t)); const q = window.print; window.print = function () { L('print を呼ぶ'); q.call(window); L('print から戻った'); }; }, process.env.KEEP === '1');
  const made = async (n, t) => { for (let i = 0; i < 150 && !/print/i.test(win()); i++) await W(1000); console.log(n, win()); await W(t); shot(n); };
  await tap('.tools [data-k=pdf]'); await W(4000); await menu(); await tap('.y-ks .ib:nth-child(2)'); await W(900); await tap('.bub .go'); await made('hon', 45000);
  sh('adb shell input swipe 270 1000 270 300 300'); await W(4000); shot('hon_shita'); sh('adb shell input keyevent 4'); await W(6000); await st('本の印刷をやめた後'); shot('hon_ato'); console.log('kami', await p.evaluate(() => !!document.getElementById('kami')));
  await menu(); await tap('.y .vs button:nth-child(1)'); await W(2500); await tap('.tools [data-k=print]'); await W(1500); await p.evaluate(() => document.querySelectorAll('.bub input').forEach(c => c.click())); await W(500); await tap('.bub .go'); await made('ehon', 45000); sh('adb shell input swipe 270 1000 270 300 300'); await W(4000); shot('ehon_shita');
  sh('adb shell input keyevent 4'); await W(6000); console.log('kami', await p.evaluate(() => !!document.getElementById('kami'))); shot('ehon_ato');
};
