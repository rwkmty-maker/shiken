import collections, datetime, http.server, io, json, os, re, subprocess, sys, threading, time
import pymupdf
from PIL import Image
from playwright.sync_api import sync_playwright
HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get('KANZEN') or f'{HOME}/.build/full'
FN = json.load(open(f'{HOME}/i18n/file_names.json', encoding='utf-8'))
PU = json.load(open(f'{HOME}/i18n/pdf_ui.json', encoding='utf-8'))
ALL = [c for c in PU]
IPH = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.5 Mobile/15E148 Safari/604.1'
AND = 'Mozilla/5.0 (Linux; Android 16; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36'
A4, LET = ((595.276, 841.89), (612, 792))
PROB = []
want = lambda f: open(f'{OUT}/{f}', 'rb').read()

def bad(*a):
    PROB.append(a)
    print('  PROBLEM', *[str(x)[:600] for x in a], flush=True)

def ok(*a):
    print('  ', *a, 'OK', flush=True)
N = lambda L: len(pymupdf.open(f'{OUT}/book_{L}.pdf'))
names = lambda L: (FN[L]['base'], FN[L]['base'] + '_' + PU[L]['ehon'])

def expect(L):
    b, e = names(L)
    return [b + '.html', b + '.pdf'] + [f'{b}-{i:02d}.jpg' for i in range(1, N(L) + 1)] + [e + '.pdf'] + [f'{e}-{i:02d}.jpg' for i in range(1, 13)]

def page(b, L, ua=None, ini='', tz='Asia/Tokyo', url=None, vp=None, er=None):
    c = b.new_context(viewport=vp or ({'width': 390, 'height': 700} if ua else {'width': 1280, 'height': 800}), has_touch=bool(ua), accept_downloads=True, timezone_id=tz, **{'user_agent': ua} if ua else {})
    if ini:
        c.add_init_script(ini)
    g = c.new_page()
    g.on('pageerror', lambda e: (er if er is not None else PROB).append(('ページの誤り', str(e)[:300])))
    g.goto(url or f'file://{OUT}/{L}/index.html', wait_until='load', timeout=600000)
    g.wait_for_function("() => !document.querySelector('.tools').hidden", timeout=600000)
    return (c, g)

def choose(g, btn, sel):
    g.evaluate('k => document.querySelector(k).click()', btn)
    g.wait_for_selector('.bub')
    for i in g.query_selector_all('.bub input'):
        if i.is_checked() != (i.get_attribute('value') in sel):
            i.click()

def pdf_check():
    for L in ALL:
        for f, src, n, land in (('book', want_src(L, 'book'), 0, False), ('story', want_src(L, 'ehon'), 12, True)):
            b = want(f'{f}_{L}.pdf')
            d = pymupdf.open(stream=b)
            s = pymupdf.open(stream=src)
            w = []
            W, H = (A4[1], A4[0]) if land else A4
            if not b.startswith(b'%PDF-1.4') or b'/Encrypt' in b or b'/EmbeddedFile' in b or (b'JPXDecode' in b) or (b'/ObjStm' in b) or d.embfile_count():
                w.append('形')
            if len(b) > 9500000.0:
                w.append(('大きさ', len(b)))
            if len(d) != len(s):
                w.append(('枚数', len(d), len(s)))
            for i, p in enumerate(d):
                if abs(p.rect.width - W) > 0.1 or abs(p.rect.height - H) > 0.1:
                    w.append((i + 1, p.rect))
                if p.get_text().split() != s[i].get_text().split():
                    w.append((i + 1, '文'))
                q = s[i].rect
                k = min((W - 28.35) / q.width, (H - 28.35) / q.height)
                m = d.xref_stream(int(re.search('(\\d+) 0 R', d.xref_get_key(p.xref, 'Contents')[1]).group(1))).split()
                if abs(float(m[1]) - k) > 0.001 or abs(float(m[5]) - (W - q.width * k) / 2) > 0.01 or abs(float(m[6]) - (H - q.height * k) / 2) > 0.01:
                    w.append((i + 1, '置き方', m[:7]))
            if f == 'book' and len(d.get_toc()) != len(s.get_toc()):
                w.append('しおり')
            r = subprocess.run(['qpdf', '--check', f'{OUT}/{f}_{L}.pdf'], capture_output=True, text=True)
            if r.returncode or 'WARNING' in r.stdout + r.stderr:
                w.append(r.stderr[:200])
            if w:
                bad('印刷用の PDF', L, f, w[:4])
    ok(f'印刷用の PDF {len(ALL) * 2}個')

def want_src(L, k):
    r = subprocess.run(['node', f'{HOME}/tools/allin/hiraku.cjs', f'{OUT}/ja/index.html', L, 'book' if k == 'book' else 'story', '/tmp/_src.pdf'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return open('/tmp/_src.pdf', 'rb').read()

def exif(b):
    x = Image.open(io.BytesIO(b))
    e = x.getexif().get_ifd(34665)
    return (x.size, datetime.datetime.strptime(e[36867], '%Y:%m:%d %H:%M:%S'), e.get(36881))

def photos(L, got, w):
    b, e = names(L)
    last = None
    for pre, n, size in ((b, N(L), {(2400, 3840)}), (e, 12, {(4720, 3880), (2360, 3880)})):
        for i in range(1, n + 1):
            s, t, z = exif(got[f'{pre}-{i:02d}.jpg'])
            if s not in size or z != '+09:00':
                w.append((pre, i, s, z))
            if last and (t <= last or (i > 1 and t - last != datetime.timedelta(minutes=1))):
                w.append((pre, i, '日時', str(last), str(t)))
            last = t
    if last > datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).replace(tzinfo=None):
        w.append(('未来の日時', str(last)))

def keep_check(b, br, L):
    er = []
    c, g = page(b, L, er=er)
    got, order = ({}, [])

    def take(x):
        order.append(x.suggested_filename)
        got[x.suggested_filename] = x
    g.on('download', take)
    choose(g, '.tools [data-k=save]', ['html', 'book.pdf', 'book.img', 'ehon.pdf', 'ehon.img'])
    t = time.time()
    g.click('.bub .go')
    w = []
    try:
        g.wait_for_selector('.bub', state='detached', timeout=400000)
    except Exception:
        w.append(('終わらない', g.inner_text('.bub .go')))
    sec = time.time() - t
    g.wait_for_timeout(1500)
    if order != expect(L):
        w.append(('名前・順番', len(order), [x for x in expect(L) if x not in order][:5], order[:3]))
    else:
        f = {k: open(v.path(), 'rb').read() for k, v in got.items()}
        n = names(L)
        for k, q in ((n[0] + '.html', f'{L}/index.html'), (n[0] + '.pdf', f'book_{L}.pdf'), (n[1] + '.pdf', f'story_{L}.pdf')):
            if f[k] != want(q):
                w.append((k, '組んだ物と違う', len(f[k])))
        photos(L, f, w)
    if w or er:
        bad(br, '保存', L, w, er)
    else:
        ok(br, '保存', L, len(order), f'個 {sec:.0f}秒')
    c.close()
SHARE = "navigator.canShare = () => true; window.__s = []; window.__no = %d; navigator.share = async o => { if (window.__no-- > 0) throw new DOMException('x', '%s'); window.__s.push(await Promise.all(o.files.map(async f => [f.name, f.size, f.lastModified, f.type]))); };"

def share_check(b, br, L):
    for ua, nm in ((IPH, 'iPhone'), (AND, 'Android')):
        er = []
        c, g = page(b, L, ua, SHARE % (1, 'NotAllowedError'), er=er)
        w = []
        dl = []
        g.on('download', lambda x: dl.append(x.suggested_filename))
        ex = expect(L)
        docs = [x for x in ex if x[-3:] != 'jpg']
        pics = [x for x in ex if x[-3:] == 'jpg']
        choose(g, '.tools [data-k=share]', ['html', 'book.pdf', 'book.img', 'ehon.pdf', 'ehon.img'])
        g.click('.bub .go')
        for want_n in (0, 1):
            g.wait_for_selector('.bub .go.next', timeout=300000)
            if g.evaluate('window.__s.length') != want_n:
                w.append(('渡した回数', want_n, g.evaluate('window.__s.length')))
            g.click('.bub .go')
        try:
            g.wait_for_selector('.bub', state='detached', timeout=400000)
        except Exception:
            w.append(('終わらない', g.inner_text('.bub .go')))
        g.wait_for_timeout(800)
        s = g.evaluate('window.__s')
        if [x[0] for x in s[0]] != docs:
            w.append(('html・PDF', [x[0] for x in s[0]]))
        if nm == 'iPhone':
            p = s[1] if len(s) > 1 else []
            t = [x[2] for x in p]
            if [x[0] for x in p] != pics or any((b - a != 60000 for i, (a, b) in enumerate(zip(t, t[1:])) if i != N(L) - 1)) or t != sorted(t) or dl:
                w.append(('画像', len(p), dl[:2]))
        elif len(s) != 1 or dl != pics:
            w.append(('画像は保存', len(s), len(dl)))
        c.close()
        c, g = page(b, L, ua, SHARE % (1, 'AbortError'), er=er)
        choose(g, '.tools [data-k=share]', ['html'])
        g.click('.bub .go')
        g.wait_for_selector('.bub', state='detached', timeout=60000)
        c.close()
        if w or er:
            bad(br, '共有', nm, L, w, er)
        else:
            ok(br, '共有', nm, L)
GRAB = "async () => { const f = document.getElementById('pdfprint'); if (!f) return null; const b = new Uint8Array(await (await fetch(f.src)).arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode.apply(null, b.subarray(i, i + 32768)); return btoa(s); }"

def print_check(b, br, L):
    import base64
    for tz, P in (('Asia/Tokyo', A4), ('America/New_York', LET)):
        c, g = page(b, L, tz=tz, ini="Object.defineProperty(Navigator.prototype, 'pdfViewerEnabled', { get: () => true, configurable: true });")
        for sel, how in ((['book'], 'btn'), (['ehon'], 'yomu'), (['book', 'ehon'], 'key')):
            w = []
            g.evaluate("() => { const f = document.getElementById('pdfprint'); if (f) f.remove(); }")
            if how == 'yomu':
                g.evaluate("document.querySelector('.tools [data-k=ehon]').click()")
                g.wait_for_selector('.y-s canvas', timeout=60000)
                g.wait_for_timeout(900)
            if how == 'key':
                g.keyboard.press('Control+p')
                g.wait_for_selector('.bub')
                [i.click() for i in g.query_selector_all('.bub input') if i.is_checked() != (i.get_attribute('value') in sel)]
            else:
                choose(g, '.y .y-pr' if how == 'yomu' else '.tools [data-k=print]', sel) if how == 'btn' else (g.evaluate("document.querySelector('.y .y-pr').click()"), g.wait_for_selector('.bub'))
            on = [i.get_attribute('value') for i in g.query_selector_all('.bub input') if i.is_checked()]
            if on != sel:
                w.append(('初めの印', on))
            g.click('.bub .go')
            g.wait_for_function("() => document.getElementById('pdfprint')", timeout=60000)
            d = pymupdf.open(stream=base64.b64decode(g.evaluate(GRAB)))
            g.keyboard.press('Escape') if g.query_selector('.bub') else None
            sizes = [(round(p.rect.width), round(p.rect.height)) for p in d]
            ex = [(round(P[0]), round(P[1]))] * N(L) * ('book' in sel) + [(round(P[1]), round(P[0]))] * 12 * ('ehon' in sel)
            if sizes != ex:
                w.append(('枚数・紙', len(sizes), sizes[:2]))
            if w:
                bad(br, '印刷', L, tz, sel, w)
        c.close()
    ok(br, '印刷 PC', L)
    if br != 'firefox':
        c, g = page(b, L, IPH, "window.open = () => { const f = document.createElement('iframe'); document.documentElement.append(f); const w = f.contentWindow; window.__w = 0; const T = { get document() { return w.document; }, closed: false, close() {}, print() { window.__w++; }, get location() { return { get href() { return window.__u || 'about:blank'; }, set href(v) { window.__u = v; } }; } }; return T; };")
        choose(g, '.tools [data-k=print]', ['book', 'ehon'])
        g.click('.bub .go')
        try:
            g.wait_for_function('() => window.__w === 1', timeout=60000)
            ok(br, '印刷 iPhone', L)
        except Exception:
            bad(br, '印刷 iPhone', L, g.evaluate('[window.__w, window.__u]'))
        c.close()

def kami_check(b, br, L):
    """Android：全ページが、縦の紙に1枚ずつ、紙いっぱい（5mm 内側）に。紙を変えても割れない。印刷の窓が中身を取り終わる前（afterprint）には片付けず、次に触った時に片付く"""
    if br != 'chromium':
        return
    c, g = page(b, L, AND, 'window.__p = 0; window.print = () => { window.__p++; };')
    w = []
    choose(g, '.tools [data-k=print]', ['book', 'ehon'])
    t = time.time()
    g.click('.bub .go')
    g.wait_for_function('() => window.__p', timeout=300000)
    sec = time.time() - t
    for paper in ('A4', 'Letter'):
        d = pymupdf.open(stream=g.pdf(format=paper, print_background=True))
        if len(d) != N(L) + 12:
            w.append((paper, '枚数', len(d)))
            continue
        for i, p in enumerate(d):
            r = [x['bbox'] for x in p.get_image_info()]
            W, H = (p.rect.width, p.rect.height)
            q = r[0] if len(r) == 1 else (0, 0, 0, 0)
            if len(r) != 1 or min(q[0], q[1], W - q[2], H - q[3]) < 8 or (paper == 'A4' and min(q[0], q[1]) > (16 if i != N(L) else 999)) or (abs(q[0] + q[2] - W) > 4) or (abs(q[1] + q[3] - H) > 4):
                w.append((paper, i + 1, r, (W, H)))
    if not g.evaluate("() => !!document.getElementById('kami')"):
        w.append('早すぎる片付け')
    g.evaluate("() => document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))")
    if g.evaluate("() => !!document.getElementById('kami')") or g.evaluate('() => window.__p') != 1:
        w.append('片付け')
    bad(br, '印刷 Android', L, w[:4]) if w else ok(br, '印刷 Android', L, f'{N(L) + 12}枚 {sec:.0f}秒')
    c.close()

def rows_check(b, br, L):
    w = []
    c, g = page(b, L, ini='window.open = () => null;')
    for at, f in (('pdf', 'book'), ('ehon', 'story')):
        n = g.evaluate(f"document.querySelectorAll('.pdfs p[lang={json.dumps(L)}] a[data-{at}]').length")
        vis = g.evaluate(f"[...document.querySelectorAll('.pdfs a[data-{at}]')].filter(a => a.getClientRects().length).length")
        if n != len(ALL) or vis != len(ALL):
            w.append((at, n, vis))
        if g.get_attribute(f'.pdfs p[lang="{L}"] a[data-{at}="en"]', 'href') != f'/{f}_en.pdf':
            w.append((at, 'href'))
    if br == 'webkit':
        c.close()
        c, g = page(b, L, ini='window.open = () => ({ document: document.implementation.createHTMLDocument(), closed: false, close() {}, location: { set href(v) { window.__u = v; } } });')
        g.evaluate(f"document.querySelector('.pdfs p[lang={json.dumps(L)}] a[data-pdf={json.dumps(L)}]').click()")
        g.wait_for_function('() => window.__u', timeout=60000)
        if g.evaluate('async () => (await (await fetch(window.__u)).arrayBuffer()).byteLength') != len(want(f'book_{L}.pdf')):
            w.append('中身が違う')
        c.close()
        return bad(br, '最下部の PDF', L, w) if w else ok(br, '最下部の PDF', L)
    c.close()
    c, g = page(b, L)
    t = None
    got = []
    c.on('page', lambda x: x.on('download', lambda y: got.append(y)))
    with c.expect_page(timeout=60000) as q:
        g.evaluate(f"document.querySelector('.pdfs p[lang={json.dumps(L)}] a[data-pdf={json.dumps(L)}]').click()")
    t = q.value
    for _ in range(300):
        if got or t.url.startswith('blob:'):
            break
        g.wait_for_timeout(200)
    else:
        w.append(('新しいタブ', t.url))
    if got and open(got[0].path(), 'rb').read() != want(f'book_{L}.pdf'):
        w.append('中身が違う')
    c.close()
    bad(br, '最下部の PDF', L, w) if w else ok(br, '最下部の PDF', L)

def menu_check(b, br, L):
    if br != 'chromium':
        return
    c, g = page(b, L)
    a = pymupdf.open(stream=g.pdf(format='A4'))
    g.evaluate('scrollTo(0, 5000)')
    g.evaluate("document.querySelector('.tools [data-k=pdf]').click()")
    g.wait_for_selector('.y-s canvas', timeout=60000)
    for _ in range(6):
        g.keyboard.press('ArrowLeft' if L == 'ar' else 'ArrowRight')
        g.wait_for_timeout(900)
    g.wait_for_timeout(600)
    d = pymupdf.open(stream=g.pdf(format='A4'))
    w = []
    if [p.get_text() for p in d] != [p.get_text() for p in a]:
        w.append((len(d), len(a), d[0].get_text()[:80]))
    q = "() => [...document.querySelectorAll('.y-s canvas')].map(c => c.getContext('2d').getImageData(c.width >> 1, 1, 1, 1).data[3])"
    g.evaluate("() => { for (const c of document.querySelectorAll('.y-s canvas')) c.getContext('2d').clearRect(0, 0, c.width, c.height); dispatchEvent(new Event('focus')); }")
    g.wait_for_timeout(1500)
    r = g.evaluate(q)
    if r != [255, 255]:
        w.append(('描き直し', r))
    g.keyboard.press('Escape')
    g.wait_for_timeout(500)
    g.evaluate("document.querySelector('.tools [data-k=pdf]').click()")
    g.wait_for_timeout(1500)
    if not g.inner_text('.y-no').startswith('1 '):
        w.append(('表紙から', g.inner_text('.y-no')))
    c.close()
    bad(br, 'メニューの印刷・描き直し', L, w) if w else ok(br, 'メニューの印刷・描き直し・表紙から', L)
ONLY = (os.environ.get('CHECK_ONLY') or 'pdf,keep,share,print,kami,rows,menu').split(',')
if __name__ == '__main__':
    brs = (sys.argv[1] if len(sys.argv) > 1 else 'chromium,webkit,firefox').split(',')
    Ls = (sys.argv[2] if len(sys.argv) > 2 else 'ja,en,ar').split(',')
    if 'pdf' in ONLY and 'chromium' in brs:
        pdf_check()
    with sync_playwright() as pw:
        for br in brs:
            print(br, flush=True)
            b = getattr(pw, br).launch()
            for L in Ls:
                for k, f in (('keep', keep_check), ('share', share_check), ('print', print_check), ('kami', kami_check), ('rows', rows_check), ('menu', menu_check)):
                    if k in ONLY:
                        try:
                            f(b, br, L)
                        except Exception as e:
                            bad(br, k, L, '検査が止まった', repr(e)[:400])
            b.close()
    print('PROBLEMS', len(PROB))
    sys.exit(bool(PROB))