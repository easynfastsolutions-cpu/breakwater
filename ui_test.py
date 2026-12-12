"""Optional browser regression tests. Install Python Playwright and Chromium."""
from pathlib import Path
import json,os
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
ref=json.loads((P/'audit.json').read_text())
bounds=json.loads((P/'bounds.json').read_text())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
    page=b.new_page(viewport=dict(width=1440,height=990))
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.goto((P/'index.html').as_uri())
    page.evaluate("pick('pudgy-penguins')")
    for mode in ('family','raw','top10'):
        page.evaluate('m=>change(m)',mode)
        check=page.evaluate("""all.map(v=>[v.a.id,v.T,v.worst.left,v.ind.left,v.greedy.left,v.cases.length,range(v),['low','observed','high'].map(k=>witness(v,k).left)])""")
        for (key,T,left,ind,greedy,n,limits,replay),r in zip(check,ref[mode]['items'],strict=True):
            assert [T,left,ind,greedy,n]==[r[k] for k in ('total','left','ind','greedy','count')]
            assert limits==bounds[mode][key]
            assert replay==[limits[0],left,limits[1]]
        for key,*_ in check:
            page.evaluate('k=>pick(k)',key)
            assert page.locator('.big').inner_text().endswith('%')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.evaluate("change('family');pick('pudgy-penguins')")
    page.locator('.comp').first.click()
    assert page.evaluate('selected===d.ind')
    page.locator('.matrix tbody tr').nth(1).locator('td').nth(1).locator('button').click()
    assert page.evaluate("selected.r===d.R[1].id&&selected.c===d.C[0].id")
    page.locator('#mint').select_option(index=1)
    page.locator('#venue').select_option(index=0)
    page.locator('[data-map=high]').click()
    assert 'Hypothetical' in page.locator('#map').inner_text()
    page.locator('[type=range]').fill('25')
    assert page.locator('#level').inner_text()=='25%'
    with page.expect_download() as dl:page.locator('.top .btn').click()
    assert dl.value.path().read_bytes().startswith(b'\x89PNG')
    page.locator('[data-view="1"]').click()
    page.locator('#search').fill('bonk')
    assert page.locator('#entries tr').count()==1
    page.locator('#entries button').click()
    assert page.evaluate('d.a.s')=='BONK'
    page.set_viewport_size({'width':390,'height':844})
    for i in (0,1,2):
        page.evaluate('i=>go(i)',i)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    print('PASS - all modes, all tokens, low/observed/high constructions, controls, export, navigation, mobile widths')
    b.close()
