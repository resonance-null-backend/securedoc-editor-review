from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from fixtures import samples

HERE=Path(__file__).resolve().parent
def run(browser,tree,results,label,grid=True):
    context=browser.new_context(offline=True,viewport={'width':1500,'height':930})
    p=context.new_page()
    p.set_default_timeout(6000)
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto((tree/'index.html').resolve().as_uri())
    p.locator('#tab-btn-new').click()
    p.locator('#create-btn').click()
    p.locator('#editor').wait_for()
    p.evaluate("""() => Editor.load('<p>Before</p><table><tr><th colspan="2">H</th></tr><tr><td>A</td><td>B</td></tr></table><p>After</p>')""")
    p.locator('#editor td').last.click()
    before=p.evaluate('Editor.serialize()')
    if label=='original': p.locator('#editor').screenshot(path=results/'before.png')
    p.locator('#col-del').click()
    after=p.evaluate('Editor.serialize()')
    p.evaluate('s=>Editor.load(s)', after)
    p.locator('#editor').screenshot(path=results/(label+'.png'))
    ui={'before':before,'after':after,'reload':p.evaluate('Editor.serialize()')}
    files=dict(samples())
    cases=p.evaluate((HERE/'cases.js').read_text(),files)
    controls=p.evaluate((HERE/'controls.js').read_text(),files)
    if not all(r['ok'] for r in controls['out']): print('control failures', [r for r in controls['out'] if not r['ok']])
    p.locator('#editor td').last.click()
    p.locator('#col-del').click()
    controls['pastedAfterDelete']=p.evaluate('Editor.serialize()')
    data={'chrome':browser.version,'controls':controls,'ui':ui,'cases':cases}
    if label=='fixed':
        data['extras']=p.evaluate((HERE/'extras.js').read_text())
        print('extra failures',[x for x in data['extras'] if not x['ok']])
    if grid:
        data['tilings']=p.evaluate((HERE/'tilings.js').read_text())
        traces=data['tilings'].pop('traces')
        import gzip
        (results/(label+'.json.gz')).write_bytes(gzip.compress(json.dumps(traces,separators=(',',':')).encode(),mtime=0))
    context.close()
    if errors: raise RuntimeError(errors[:4])
    (results/(label+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(label,sum(x['ok'] for x in cases),len(cases),data.get('tilings',{}).get('errors'))
    return data

if __name__=='__main__':
    import sys
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',headless=True) as b:
        d=run(b,Path(sys.argv[1]),HERE/'evidence',sys.argv[2],len(sys.argv)>3)
        for t in d['cases']:
            if not t['ok']: print(t['id'],t['label'],repr(t.get('actual')))
