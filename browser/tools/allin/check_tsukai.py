import os, sys
from concurrent.futures import ProcessPoolExecutor
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.environ.get('KANZEN') or f'{H}/.build/full'
BR = sys.argv[1] if len(sys.argv) > 1 else 'chromium'
LANGS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['ja', 'ar']
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
MADO = {'縦': (390, 844, True), '小': (375, 667, True), '極小': (320, 568, True), '横': (844, 390, True), '板': (820, 1180, True), 'PC': (1440, 900, False)}
JS = "window.K={W:t=>new Promise(r=>setTimeout(r,t)),q:s=>document.querySelector(s),no:()=>K.q('.y-no').textContent.replace(/[–—]/g,'-').trim(),\nidle:async()=>{let n=0;for(let i=0;i<400&&n<4;i++){await K.W(30);n=K.q('.y-gl').hidden&&!K.q('.y-wait').classList.contains('on')&&!K.q('.y').classList.contains('mada')?n+1:0}return K.no()},\nev:(t,id,x,y,at)=>{const e=new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:id,pointerType:'touch',isPrimary:id===1,clientX:x,clientY:y,button:0,buttons:1});if(at)Object.defineProperty(e,'timeStamp',{value:at});return K.q('.y-stage').dispatchEvent(e)},\ntomaru:async()=>{let l='',n=0;for(let i=0;i<400&&n<6;i++){await new Promise(r=>requestAnimationFrame(r));await K.W(16);const s=[...K.bk().map(v=>v.toFixed(2)),K.q('.y').className,...['.y-top','.y-bot'].map(q=>{const e=K.q(q),r=e.getBoundingClientRect();return r.top.toFixed(1)+getComputedStyle(e).opacity})].join();n=s===l?n+1:0;l=s}return n>5},\nsr:async()=>{for(let i=0;i<200&&!K.q('.y-sr').textContent.split('\\n')[0].replace(/[–—]/g,'-').endsWith(K.no());i++)await K.W(50);return K.q('.y-sr').textContent},\nbk:()=>{const r=K.q('.y-book').getBoundingClientRect();return [r.left,r.top,r.width,r.height]},z:()=>K.bk()[3]/K.q('.y-book').offsetHeight,\ndrag:async(x0,y0,x1,y1,n,hold)=>{const t=performance.now();K.ev('pointerdown',1,x0,y0,t);for(let i=1;i<=n;i++){await K.W(16);K.ev('pointermove',1,x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,t+16*i)}if(hold)await K.W(hold);K.ev('pointerup',1,x1,y1,t+16*n+(hold||1))},\npinch:async(cx,cy,a,b,mx,my)=>{K.ev('pointerdown',1,cx-a,cy);K.ev('pointerdown',2,cx+a,cy);for(let i=1;i<=8;i++){await K.W(16);const r=a+(b-a)*i/8,x=cx+mx*i/8,y=cy+my*i/8;K.ev('pointermove',1,x-r,y);K.ev('pointermove',2,x+r,y)}const p=K.bk();K.ev('pointerup',1,cx+mx-b,cy+my);K.ev('pointerup',2,cx+mx+b,cy+my);return p},\nrg:(v,t)=>{const r=K.q('.y-rg');if(v!==null)r.value=v;r.dispatchEvent(new Event(t,{bubbles:true}))},key:k=>K.q('.y').dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true}))};"

def one(a):
    L, tag = a
    P = []
    w, h, touch = MADO[tag]
    rtl = L == 'ar'

    def want(n, got, exp):
        if got != exp:
            P.append(f'{BR} {L} {tag}：{n}：{got}（ほしい物 {exp}）')
    with sync_playwright() as pw:
        b = getattr(pw, BR).launch()
        c = b.new_context(viewport=dict(width=w, height=h), screen=dict(width=w, height=h), device_scale_factor=1 if tag == 'PC' else 2, **dict(user_agent=UA, has_touch=True) if touch else {}, **dict(is_mobile=True) if touch and BR != 'firefox' else {})
        g = c.new_page()
        er = []
        g.on('pageerror', lambda e: er.append(str(e)))
        g.on('console', lambda m: er.append(m.text) if m.type == 'error' or 'ERROR: ' in m.text else None)
        J = g.evaluate
        g.add_init_script(JS)
        g.add_init_script("for(const k of ['requestFullscreen','webkitRequestFullscreen','webkitRequestFullScreen'])if(/iPhone/.test(navigator.userAgent))Object.defineProperty(Element.prototype,k,{value:undefined,configurable:true})")
        for k in ('book', 'ehon'):

            def at(s):
                return f'{k} {s}'
            g.goto('about:blank')
            g.goto(f"file://{F}/{L}/index.html#{('book' if k == 'book' else 'story')}")
            g.wait_for_selector('.y-s canvas', timeout=30000)
            idle = lambda: J('K.idle()')
            idle()
            moto = lambda: J("K.q('.y-back').hidden?'':K.q('.y-back').textContent.replace(/[–—]/g,'-').trim()")
            key = lambda *q: [J('k=>K.key(k)', x) or idle() for x in q]
            num = lambda: J('K.no()').split(' / ')[0]
            J("K.rg(4,'input'),K.rg(null,'change')")
            idle()
            want(at('表紙から飛んだ時は、戻る印を出さない'), moto(), '')
            n0 = num()
            key('PageDown')
            want(at('隣へ動いただけでは出ない'), moto(), '')
            key('PageUp')
            J("K.rg(8,'input'),K.rg(null,'change')")
            idle()
            n1 = num()
            want(at('飛ぶと、元のページの番号の印'), (moto(), n1 != n0), (n0, True))
            J("K.q('.y-back').click()")
            idle()
            want(at('戻る'), (num(), moto()), (n0, n1))
            J("K.q('.y-back').click()")
            idle()
            want(at('もう一度で、飛んだ先へ'), (num(), moto()), (n1, n0))
            key('PageUp', 'PageUp', 'PageUp')
            want(at('3枚読み進めると消える'), moto(), '')
            J("K.key('Home')")
            idle()
            r = J("(async()=>{K.key('PageDown');for(let i=0;i<100&&K.q('.y-gl').hidden;i++)await K.W(5);K.rg(6,'input');await K.idle();return [K.q('.y-rg').value]})()")
            want(at('めくる途中に引いたつまみが、戻されない'), r, ['6'])
            J("K.rg(null,'change')")
            idle()
            want(at('その後、放した所へ'), J("K.q('.y-rg').value"), '6')
            want(at('つまみの見本は、放すと消える'), J("K.q('.y-th').hidden"), True)
            m0 = moto()
            here = num()
            J("K.q('.y-no').click()")
            g.wait_for_function("()=>{const a=K.q('.y-ichi').getBoundingClientRect();return [...document.querySelectorAll('.y-ip')].every(b=>{const r=b.getBoundingClientRect();return r.bottom<=a.top||r.top>=a.bottom||b.querySelector('canvas')})}", timeout=9000)
            n = J("[...document.querySelectorAll('.y-ip')].length")
            want(at('一覧のページの数'), n, 12 if k == 'ehon' else int(J('K.no()').split(' / ')[1]))
            q = J("()=>{const a=K.q('.y-ichi').getBoundingClientRect(),v=[...document.querySelectorAll('.y-ip')].filter(b=>{const r=b.getBoundingClientRect();return r.bottom>a.top&&r.top<a.bottom});\n              return [[...document.querySelectorAll('.y-ip[aria-current] i')].map(x=>x.textContent).join('-'),v.length>0&&v.every(b=>{const c=b.querySelector('canvas'),s=b.firstChild.getBoundingClientRect(),r=c&&c.getBoundingClientRect();return c&&c.width>20&&r.width<=s.width+1&&r.height<=s.height+1}),document.activeElement.hasAttribute('aria-current'),K.q('.y-ichi').scrollWidth<=K.q('.y-ichi').clientWidth]}")
            want(at('一覧：今のページの印・絵・選んでいる所・横にはみ出さない'), q, [here, True, True, True])
            J("K.key('ArrowRight')")
            want(at('一覧：下の紙は動かない'), num(), here)
            J("K.key('End')")
            g.keyboard.press('End')
            J('document.activeElement.click()')
            idle()
            want(at('一覧：End と Enter で最後へ'), (J("K.q('.y-ichi').hidden"), J("+K.q('.y-rg').value===+K.q('.y-rg').max")), (True, True))
            want(at('飛んだ先から動かずに、また飛んだ時は、初めの所を覚えたまま'), moto(), m0)
            J("K.q('.y-no').click()")
            g.keyboard.press('Escape')
            want(at('一覧：Esc で閉じて、ボタンに戻る'), J("[K.q('.y-ichi').hidden,document.activeElement===K.q('.y-no')]"), [True, True])
            J("K.q('.y-back').click()")
            idle()
            cx, cy = J("(()=>{const r=K.q('.y-stage').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
            B = J('K.bk()')
            px, py = (cx + 40, cy + 30)
            u = [(px - B[0]) / B[2], (py - B[1]) / B[3]]
            Z = J(f'K.pinch({px},{py},40,120,24,-16)')
            d = [Z[0] + u[0] * Z[2] - px - 24, Z[1] + u[1] * Z[3] - py + 16]
            ok = Z[3] * 1 > J("K.q('.y-stage').clientHeight") * 1.2 and Z[2] > J("K.q('.y-stage').clientWidth") * 1.2
            if ok:
                want(at('つまんだ所の下の点が、指に付いてくる（1px まで）'), [abs(x) <= 1.5 for x in d], [True, True])
            J('K.tomaru()')
            want(at('3倍に広げた'), abs(J('K.z()') - 3) < 0.12, True)
            komaka = J("(async()=>{for(let i=0;i<200;i++){const v=[...document.querySelectorAll('.y-k canvas')];if(v.length&&v.every(c=>c.width>=c.offsetWidth*devicePixelRatio*K.z()*.97))return true;await K.W(40)}return false})()")
            want(at('細かく描き直す'), komaka, True)
            J(f'K.pinch({cx},{cy},30,150,0,0)')
            J('K.tomaru()')
            want(at('上限は5倍に戻る'), round(J('K.z()'), 2), 5.0)
            J(f'K.pinch({cx},{cy},150,80,0,0)')
            J('K.tomaru()')
            J(f'K.drag({cx},{cy},{cx},{cy + 2000},5,120)')
            J('K.tomaru()')
            top = J("(()=>{const s=K.q('.y-stage').getBoundingClientRect(),b=K.bk();return b[1]-s.top})()")
            want(at('上の端で止まる'), 20 <= top <= 28, True)
            y0 = J('K.bk()[1]')
            J(f'K.drag({cx},{cy},{cx},{cy - 90},5,0)')
            y1 = J('K.bk()[1]')
            J('K.tomaru()')
            want(at('放した後、勢いで滑る'), J('K.bk()[1]') < y1 - 15 and y1 < y0 - 50, True)
            here = J("+K.q('.y-rg').value")
            s = 1 if rtl else -1
            for _ in range(3):
                J(f'K.drag({cx},{cy},{cx + s * 1500},{cy},4,120)')
                J('K.tomaru()')
                idle()
                if J("+K.q('.y-rg').value") != here:
                    break
            v = J("+K.q('.y-rg').value")
            want(at('端から更になぞると、次のページへ'), v > here, True)
            idle()
            J('K.tomaru()')
            want(at('大きさはそのまま'), J('K.z()') > 1.5, True)
            e = J("r=>{const s=K.q('.y-stage').getBoundingClientRect(),v=[...document.querySelectorAll('.y-s')].filter(e=>!e.dataset.e&&e.querySelector('canvas')).map(e=>e.getBoundingClientRect()),l=Math.min(...v.map(x=>x.left)),R=Math.max(...v.map(x=>x.right));return [r?s.right-R:l-s.left,v[0].top-s.top]}", rtl)
            want(at('次のページの読み始めの角から'), [20 <= x <= 28 for x in e], [True, True])
            J(f'K.pinch({cx},{cy},150,20,0,0)')
            J('K.tomaru()')
            want(at('縮め過ぎると、元の大きさに戻る'), (round(J('K.z()'), 3), J("K.q('.y').classList.contains('zm')")), (1, False))
            B2 = J("(()=>{const m=new DOMMatrix(getComputedStyle(K.q('.y-book')).transform);return [m.a,Math.round(m.f)]})()")
            want(at('元の場所に戻る'), B2, [1, 0])
            if tag in ('板', 'PC') or k == 'ehon':
                J("K.q('.y-zb').click()")
                J('K.tomaru()')
                want(at('拡大のボタン（絵本は、文に寄る）'), [J('K.z()') > 1.2 if k == 'ehon' else round(J('K.z()'), 2), J("K.q('.y-zb').getAttribute('aria-pressed')")], [True if k == 'ehon' else 2, 'true'])
                J("K.key('Escape')")
                J('K.tomaru()')
                want(at('Esc は、先に拡大をやめる'), [round(J('K.z()'), 2), J("!!K.q('.y')")], [1, True])
            else:
                want(at('スマホの本には拡大のボタンを出さない'), J("K.q('.y-zb').offsetWidth"), 0)
            J("K.rg(1,'input'),K.rg(null,'change')")
            idle()
            J("K.rg(6,'input'),K.rg(null,'change')")
            idle()
            J("K.q('.y-mn').click()")
            J('K.tomaru()')
            q = J("()=>{const V=[...document.querySelectorAll('.y-bar button,.y-bar select,.y-bar input,.y-back,.y-turn')].filter(e=>e.offsetWidth&&getComputedStyle(e).visibility!=='hidden'),o=[];const R=V.map(e=>e.getBoundingClientRect()),n=e=>e.className+(e.getAttribute('aria-label')||e.textContent);\n              V.forEach((e,i)=>{const r=R[i];if(r.width<24||r.height<24)o.push('小さい '+n(e));if(!(e.getAttribute('aria-label')||e.textContent).trim()||/undefined/.test(n(e)+(e.dataset.tip||'')))o.push('名前が無い '+e.outerHTML.slice(0,80));if(r.left<-.5||r.right>innerWidth+.5||r.top<-.5||r.bottom>innerHeight+.5)o.push('はみ出す '+n(e));for(let j=0;j<i;j++){const a=R[j];if(a.left<r.right-1&&r.left<a.right-1&&a.top<r.bottom-1&&r.top<a.bottom-1)o.push('重なる '+n(e)+'×'+n(V[j]))}});if(K.q('.y-rg').offsetWidth<70)o.push('つまみが短い '+K.q('.y-rg').offsetWidth);return o}")
            want(at('ボタンの大きさ・名前・はみ出し・重なり'), q, [])
            want(at('戻る印が出ている'), J("K.q('.y-back').offsetWidth>0&&getComputedStyle(K.q('.y-back')).visibility"), 'visible')
            J(f'K.pinch({cx},{cy},40,140,0,0)')
            J('K.tomaru()')
            want(at('拡大中は、戻る印が字に乗らない'), J("getComputedStyle(K.q('.y-back')).visibility"), 'hidden')
        if er:
            P.append(f'{BR} {L} {tag}：誤り {er[:3]}')
        b.close()
    return (a, P)

def two(a):
    L, tag = a
    P = []
    w, h, touch = MADO[tag]
    rtl = L == 'ar'
    s = 1 if rtl else -1

    def want(n, got, exp):
        if got != exp:
            P.append(f'{BR} {L} {tag}：{n}：{got}（ほしい物 {exp}）')
    with sync_playwright() as pw:
        b = getattr(pw, BR).launch()
        er = []

        def new(js='', dpr=2):
            c = b.new_context(viewport=dict(width=w, height=h), screen=dict(width=w, height=h), device_scale_factor=1 if tag == 'PC' else dpr, **dict(user_agent=UA, has_touch=True) if touch else {}, **dict(is_mobile=True) if touch and BR != 'firefox' else {})
            g = c.new_page()
            g.on('pageerror', lambda e: er.append(str(e)))
            g.on('console', lambda m: er.append(m.text) if m.type == 'error' or 'ERROR: ' in m.text else None)
            g.add_init_script(JS + js)
            return g

        def op(g, k):
            g.goto('about:blank')
            g.goto(f"file://{F}/{L}/index.html#{('book' if k == 'book' else 'story')}")
            g.wait_for_selector('.y-s canvas', timeout=30000)
            g.evaluate('K.idle()')
        V = "+K.q('.y-rg').value"
        E = "[...document.querySelectorAll('.y-s:not([data-e])')].every(e=>e.querySelector('canvas')&&e.querySelector('canvas').width>10)"
        g = new()
        J = g.evaluate
        cx, cy = (w / 2, h / 2)
        op(g, 'book')
        g.wait_for_timeout(1500)
        J('K.idle()')
        J("K.key('PageDown')")
        J('K.idle()')
        v0 = J(V)
        x0, x1 = (cx - s * w * 0.3, cx + s * w * 0.15)
        J(f'(async()=>{{for(let i=0;i<4;i++){{await K.drag({x0},{cy},{x1},{cy},5,0);await K.W(170)}}}})()')
        J('K.idle()')
        want('0.25秒おきに4回なぞると、4つ進む', J(V) - v0, 4)
        v = J(V)
        J(f"(async()=>{{await K.drag({x0},{cy},{x1},{cy},5,0);await K.W(60);K.key('PageDown')}})()")
        J('K.idle()')
        want('なぞってめくる途中で「次へ」：2つ進む', J(V) - v, 2)
        v = J(V)
        J(f'(async()=>{{await K.drag({cx},{cy},{cx + s * 40},{cy},8,150);await K.W(60);await K.drag({cx},{cy},{cx + s * 40},{cy},8,150)}})()')
        J('K.idle()')
        want('少し引いて戻す途中で、また少し引いても、進まない', J(V) - v, 0)
        v = J(V)
        J(f'(async()=>{{await K.drag({x0},{cy},{x1},{cy},5,0);await K.W(70);await K.drag({x1},{cy},{x0},{cy},5,0)}})()')
        J('K.idle()')
        want('めくれる途中の紙を、逆に引き戻す', J(V) - v, 0)
        J("K.key('Home')")
        J('K.idle()')
        a0 = J('K.bk()')
        J(f'K.drag({cx},{cy},{cx - s * 120},{cy},6,60)')
        J('K.tomaru()')
        want('表紙より前へ引いても、元の場所へ戻る', [J(V), abs(J('K.bk()')[0] - a0[0]) < 0.6], [0, True])
        J(f"K.ev('pointerdown',1,{cx},{cy}),K.ev('pointerdown',2,{cx + 50},{cy}),K.ev('pointerdown',3,{cx},{cy + 50}),K.ev('pointermove',1,{cx - 20},{cy}),K.ev('pointerup',3,{cx},{cy + 50}),K.ev('pointermove',2,{cx + 90},{cy}),K.ev('pointerup',2,{cx + 90},{cy}),K.ev('pointermove',1,{cx - 40},{cy}),K.ev('pointerup',1,{cx - 40},{cy})")
        J('K.tomaru()')
        J("K.key('0')")
        J('K.tomaru()')
        J(f"K.ev('pointerdown',1,{cx},{cy})")
        J("K.q('.y [aria-pressed]').click()")
        g.wait_for_function("()=>!K.q('.y')")
        J("document.querySelector('.tools [data-k=pdf]').click()")
        g.wait_for_selector('.y-s canvas', timeout=30000)
        J('K.idle()')
        v = J(V)
        J(f'K.drag({x0},{cy},{x1},{cy},5,0)')
        J('K.idle()')
        want('指を置いたまま閉じて、開き直しても、めくれる', J(V) - v, 1)
        for i in range(3):
            op(g, 'book')
            v = J(V)
            J(f'K.drag({x0},{cy},{x1},{cy},5,0)')
            J('K.idle()')
            want(f'開いてすぐのなぞりで、めくれる（{i + 1}回目）', J(V) - v, 1)
        v = J(V)
        J(f"(async()=>{{for(let n=0;n<3;n++)for(let i=0,q=60*{-s};i<34;i++){{const e=new WheelEvent('wheel',{{deltaX:q,bubbles:true,cancelable:true}});Object.defineProperty(e,'timeStamp',{{value:1e6+(n*34+i)*16}});K.q('.y-stage').dispatchEvent(e);q*=.88;await K.W(16)}}}})()")
        J('K.idle()')
        want('トラックパッドで、惰性が残るうちに3回なぞる：3つ進む', J(V) - v, 3)
        J(f'K.pinch({cx},{cy},40,140,0,0)')
        J('K.tomaru()')
        a0 = J('K.bk()')
        v = J(V)
        J("K.key('ArrowDown')")
        J('K.tomaru()')
        a1 = J('K.bk()')
        want('拡大中の矢印で、紙が動く（めくらない）', [a1[1] < a0[1] - 20, J(V) - v], [True, 0])
        J(f"K.ev('pointerdown',1,{cx},{h * 0.18}),K.ev('pointerup',1,{cx},{h * 0.18})")
        J('K.tomaru()')
        want('拡大中に端の方を押すと、そこへ動く', J('K.bk()')[1] > a1[1] + 20, True)
        J("K.q('.y .vs button:nth-child(3)').click()")
        g.wait_for_function("()=>location.hash==='#story'")
        J('K.idle()')
        want('拡大したまま絵本へ：絵が出る', [J(E), round(J('K.z()'), 2)], [True, 1])
        J("K.key('PageDown')")
        J('K.idle()')
        J(f'K.pinch({cx},{cy},40,140,0,0)')
        g.wait_for_timeout(1500)
        L2 = 'en' if L != 'en' else 'ja'
        J("c=>{const s=K.q('.y-lang');s.value=c;s.dispatchEvent(new Event('change'))}", L2)
        g.wait_for_function("c=>K.q('.y').lang===c", arg=L2)
        J('K.idle()')
        want('拡大したまま言語を変える：絵が出る', [J(E), round(J('K.z()'), 2)], [True, 1])
        J("c=>{const s=K.q('.y-lang');s.value=c;s.dispatchEvent(new Event('change'))}", L)
        g.wait_for_function("c=>K.q('.y').lang===c", arg=L)
        J('K.idle()')
        J(f'K.pinch({cx},{cy},40,140,0,0)')
        g.wait_for_timeout(1500)
        J("K.q('.y [aria-pressed]').click()")
        g.wait_for_function("()=>!K.q('.y')")
        op(g, 'ehon')
        want('拡大したまま閉じて、開き直す：絵が出る', [J(E), J(V)], [True, 0])
        B = J("(()=>{const r=(K.q('.y-s:not([data-e])')).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        J(f'K.pinch({B[0]},{B[1]},40,100,0,0)')
        J('K.tomaru()')
        B2 = J("(()=>{const r=(K.q('.y-s:not([data-e])')).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
        want('表紙の真ん中を拡大しても、真ん中のまま', abs(B2[0] - B[0]) < 3, True)
        J("K.key('0')")
        J('K.tomaru()')
        J("K.rg(7,'input'),K.rg(null,'change')")
        J('K.idle()')
        g.wait_for_timeout(700)
        want('絵本のつまみを1回押した後、見本が残らない', J("K.q('.y-th').hidden"), True)
        T = "(()=>{const e=[...document.querySelectorAll('.y-s:not([data-e])')].pop().getBoundingClientRect();return [e.left+e.width*.45,e.top+e.height*.5]})()"
        tx, ty = J(T)
        J(f"(async()=>{{K.ev('pointerdown',1,{tx},{ty});await K.W(560);K.ev('pointerup',1,{tx},{ty})}})()")
        J('K.tomaru()')
        z = J('K.z()')
        v = J(V)
        want('絵本の文を長く押すと、文に寄る', z > 1.24, True)
        yo = cx - s * w * 0.35
        J(f"K.ev('pointerdown',1,{yo},{cy}),K.ev('pointerup',1,{yo},{cy})")
        J('K.idle()')
        want('寄ったまま、先の側を押すと、次の文へ', [J(V) - v, abs(J('K.z()') - z) < 0.01], [1, True])
        J('K.tomaru()')
        ok = J("(async()=>{for(let i=0;i<100;i++){const v=[...document.querySelectorAll('.y-k canvas')];if(v.length&&v.every(c=>c.width>=c.offsetWidth*devicePixelRatio*K.z()*.97))return true;await K.W(40)}return false})()")
        want('寄った所は、画面の細かさで描く', ok, True)
        J(f"(async()=>{{K.ev('pointerdown',1,{cx},{cy});await K.W(560);K.ev('pointerup',1,{cx},{cy})}})()")
        J('K.tomaru()')
        want('もう一度長く押すと、元の大きさ', round(J('K.z()'), 2), 1)
        op(g, 'book')
        J("K.rg(8,'input'),K.rg(null,'change')")
        J('K.idle()')
        t = J('K.sr()')
        want('読み上げの文の初めに、ページ', t.split('\n')[0].replace('–', '-').endswith(J('K.no()')), True)
        n = J("(()=>{const b=K.q('.y-n[data-w=%s]'),r=b.getBoundingClientRect();return [getComputedStyle(b).display!=='none',!!b.getAttribute('aria-label'),r.width>0]})()" % ('l' if rtl else 'r'))
        want('「次のページ」が、読み上げに残っている', n, [True, True, True])
        v = J(V)
        J("K.q('.y-n[data-w=%s]').click()" % ('l' if rtl else 'r'))
        J('K.idle()')
        want('それを押すと進む', J(V) - v, 1)
        t += '\n' + J('K.sr()')
        want('読み上げの文が、行ごとに切れていない', max((len(x) for x in t.split('\n'))) > 45, True)
        if tag in ('縦', '横'):
            v = J('K.no()')
            g.set_viewport_size(dict(width=h, height=w))
            J('K.tomaru()')
            J('K.idle()')
            g.set_viewport_size(dict(width=w, height=h))
            J('K.tomaru()')
            J('K.idle()')
            want('回して戻しても、同じページ', J('K.no()'), v)
        g.context.close()
        if tag == 'PC':
            g = new("Element.prototype.requestFullscreen=function(){return Promise.reject(new TypeError('x'))};")
            J = g.evaluate
            op(g, 'book')
            f = "[...document.querySelectorAll('.y-bot .ib')].find(b=>b.querySelector('.u-full'))"
            J(f + '.click()')
            J('K.tomaru()')
            q1 = J(f"[K.q('.y').classList.contains('im'),{f}.getAttribute('aria-pressed')]")
            J("K.key('Escape')")
            J('K.tomaru()')
            want('全画面を断られた時：広くして、Esc で戻る', [q1, J(f"[!!K.q('.y'),K.q('.y')&&K.q('.y').classList.contains('im'),{f}.getAttribute('aria-pressed')]")], [[True, 'true'], [True, False, 'false']])
            g.context.close()
            g = new('{const G=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:G.call(this,t,...a)}}')
            J = g.evaluate
            op(g, 'book')
            J("K.key('PageDown')")
            J('K.idle()')
            J("K.key('PageDown')")
            J('K.idle()')
            want('WebGL が無くても、めくれる', [J(V), J(E)], [2, True])
            g.context.close()
        if er:
            P.append(f'{BR} {L} {tag}：誤り {er[:3]}')
        b.close()
    return (('手触り', *a), P)

def yaru(q):
    return (one if q[0] == 1 else two)(q[1])
if __name__ == '__main__':
    N = []
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 4))) as ex:
        for a, p in ex.map(yaru, [(n, (L, t)) for L in LANGS for n in (1, 2) for t in MADO if n == 1 or '小' not in t]):
            print(*a, len(p), flush=True)
            N += p
    print('PROBLEMS', len(N))
    [print('  ', x) for x in N[:60]]
    sys.exit(1 if N else 0)
