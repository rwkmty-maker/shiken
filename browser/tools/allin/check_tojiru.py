import os, sys, urllib.parse
from playwright.sync_api import sync_playwright
F = os.environ.get('FULL') or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.build/full')
U = f'file://{F}/ja/index.html'
BRS = (sys.argv[1] if len(sys.argv) > 1 else 'chromium,webkit,firefox').split(',')
PROB = []
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
NOFS = 'for(const k of ["requestFullscreen","webkitRequestFullscreen","webkitRequestFullScreen"])delete Element.prototype[k]'
ST = "() => { const h = document.documentElement, r = document.querySelector('main.cur h1').getBoundingClientRect(); return { cls: h.className, y: Math.round(scrollY), vp: document.querySelector('meta[name=viewport]').content, h1: [r.left, r.top, r.width, r.height].map(Math.round) }; }"
ACT = 'document.activeElement.dataset.k || document.activeElement.tagName'

def bad(*a):
    PROB.append(a)
    print('  ×', *a, flush=True)

def onaji(t, a, b):
    if a != b:
        bad(t, '開く前', a, '後', b)
with sync_playwright() as p:
    for br in BRS:
        b = getattr(p, br).launch()
        mob = {} if br == 'firefox' else {'is_mobile': True}
        for name, o in (('PC', dict(viewport=dict(width=1280, height=800))), ('iPhone 縦', dict(viewport=dict(width=393, height=659), screen=dict(width=393, height=852), has_touch=True, user_agent=UA, **mob)), ('iPhone 横', dict(viewport=dict(width=852, height=393), screen=dict(width=852, height=393), has_touch=True, user_agent=UA, **mob))):
            c = b.new_context(**o)
            er = []
            if name != 'PC':
                c.add_init_script(NOFS)
            g = c.new_page()
            g.on('pageerror', lambda e: er.append(str(e)))
            g.on('console', lambda m: er.append(m.text) if m.type == 'error' else None)
            g.goto(U)
            g.wait_for_timeout(1500)
            g.evaluate('scrollTo(0,300)')
            g.wait_for_timeout(300)
            mae = g.evaluate(ST)
            t = f'{br} {name}'
            for k in ('ehon', 'pdf'):
                g.evaluate(f"(b => {{ b.focus({{ preventScroll: true }}); b.click(); }})(document.querySelector('.tools [data-k={k}]'))")
                g.wait_for_selector('.y .on canvas', timeout=30000)
                g.wait_for_timeout(300)
                if 'yomu' not in g.evaluate(ST)['cls']:
                    bad(t, k, '開いている間の印 yomu が無い')
                g.evaluate('history.back()' if k == 'ehon' else "document.querySelector('.y .vs button').click()")
                g.wait_for_timeout(700)
                onaji(f'{t} {k} 閉じた後', mae, g.evaluate(ST))
                if g.evaluate(ACT) != k:
                    bad(t, k, '閉じた後、選んでいる所が押したボタンでない', g.evaluate(ACT))
            g.evaluate("(b => { b.focus({ preventScroll: true }); b.click(); document.querySelector('.yw').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true })); })(document.querySelector('.tools [data-k=pdf]'))")
            g.wait_for_timeout(1200)
            onaji(f'{t} 待ちをやめた後', mae, g.evaluate(ST))
            if g.evaluate("!!document.querySelector('.y,.yw')"):
                bad(t, '待ちをやめたのに、読む画面が出た')
            g.evaluate("(b => { b.click(); document.querySelector('.yw').click(); })(document.querySelector('.tools [data-k=pdf]'))")
            g.wait_for_timeout(2500)
            if not g.evaluate("!!document.querySelector('.y .on canvas')"):
                bad(t, '「本」を2度続けて押すと、開かない')
            g.keyboard.press('Escape')
            g.wait_for_timeout(700)
            onaji(f'{t} 2度押しで開いて閉じた後', mae, g.evaluate(ST))
            if er:
                bad(t, 'エラー', er[:3])
            c.close()

        def dasu(r):
            q = urllib.parse.urlparse(r.request.url).path
            f = F + q + ('index.html' if q.endswith('/') else '')
            r.fulfill(path=f, content_type='text/html; charset=utf-8') if os.path.isfile(f) and f.endswith('.html') else r.abort()
        c = b.new_context(viewport=dict(width=1280, height=800), locale='ja-JP')
        c.route('**/*', dasu)
        g = c.new_page()
        O = 'https://jpnyui.pages.dev'
        g.goto(O + '/ja/')
        g.wait_for_timeout(1500)
        g.click('.tools [data-k=pdf]')
        g.wait_for_selector('.y .on canvas', timeout=30000)
        g.select_option('.y-lang', 'en')
        g.wait_for_timeout(1500)
        a1 = g.evaluate('location.pathname+location.hash')
        g.click('.y .vs button')
        g.wait_for_timeout(1200)
        a2 = [g.evaluate('location.pathname+location.hash'), g.evaluate("document.querySelector('input[name=lang]:checked').id"), g.evaluate("!!document.querySelector('.y')")]
        print(f'{br} サイト：開いている間 {a1} → 閉じた後 {a2}')
        if a1 != '/en/#book' or a2 != ['/en/', 'L-en', False]:
            bad(br, '言語を変えて閉じた後のアドレスが、中身の言語と違う', a1, a2)
        g.goto('about:blank')
        g.goto(O + '/ja/#book')
        g.wait_for_selector('.y .on canvas', timeout=30000)
        g.wait_for_timeout(500)
        g.click('.y .vs button')
        g.wait_for_timeout(1200)
        if g.evaluate("!!document.querySelector('.y,.yw')") or g.evaluate('location.hash'):
            bad(br, '/ja/#book で来て閉じたのに、また開く', g.evaluate('location.href'))
        c.close()
        if br == 'chromium':
            c = b.new_context(viewport=dict(width=734, height=393), screen=dict(width=852, height=393), has_touch=True, is_mobile=True, user_agent=UA)
            c.add_init_script(NOFS + ';for(const [k,v] of [["width",852],["height",393]])Object.defineProperty(Screen.prototype,k,{get:()=>v})')
            g = c.new_page()
            s = c.new_cdp_session(g)
            g.goto(U)
            g.wait_for_timeout(1500)
            g.evaluate('scrollTo(0,300)')
            g.wait_for_timeout(300)
            mae = g.evaluate(ST)
            g.evaluate("() => { window.__k = []; let l = ''; (function f() { const h = document.documentElement, y = document.querySelector('.y'), w = document.querySelector('.yw'), t = document.querySelector('main.cur'), v = [innerWidth, y ? 'y' : '', w ? 'w' : '', getComputedStyle(t).visibility === 'visible' ? 'moto' : '', getComputedStyle(h).backgroundColor === 'rgb(21, 51, 45)' ? 'kurai' : ''].join(' '); if (v !== l) { l = v; __k.push(v + ' @' + Math.round(performance.now())); } requestAnimationFrame(f); })(); }")
            for n in (1, 2):
                g.evaluate("document.querySelector('.tools [data-k=pdf]').click()")
                g.wait_for_timeout(300)
                s.send('Emulation.setSafeAreaInsetsOverride', dict(insets=dict(left=59, right=59)))
                for w in (793, 852):
                    g.set_viewport_size(dict(width=w, height=393))
                    g.wait_for_timeout(60)
                g.wait_for_selector('.y .on canvas', timeout=30000)
                g.wait_for_timeout(300)
                r = g.evaluate("(r => [r.left, r.right])(document.querySelector('.y').getBoundingClientRect())")
                if r != [0, 852]:
                    bad('横の iPhone のまね', n, '読む画面が端まで無い', r)
                g.evaluate('history.back()')
                g.wait_for_timeout(300)
                for w in (793, 734):
                    g.set_viewport_size(dict(width=w, height=393))
                    g.wait_for_timeout(60)
                s.send('Emulation.setSafeAreaInsetsOverride', dict(insets=dict(left=0, right=0)))
                g.wait_for_timeout(700)
                onaji(f'横の iPhone のまね {n} 閉じた後', mae, g.evaluate(ST))
            for v in g.evaluate('__k'):
                w, *q = v.split(' @')[0].split(' ')
                if 'y' in q and int(w) != 852:
                    bad('横の iPhone のまね', '本が、幅が変わる前に並んだ', v)
                if 'moto' in q and int(w) != 734:
                    bad('横の iPhone のまね', '元のページが、幅が戻る前に見えた', v)
            print('  移り変わり：', ' → '.join(g.evaluate('__k')))
            c.close()
            c = b.new_context(viewport=dict(width=852, height=393), screen=dict(width=852, height=393), has_touch=True, is_mobile=True, user_agent=UA)
            c.add_init_script(NOFS)
            g = c.new_page()
            g.goto(U)
            g.wait_for_timeout(1800)
            g.evaluate("window.__c = []; addEventListener('click', e => { const q = e.target.closest('button,label'); if (q && e.target.tagName !== 'INPUT') __c.push(e.isTrusted ? 1 : 0); }, true)")

            def osu(q, ato, mise='', t=500):
                if mise and (not g.evaluate("document.querySelector('.y').classList.contains('sh')")):
                    g.touchscreen.tap(*naka('.y-mn'))
                    g.wait_for_timeout(400)
                x, y = naka(q)
                g.evaluate('__c.length = 0')
                g.touchscreen.tap(x, y)
                g.wait_for_timeout(t)
                r, n = (g.evaluate(ato), g.evaluate('__c'))
                if not r or n != [0] or y >= 60:
                    bad('横のスマホの上の端', q, f'高さ {y:.0f}', '効いた' if r else '効かない', '押した回数と作り（0＝こちらで作った）', n)
            naka = lambda q: g.evaluate('q => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }', q)
            L = "document.querySelector('input[name=lang]:checked').id"
            osu('.lang label[for=L-en]', L + " === 'L-en'")
            osu('.lang label[for=L-ja]', L + " === 'L-ja'")
            osu('.tools [data-k=ehon]', "!!document.querySelector('.y')", t=6000)
            osu('.y [aria-haspopup]', "!!document.querySelector('.bub')", 'm')
            g.touchscreen.tap(700, 300)
            g.wait_for_timeout(300)
            osu('.y .vs button', "!document.querySelector('.y')", 'm', 1200)
            c.close()
        c = b.new_context(viewport=dict(width=1280, height=800))
        c.add_init_script('const B = history.back.bind(history); history.back = () => setTimeout(B, 400)')
        g = c.new_page()
        g.goto(U)
        g.wait_for_timeout(1500)
        A = "[!!document.querySelector('.y .on canvas'), location.hash]"
        hiraku = lambda k: (g.evaluate(f"document.querySelector('.tools [data-k={k}]').click()"), g.wait_for_selector('.y .on canvas', timeout=30000))
        tojiru = lambda: g.evaluate("document.querySelector('.y .vs button').click()")
        hiraku('ehon')
        tojiru()
        hiraku('pdf')
        g.wait_for_timeout(1000)
        r = [g.evaluate(A)]
        g.go_back()
        g.wait_for_timeout(700)
        r.append(g.evaluate(A))
        hiraku('pdf')
        tojiru()
        hiraku('pdf')
        tojiru()
        g.wait_for_timeout(1000)
        r.append(g.evaluate(A))
        hiraku('ehon')
        g.wait_for_timeout(500)
        r.append(g.evaluate(A))
        g.go_back()
        g.wait_for_timeout(700)
        r.append(g.evaluate(A))
        if r != [[True, '#book'], [False, ''], [False, ''], [True, '#story'], [False, '']]:
            bad(br, '閉じてすぐ次を開いた時（開いたまま → 戻るで閉じる → 続けて2度開け閉め → 開く → 戻るで閉じる）', r)
        c.close()
        c = b.new_context(viewport=dict(width=402, height=714), screen=dict(width=402, height=874), has_touch=True, user_agent=UA, **{} if br == 'firefox' else dict(is_mobile=True))
        c.add_init_script(NOFS)
        g = c.new_page()
        g.goto(U)
        g.wait_for_timeout(1500)
        g.evaluate("document.querySelector('.tools [data-k=ehon]').click()")
        g.wait_for_selector('.y .on canvas', timeout=60000)
        g.wait_for_timeout(2500)
        g.evaluate("document.querySelector('.y [aria-haspopup]').click()")
        g.wait_for_timeout(400)
        A = "[!!document.querySelector('.bub'), document.querySelector('.y').classList.contains('im'), document.querySelector('.y').classList.contains('sh')]"
        g.set_viewport_size(dict(width=874, height=330))
        g.wait_for_timeout(6500)
        r = g.evaluate(A)
        if r != [True, True, True]:
            bad(br, '小窓を開いたまま横に回したら、帯が隠れた（小窓・帯の無い形・帯）', r)
        g.touchscreen.tap(700, 250)
        g.wait_for_timeout(6500)
        r = g.evaluate(A)
        if r != [False, True, False]:
            bad(br, '小窓を閉じた後、帯が隠れない', r)
        c.close()
        print(f'{br}：ここまでの問題 {len(PROB)}', flush=True)
        b.close()
print('PROBLEMS', len(PROB))
sys.exit(1 if PROB else 0)
