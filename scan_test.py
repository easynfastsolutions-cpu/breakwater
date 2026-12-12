"""Offline dashboard tests plus optional real network smoke test."""
import os,sys,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
import server

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'),args=['--disable-gpu'])
    page=b.new_page(viewport=dict(width=390,height=844))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path(__file__).with_name('index.html').resolve().as_uri())
    ev=page.evaluate
    for mode in ['family','raw','top10']:
        ev('m=>change(m)',mode)
        for key in ev('db.assets.map(a=>a.id)'):
            ev('k=>pick(k)',key)
            ev('showVersion(1)')
            assert ev('record===later(record.mint)')
            assert ev('document.documentElement.scrollWidth<=innerWidth'),key
            assert ev('d.worst.left===d.p.filter(x=>x.r!==d.worst.r&&x.q!==d.worst.c).reduce((s,x)=>s+x.w,0)')
            if ev('record.p.some(x=>!mapped(x))'):
                ev('screenToggle()')
                assert ev('d.p.every(mapped)')
                assert ev('document.documentElement.scrollWidth<=innerWidth'),key
    ev("change('family');pick('tether')")
    assert ev('unmapped(d)>.996')
    page.locator('#filter').click()
    assert ev('d.gap===0&&d.T===1952612449')
    page.locator('#history tbody button').last.click()
    assert ev('filtered&&d.gap===0')
    page.locator('#filter').click()
    assert ev('d.p.some(flagged)')
    ev("scan('bad')")
    assert '32 bytes' in page.locator('#feedback').inner_text()
    page.route('https://api.geckoterminal.com/**',lambda r:r.fulfill(status=429))
    ev('scan(record.mint)')
    assert 'rate limit' in page.locator('#feedback').inner_text()
    assert ev('record===later(record.mint)')
    page.unroute('https://api.geckoterminal.com/**')
    assert not errors,errors
    print('PASS follow-up modes, filters, replay, mobile widths, failed scans')
    if '--online' in sys.argv:
        http=server.ThreadingHTTPServer(('127.0.0.1',0),server.App)
        threading.Thread(target=http.serve_forever,daemon=True).start()
        for target in [Path('index.html').resolve().as_uri(),'http://127.0.0.1:%s/'%http.server_port]:
            page.goto(target)
            ev("pick('pudgy-penguins')")
            ev('scan(record.mint)')
            print(target,page.locator('#feedback').inner_text(),ev('d.p.length'),flush=True)
            assert ev('!!record.checked')
            ev('scan(record.mint)')
            assert 'Cached' in page.locator('#feedback').inner_text()
            page.reload()
            assert ev('versions(record.mint).length>=3')
        http.shutdown()
        assert not errors,errors
    b.close()

