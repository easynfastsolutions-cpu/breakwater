"""Cross-check all 144 permutations and the new browser interactions."""
from activity_check import ROOT,analyze,load,dates
from playwright.sync_api import sync_playwright
import os

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--disable-gpu'])
    page=browser.new_page(viewport={'width':1280,'height':850})
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto((ROOT/'index.html').resolve().as_uri())
    page.set_default_timeout(5000)
    ev=page.evaluate
    assets=load('followup.json')['assets']
    assert ev("record.s==='PENGU'&&view===3"),errors
    for mode in ('family','raw','top10'):
        for mapped in (False,True):
            data=ev("""([m,f])=>follow.assets.map(a=>{
                const v=solve({...a,p:a.p.filter(x=>!f||mapped(x))},m);
                const {best,totals}=exposure(v);
                return {totals:metrics.map(k=>totals[k]),winners:metrics.map(k=>metrics.map(j=>best[k][j]))}
            })""",[mode,mapped])
            for a,b in zip(assets,data,strict=True):
                assert b==analyze(a['p'],mode,mapped),(a['s'],mode,mapped)
    p=next(x for x in assets if x['s']=='PENGU')
    if (ROOT/'daily.json').exists():
        assert ev('dailyRows(d).map(x=>x.gap)')==[g for _,_,g in dates(p,load('daily.json'))]
    for value in ['null','0']:
        assert ev('!exposure({...d,p:d.p.map(x=>({...x,volume:'+value+'}))}).best.volume')
    for metric in ['w','swaps','volume']:
        page.locator('[data-objective="'+metric+'"]').click()
        assert ev('focusMetric')==metric
    assert '59.69 pp' in page.locator('.finding').inner_text()
    page.locator('#filter').click()
    assert '59.91 pp' in page.locator('.finding').inner_text()
    page.locator('#filter').click()
    with page.expect_download() as download:page.locator('.top .btn').click()
    assert download.value.path().read_bytes().startswith(b'\x89PNG')
    page.locator('.results .link').click()
    assert ev("view===0&&selected.r==='orca'&&d.label(selected.c)==='USDC'")
    page.locator('[data-view="3"]').click()
    for width in (320,390,768,1024,1440):
        page.set_viewport_size({'width':width,'height':850})
        for token in ('pudgy-penguins','tether','bonk'):
            page.select_option('.titlepick',token)
            assert ev('document.documentElement.scrollWidth<=innerWidth'),(width,token)
    assert not errors,errors
    print('PASS 144 objective comparisons, replay, incomplete data, filtering, PNG, matrix, responsive views')
    browser.close()
