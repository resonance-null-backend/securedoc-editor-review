"""Exercise Import via the application's own file input and inspect editor round trips."""
from base64 import b64decode
from fixtures import samples

def import_ui(browser,tree):
    out={}
    for key,encoded in samples():
        with browser.new_context(offline=True) as ctx:
            p=ctx.new_page()
            p.set_default_timeout(10000)
            errors=[]
            p.on('pageerror',lambda e: errors.append(str(e)))
            p.goto((tree/'index.html').resolve().as_uri())
            p.locator('#tab-btn-import').click()
            p.locator('#import-file').set_input_files({
                'name':key+'.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'buffer':b64decode(encoded)})
            p.locator('#editor').wait_for()
            html=p.evaluate('Editor.serialize()')
            p.evaluate('h=>Editor.load(h)',html)
            out[key]=p.evaluate('Editor.serialize()')
            assert html==out[key],(key,html,out[key])
            assert not errors,errors[:3]
    return out

if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    from pathlib import Path
    import sys
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',headless=True) as b:
        print(import_ui(b,Path(sys.argv[1])))
