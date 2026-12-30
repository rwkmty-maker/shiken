// 読む画面の、飛ぶ・戻る・一覧・拡大（2026-12-30）。t.mjs から（KIND=tsukai）
export default async ({ p, c, W, shot, st, tap, swipe, turn, menu }) => {
  const no = async m => console.log(m, await p.evaluate(() => [document.querySelector('.y-no').textContent, document.querySelector('.y-back').hidden ? '' : '戻る ' + document.querySelector('.y-back').textContent, (document.querySelector('.y-book').getBoundingClientRect().height / document.querySelector('.y-book').offsetHeight).toFixed(2), document.querySelectorAll('.y-ip canvas').length].join(' ｜ ')));
  const pinch = async k => { const [w, h] = await p.evaluate(() => [innerWidth, innerHeight]); await c.send('Input.synthesizePinchGesture', { x: w / 2, y: h / 2, scaleFactor: k, relativeSpeed: 600, gestureSourceType: 'touch' }); };
  for (const k of ['pdf', 'ehon']) {
    if (k === 'pdf') await tap('.tools [data-k=pdf]'); else { await menu(); await tap('.y .vs button:nth-child(3)'); } await W(6000); await st(k); for (let i = 0; i < 2; i++) { await swipe(.8, .5, -.6, 0); await W(3000); } await no('2回めくる'); shot(k);
    await menu(); await tap('.y-no'); await W(6000); await no('一覧'); shot(k + '_ichiran'); await p.evaluate(() => document.querySelector('.y-ip[data-p="6"]').scrollIntoView({ block: 'center' })); await W(1500); await tap('.y-ip[data-p="6"]'); await W(5000); await no('飛ぶ'); shot(k + '_tobu'); await tap('.y-back'); await W(5000); await no('戻る');
    await pinch(2.4); await W(4000); await no('拡大'); shot(k + '_kakudai'); await swipe(.8, .5, -.6, 0); await W(2500); await swipe(.8, .5, -.6, 0); await W(5000); await no('拡大したまま次へ'); shot(k + '_kakudai_tsugi'); await pinch(.3); await W(2500); await no('元の大きさ');
    if (k === 'ehon') { await menu(); await tap('.y-zb'); await W(3000); await no('文に寄る'); shot(k + '_bun'); await c.send('Input.synthesizeTapGesture', await p.evaluate(() => ({ x: innerWidth * .9, y: innerHeight * .4, tapCount: 1, gestureSourceType: 'touch' }))); await W(4000); await no('次の文へ'); shot(k + '_bun_tsugi'); await pinch(.2); await W(2500); }
    turn(1); await W(5000); await st('横'); await pinch(2); await W(4000); await no('横で拡大'); shot(k + '_yoko'); await pinch(.3); await W(2500); turn(0); await W(5000); await no('縦'); shot(k + '_tate');
  }
  console.log('画面を点けたまま', await p.evaluate(() => 'wakeLock' in navigator));
};
