"""Replay a single evidence PR against a local clone, with only its named change."""
import json, sys, tempfile, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'review'))
from replay import HEAD, extract, call
from fixtures import samples
from playwright.sync_api import sync_playwright

def run(repo, task, browser):
    example=json.loads(task.with_suffix('.json').read_text())
    assert example['base']==HEAD
    with tempfile.TemporaryDirectory() as td:
        old=Path(td)/'old'
        new=Path(td)/'new'
        extract(repo,old)
        shutil.copytree(old,new)
        call(['git','apply',str(ROOT/'changes'/(example['change']+'.patch'))],new)
        for folder,key in [(old,'original'),(new,'fixed')]:
            page=browser.new_page(offline=True)
            errors=[]
            page.on('pageerror',lambda e: errors.append(str(e)))
            try:
                page.goto((folder/'index.html').as_uri())
                page.locator('#tab-btn-new').click(timeout=6000)
                page.locator('#create-btn').click(timeout=6000)
                page.locator('#editor').wait_for(timeout=6000)
                sample=example.get('fixture')
                files={sample:dict(samples())[sample]} if sample else {}
                result=page.evaluate(task.read_text(),files)
                assert not errors,errors[:2]
                assert len(result)==1 and result[0]==example[key],(task,key,result)
                assert result[0]['ok']==(key=='fixed')
            finally:
                page.close()
        print('Reproduced',task.stem,example['change'],example['original']['label'])
if __name__=='__main__':
    if not __debug__ or len(sys.argv)<3: raise SystemExit('python3 verify_case.py /path/to/SecureDoc cases/01.js')
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',headless=True) as b:
        for path in sys.argv[2:]: run(Path(sys.argv[1]).resolve(), Path(path).resolve(), b)
