import json, os, re, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = sys.argv[1:]
BR = A[0] if A and A[0] in ('chromium', 'webkit', 'firefox') else 'chromium'
A = [a for a in A if a != BR]
DIR = os.path.abspath(A[0]) if A and '/' in A[0] else f'{H}/.build/full'
LANGS = [a for a in A if '/' not in a] or ['ja', 'ar']
PROB = []
JS = "\nwindow.__ = { t: {}, P: {} };\n__.sono = (type, id, x, y, ts) => { const el = type === 'pointerdown' ? document.elementFromPoint(x, y) : __.t[id]; if (type === 'pointerdown') __.t[id] = el && el.closest('.y-stage') && !el.closest('.y-turn,.y-up') ? el.closest('.y-stage') : el; if (!el) return;   /* 指を置いた後の知らせは、つかんだ物（紙の置き場）に届く：本物の setPointerCapture と同じ */ const first = type === 'pointerdown' ? !Object.keys(__.P).length : !!(__.P[id] && __.P[id].f); if (type === 'pointerdown') __.P[id] = { f: first };\n  const v = new PointerEvent(type, { bubbles: true, cancelable: true, composed: true, pointerId: id + 50, pointerType: 'touch', isPrimary: first, clientX: x, clientY: y, button: type === 'pointermove' ? -1 : 0, buttons: type === 'pointerup' ? 0 : 1 }); if (ts) Object.defineProperty(v, 'timeStamp', { value: ts }); el.dispatchEvent(v);\n  if (type === 'pointerup') { delete __.P[id]; if (__.moved !== true && el.closest('button')) el.closest('button').dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1, clientX: x, clientY: y })); } };\n__.kami = () => { const y = document.querySelector('.y'), b = y.querySelector('.y-book'), q0 = new DOMMatrix(getComputedStyle(b).transform), m = [0, q0.e, q0.f, q0.a], st = y.querySelector('.y-stage').getBoundingClientRect(), f = [...y.querySelectorAll('.y-s')].filter(e => !e.hasAttribute('data-e') && e.querySelector('canvas')).map(e => { const r = e.getBoundingClientRect(), c = e.querySelector('canvas'), k = e.querySelector('.y-k canvas'), q = k && k.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, cw: c.width, k: k && { x: q.left, y: q.top, w: q.width, h: q.height, cw: k.width, ch: k.height } }; });\n  return { x: +m[1], y: +m[2], z: +m[3], st: [st.left, st.top, st.width, st.height], f, no: y.querySelector('.y-no').textContent, zm: y.classList.contains('zm'), im: y.classList.contains('im'), sh: y.classList.contains('sh'), gl: !y.querySelector('.y-gl').hidden, wait: y.querySelector('.y-wait').classList.contains('on'), dp: devicePixelRatio }; };\n0;\n"

def bun(L, k):
    js = 'const {docOf,rt}=require(process.argv[1]);global.Path2D=class{moveTo(){}lineTo(){}bezierCurveTo(){}quadraticCurveTo(){}closePath(){}rect(){}addPath(){}};const {R,T}=rt(docOf(process.argv[2])),L=process.argv[3],k=process.argv[4],D=R.egaku().open(L,k),o={};\n      for(let i=0;i<D.n;i++){const [w,h]=D.size(i);for(const x of w<h?[[0,1]]:[[0,.5],[.5,1]]){const b=D.bun(i,x[0],x[1]);if(b)(o[i]=o[i]||[]).push({...b,x})}}console.log(JSON.stringify(o))'
    return json.loads(subprocess.run(['node', '-e', js, f'{H}/tools/allin/node_page.cjs', f'{DIR}/{L}/index.html', L, k], capture_output=True, text=True, check=True).stdout)

class Yubi:

    def __init__(s, g, br):
        s.g, s.br, s.P = (g, br, {})
        s.c = g.context.new_cdp_session(g) if br == 'chromium' else None

    def _cdp(s, t, P=None, ts=None):
        s.c.send('Input.dispatchTouchEvent', {'type': t, 'timestamp': ts or time.time(), 'touchPoints': [{'x': x, 'y': y, 'id': i, 'radiusX': 8, 'radiusY': 8, 'force': 1} for i, (x, y) in (s.P if P is None else P).items()]})

    def oku(s, i, x, y):
        s.P[i] = (x, y)
        s.g.evaluate('__.moved=false') if s.br != 'chromium' else None
        s._cdp('touchStart') if s.c else s.g.evaluate('([i,x,y])=>__.sono("pointerdown",i,x,y)', [i, x, y])

    def ugokasu(s, m, ts=None):
        s.P.update(m)
        if s.c:
            s._cdp('touchMove', ts=ts)
        else:
            s.g.evaluate('(m)=>{__.moved=true;for(const [i,x,y] of m)__.sono("pointermove",i,x,y)}', [[i, *q] for i, q in m.items()])

    def hanasu(s, i, ts=None):
        x, y = s.P.pop(i)
        if s.c:
            s._cdp('touchEnd', {i: (x, y)} if s.P else {}, ts)
        else:
            s.g.evaluate('([i,x,y])=>__.sono("pointerup",i,x,y)', [i, x, y])

    def nazoru(s, a, b, ms=160, n=10, i=0, hold=0, up=True):
        if not s.c:
            s.P[i] = b
            s.g.evaluate("async ([i,a,b,ms,n,hold,up])=>{const W=t=>new Promise(r=>setTimeout(r,Math.max(0,t))),t0=performance.now();__.moved=true;__.sono('pointerdown',i,...a,t0);for(let k=1;k<=n;k++){await W(t0+ms*k/n-performance.now());__.sono('pointermove',i,a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n,t0+ms*k/n)}if(hold)await W(t0+ms+hold-performance.now());if(up)__.sono('pointerup',i,...b,t0+ms+hold)}", [i, list(a), list(b), ms, n, hold, up])
            if up:
                s.P.pop(i)
            return
        s.oku(i, *a)
        t0 = time.time()
        for k in range(1, n + 1):
            s.ugokasu({i: (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)}, t0 + ms / n * (k - 1) / 1000)
            w = ms / n * k / 1000 - (time.time() - t0)
            s.g.wait_for_timeout(max(0, w * 1000))
        if hold:
            s.g.wait_for_timeout(hold)
        if up:
            s.hanasu(i, t0 + (ms + hold) / 1000)

    def osu(s, x, y, kai=1):
        if not s.c:
            s.g.evaluate('async([x,y,q])=>{const t0=performance.now();__.moved=false;for(const [k,t] of q){await new Promise(r=>setTimeout(r,Math.max(0,t0+t-performance.now())));__.sono(k,0,x,y,t0+t)}}', [x, y, [q for i in range(kai) for q in (['pointerdown', i * 120], ['pointerup', i * 120 + 30])]])
            return
        t0 = time.time()
        for i in range(kai):
            s.P[0] = (x, y)
            s.g.wait_for_timeout(max(0, (t0 + i * 0.12 - time.time()) * 1000))
            s._cdp('touchStart', ts=t0 + i * 0.12)
            s.g.wait_for_timeout(30)
            s.hanasu(0, t0 + i * 0.12 + 0.03)

def run(p):
    b = getattr(p, BR).launch()
    for L in LANGS:
        rtl = L == 'ar'
        D = -1 if rtl else 1
        for tag, w, h, k in (('横のスマホ', 844, 390, 'ehon'), ('縦のスマホ', 390, 760, 'ehon'), ('縦のスマホ', 390, 760, 'book'), ('タブレット', 1180, 760, 'book')):
            ctx = {'viewport': {'width': w, 'height': h}, 'device_scale_factor': 2}
            if BR != 'firefox':
                ctx.update(has_touch=True, is_mobile=True)
            ctx['screen'] = {'width': w, 'height': h}
            if BR != 'firefox':
                ctx['user_agent'] = {'chromium': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36', 'webkit': 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'}[BR]
            c = b.new_context(**ctx)
            g = c.new_page()
            er = []
            g.on('pageerror', lambda e: er.append(str(e)))
            g.add_init_script("for(const k of ['requestFullscreen','webkitRequestFullscreen','webkitRequestFullScreen'])Object.defineProperty(Element.prototype,k,{value:undefined,configurable:true})")
            g.goto(f"file://{DIR}/{L}/index.html#{('story' if k == 'ehon' else 'book')}")
            g.wait_for_selector('.y-s.on canvas', timeout=60000)
            g.evaluate(JS)
            Y = Yubi(g, BR)
            K = lambda: g.evaluate('__.kami()')
            BUN = bun(L, k)
            name = f'{BR} {L} {tag} {k}'

            def bad(*a):
                PROB.append((name, *a))
                print('  ×', name, *a, flush=True)

            def want(t, x, y, d=0):
                ok = abs(x - y) <= d if d else x == y
                if not ok:
                    bad(t, '：', x if not isinstance(x, float) else round(x, 2), f"（ほしい物 {y}{(' ±' + str(d) if d else '')}）")
                return ok

            def idle(ms=0):
                last = None
                n = 0
                for _ in range(200):
                    q = K()
                    s_ = (q['x'], q['y'], q['z'], q['no'], q['gl'], q['wait'])
                    n = n + 1 if s_ == last and (not q['gl']) and (not q['wait']) else 0
                    last = s_
                    if n >= 4:
                        break
                    g.wait_for_timeout(50)
                else:
                    bad('動きが止まらない')
                if ms:
                    g.wait_for_timeout(ms)
                return K()
            g.wait_for_timeout(2600)
            q = idle()
            N = q['no'].split(' / ')[1]
            sx, sy, sw, sh = q['st']
            cx, cy = (sx + sw / 2, sy + sh / 2)
            X = lambda u: cx + (u - 0.5) * sw * D
            nums = [q['no']]
            GL = g.evaluate("!!document.createElement('canvas').getContext('webgl')")

            def key(t):
                g.keyboard.press(t)
                idle()
            Y.osu(X(0.93), cy)
            idle()
            a1 = K()['no']
            key('Home')
            g.keyboard.press('PageDown')
            idle()
            a2 = K()['no']
            want('右の端を1回押す＝1枚', a1, a2)
            Y.osu(X(0.07), cy)
            idle()
            want('左の端を1回押す＝1枚戻る', K()['no'], nums[0])
            key('PageDown')
            key('PageDown')
            base = K()['no']
            key('PageDown')
            nxt = K()['no']
            key('PageUp')
            Y.nazoru((X(0.97), cy), (X(0.55), cy), 140)
            idle()
            want('画面の端（矢印の所）からなぞる＝1枚だけ', K()['no'], nxt)
            Y.nazoru((X(0.03), cy), (X(0.45), cy), 140)
            idle()
            want('反対の端からなぞる＝1枚戻る', K()['no'], base)
            Y.nazoru((X(0.8), cy), (X(0.72), cy), 300, hold=200)
            idle()
            want('少し引いて放す＝戻る', K()['no'], base)
            Y.nazoru((X(0.85), cy), (X(0.35), cy), 200, up=False)
            g.wait_for_timeout(120)
            mid = K()
            want('引いている間は、めくれる紙が出ている', mid['gl'], GL)
            Y.oku(1, X(0.6), cy + 40)
            g.wait_for_timeout(60)
            q = K()
            want('2本目の指を置く＝めくるのをやめて元の所', (q['gl'], q['no']), (False, base))
            Y.hanasu(1)
            Y.hanasu(0)
            q = idle()
            want('その後', (q['no'], q['z']), (base, 1))
            Y.nazoru((X(0.95), cy), (X(0.4), cy), 70, 5)
            g.wait_for_timeout(30)
            Y.nazoru((X(0.12), cy), (X(0.97), cy), 120, 8)
            q = idle()
            want('めくれている途中で逆に引く＝元のページ', q['no'], base)
            for _ in range(3):
                Y.nazoru((X(0.95), cy), (X(0.35), cy), 70, 5)
                g.wait_for_timeout(110)
            q3 = idle()['no']
            key('Home')
            [key('PageDown') for _ in range(5)]
            want('続けて速く3回なぞる＝3枚', q3, K()['no'])
            key('PageUp')
            key('PageUp')
            key('PageUp')
            want('ページを戻した', K()['no'], base)

            def moto(pt, f):
                return ((pt[0] - f['x']) / f['w'], (pt[1] - f['y']) / f['h'])

            def zure(m, u, f):
                return (f['x'] + u[0] * f['w'] - m[0], f['y'] + u[1] * f['h'] - m[1])
            q = idle()
            f0 = q['f'][-1]
            p0 = (f0['x'] + f0['w'] * 0.45, f0['y'] + f0['h'] * 0.5)
            d0 = 30
            A0, B0 = ((p0[0] - d0, p0[1] - 10), (p0[0] + d0, p0[1] + 10))
            ua, ub = (moto(A0, f0), moto(B0, f0))
            Y.oku(0, *A0)
            Y.oku(1, *B0)
            worst = 0
            for i in range(1, 13):
                r = 1 + 1.6 * i / 12
                mx, my = (8 * i / 12, -6 * i / 12)
                A1 = (p0[0] - d0 * r + mx, p0[1] - 10 * r + my)
                B1 = (p0[0] + d0 * r + mx, p0[1] + 10 * r + my)
                Y.ugokasu({0: A1, 1: B1})
                g.wait_for_timeout(17)
            g.wait_for_timeout(50)
            q = K()
            f = q['f'][-1]
            ea, eb = (zure(A1, ua, f), zure(B1, ub, f))
            mx = max(map(abs, (*ea, *eb)))
            want('つまんで大きくした倍率', q['z'], 2.6, 0.05)
            soto = lambda q: any((abs(v) > 0 for v in ()))
            print(f'    {name} つまむ：指からのずれ {mx:.1f}px', flush=True)
            if mx > 26:
                bad('つまんでいる時、紙が指からずれる', round(mx, 1))
            x0 = K()
            Y.hanasu(1)
            g.wait_for_timeout(60)
            x1 = K()
            want('1本離しても、紙がとばない', abs(x1['x'] - x0['x']) + abs(x1['y'] - x0['y']), 0, 1.5)
            a = A1
            [Y.ugokasu({0: (a[0] - 4 * i, a[1] - 3 * i)}) or g.wait_for_timeout(16) for i in range(1, 11)]
            g.wait_for_timeout(120)
            x2 = K()
            if abs(x2['x'] - x1['x']) + abs(x2['y'] - x1['y']) < 10:
                bad('残りの指で動かせない', x1['x'], x2['x'])
            Y.hanasu(0)
            q = idle(500)
            want('倍率は残る', q['z'], 2.6, 0.05)
            try:
                g.wait_for_function("document.querySelector('.y-k canvas')", timeout=20000)
                q = idle()
            except Exception:
                pass
            for f in q['f']:
                vx0, vx1 = (max(f['x'], sx), min(f['x'] + f['w'], sx + sw))
                vy0, vy1 = (max(f['y'], sy), min(f['y'] + f['h'], sy + sh))
                if vx1 - vx0 < 6 or vy1 - vy0 < 6:
                    continue
                kk = f['k']
                if not kk:
                    bad('拡大した所が、細かく描かれていない', round(vx1 - vx0))
                    continue
                if kk['x'] > vx0 + 1 or kk['x'] + kk['w'] < vx1 - 1 or kk['y'] > vy0 + 1 or (kk['y'] + kk['h'] < vy1 - 1):
                    bad('細かく描いた所が、見えている所を覆っていない', kk, (vx0, vx1, vy0, vy1))
                if kk['cw'] / kk['w'] < q['dp'] * 0.97:
                    bad('細かさが足りない', round(kk['cw'] / kk['w'], 2), 'ほしい物', q['dp'])
            key('0')
            q = K()
            want('0 キーで元の大きさ', (q['z'], q['x'] if False else round(q['y'], 3), q['zm']), (1, 0, False))
            want('細かい絵も片付く', any((f['k'] for f in q['f'])), False)
            for t in '+++':
                g.keyboard.press(t)
            q = idle()
            want('＋を3回', q['z'], 1.3 ** 3, 0.02)
            Y.nazoru((cx - 60, cy), (cx + 40, cy), 300, 8, hold=200)
            idle()
            Y.nazoru((cx + 60, cy), (cx - 20, cy - 8), 90, 6)
            r0 = K()
            r1 = idle()
            if r1['x'] >= r0['x'] - 8:
                bad('放した後に滑らない', round(r0['x']), round(r1['x']))
            q = idle()
            fs = q['f']
            lo, hi = (min((f['x'] for f in fs)), max((f['x'] + f['w'] for f in fs)))
            if hi - lo > sw and (lo > sx + 25 or hi < sx + sw - 25):
                bad('止まった所が、端を越えている', round(lo), round(hi))
            for _ in range(6):
                g.keyboard.press('ArrowRight' if not rtl else 'ArrowLeft')
                g.wait_for_timeout(240)
            q = idle()
            e0 = q['x']
            Y.nazoru((X(0.6), cy), (X(0.6) - 60 * D, cy), 200, 10, up=False)
            g.wait_for_timeout(60)
            e1 = K()['x']
            mv = (e0 - e1) * D
            if not 8 < mv < 58:
                bad('端の手ごたえ（60px 引いて動く量）', round(mv, 1))
            Y.hanasu(0)
            q = idle()
            want('放すと端に戻る', q['x'], e0, 1.5)
            z0 = q['z']
            Y.nazoru((X(0.8), cy), (X(0.8) - min(230, sw * 0.7) * D, cy), 260, 12)
            q = idle()
            want('端を大きく越えて引く＝隣のページ、大きさはそのまま', (q['no'], round(q['z'], 3)), (nxt, round(z0, 3)))
            key('0')
            key('PageUp')
            for r_, want_z in ((7.5, 5), (0.45, 1)):
                f0 = idle()['f'][-1]
                d0 = 22 if r_ > 1 else 90
                m = (cx, cy)
                Y.oku(0, m[0] - d0, m[1])
                Y.oku(1, m[0] + d0, m[1])
                for i in range(1, 11):
                    t = 1 + (r_ - 1) * i / 10
                    Y.ugokasu({0: (m[0] - d0 * t, m[1]), 1: (m[0] + d0 * t, m[1])})
                    g.wait_for_timeout(16)
                g.wait_for_timeout(40)
                z = K()['z']
                if r_ > 1 and (not (5 < z < 6.2 or sw < 340)):
                    bad('5倍より大きくつまんだ時の手ごたえ', round(z, 2))
                if r_ < 1 and (not 0.75 < z < 0.98):
                    bad('1倍より小さくつまんだ時の手ごたえ', round(z, 2))
                Y.hanasu(1)
                Y.hanasu(0)
                q = idle()
                want(f'{r_}倍につまんで放す', q['z'], want_z)
                if want_z == 1:
                    want('ずれが残らない', (round(q['y'], 2), q['zm']), (0, False))
                key('0')
            f0 = idle()['f'][-1]
            pt = (cx + 10 * D, cy - 20)
            u = moto(pt, f0)
            Y.osu(*pt, 2)
            q = idle()
            want('2回押し', q['z'], 2.2, 0.01)
            e = zure(pt, u, q['f'][-1])
            print(f'    {name} 2回押し：押した所のずれ {max(map(abs, e)):.1f}px', flush=True)
            Y.osu(*pt, 2)
            q = idle()
            want('もう一度で元へ', (q['z'], q['zm']), (1, False))
            f0 = q['f'][-1]
            nashi = lambda x: next(((x, cy + sh * v) for v in [j * 0.015 * m for j in range(28) for m in (1, -1)] if not g.evaluate("([x,y])=>!!document.elementFromPoint(x,y).closest('a')", [x, cy + sh * v])), (x, cy))
            pt = nashi(f0['x'] + f0['w'] * 0.5)
            Y.oku(0, *pt)
            g.wait_for_timeout(500)
            q = idle()
            z = q['z']
            if z < 1.2:
                bad('長押しで大きくならない', z)
            Y.ugokasu({0: (pt[0], pt[1] - 14)})
            g.wait_for_timeout(20)
            Y.ugokasu({0: (pt[0], pt[1] - 40)})
            g.wait_for_timeout(60)
            q2 = K()
            f = q['f'][-1]
            pg = int(re.split('[–-]', q['no'].split(' / ')[0])[-1]) + (0 if k == 'ehon' else -1)
            B = [b for b in BUN.get(str(pg), []) if k == 'book' or b['x'][0] == 0.5]
            if B and (B[0]['x1'] - B[0]['x0']) * f['w'] <= sw * 0.97:
                l, r_ = (f['x'] + B[0]['x0'] * f['w'], f['x'] + B[0]['x1'] * f['w'])
                print(f'    {name} 長押し：文は {l - sx:.0f}〜{r_ - sx:.0f}（画面 0〜{sw:.0f}）', flush=True)
                if l < sx - 2 or r_ > sx + sw + 2:
                    bad('長押しした文が、画面の横からはみ出す', round(l - sx), round(r_ - sx), sw)
            if q2['f'][-1]['h'] > sh + 60 and abs(q2['y'] - q['y']) < 12:
                bad('長押しの後、指を置いたまま動かせない', q['y'], q2['y'])
            Y.hanasu(0)
            idle(400)
            g.screenshot(path=f'/tmp/w/r339/yubi_{BR}_{L}_{w}_{k}.png')
            Y.oku(0, *nashi(cx))
            g.wait_for_timeout(900)
            Y.hanasu(0)
            q = idle()
            want('もう一度長押しで元へ', (q['z'], q['zm']), (1, False))
            want('ページはそのまま', q['no'], base)
            if BR != 'webkit':
                g.evaluate("([x,y])=>{const s=document.elementFromPoint(x,y);for(let i=0;i<40;i++)s.dispatchEvent(new WheelEvent('wheel',{bubbles:true,cancelable:true,ctrlKey:true,deltaY:-1.98,clientX:x,clientY:y}))}", [cx, cy])
                want('ゆっくり広げる（1.02倍を40回）', idle()['z'], 2.2, 0.1)
                key('0')
            if not g.evaluate("!!document.querySelector('.y-s a')"):
                for t in '+++':
                    g.keyboard.press(t)
                idle()
                s0 = K()['sh']
                Y.nazoru((cx + 70, cy), (cx - 40, cy), 80, 6)
                g.wait_for_timeout(40)
                Y.osu(*nashi(cx))
                q = idle()
                want('滑っている紙に触れて止める', (q['sh'], q['no']), (s0, base)) if s0 == K()['sh'] or q['sh'] != s0 else None
            Y.oku(0, cx - 90, cy)
            Y.oku(1, cx + 90, cy)
            for i in range(1, 9):
                Y.ugokasu({0: (cx - 90 + 8 * i, cy), 1: (cx + 90 - 8 * i, cy)})
                g.wait_for_timeout(16)
            Y.hanasu(1)
            Y.hanasu(0)
            g.wait_for_timeout(90)
            Y.nazoru((X(0.9), cy), (X(0.3), cy), 110, 6)
            q = idle()
            want('つまんで戻した、すぐ後のなぞり', (q['z'], q['no']), (1, nxt))
            if er:
                bad('誤り', er[:3])
            print(f'{name}：終わり（長押し {z:.2f} 倍）', flush=True)
            c.close()
        c = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=2, **{'has_touch': True} if BR != 'firefox' else {})
        g = c.new_page()
        g.goto(f'file://{DIR}/{L}/index.html')
        g.wait_for_timeout(1500)
        g.evaluate(JS)
        g.click('.tools [data-k=ehon]')
        g.wait_for_selector('.y-stage')
        g.wait_for_timeout(150)
        Y = Yubi(g, BR)
        for _ in range(3):
            Y.nazoru((422 + 330 * D, 200), (422 - 200 * D, 200), 80, 5)
            g.wait_for_timeout(60)
        try:
            g.wait_for_function("document.querySelector('.y-no').textContent==='3 / 10'", timeout=25000)
        except Exception:
            PROB.append((f'{BR} {L}', '開いたすぐ後に3回なぞる＝3枚', g.inner_text('.y-no')))
            print('  ×', PROB[-1], flush=True)
        c.close()
    b.close()
if __name__ == '__main__':
    with sync_playwright() as p:
        run(p)
    print('PROBLEMS', len(PROB))
    [print('  ', *x) for x in PROB]
    sys.exit(bool(PROB))
