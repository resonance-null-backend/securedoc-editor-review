"""Reproduce the paired test from a local Git object. Never touch the input worktree."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, os, re, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
from check import run as browser_tests
from word_ui import import_ui
from cover import run as sat, fingerprint
HERE=Path(__file__).resolve().parent
HEAD='6195b3caf59c6cf7e9ca9b20c2071fbe9540e0bd'
SAME_TREE='d972e9a6f682940f8fdad209d335d8dae5d63a02'
TREE='8100db4f518b344aea6555d75c4cca77d55ac18d'
FILES=['js/editor-core.js','js/doc-html.js','js/import.js']

def call(cmd,cwd=None):
    return subprocess.run(cmd,cwd=cwd,check=True,stdout=subprocess.PIPE).stdout

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def revision(repo):
    for rev in (HEAD,SAME_TREE):
        proc=subprocess.run(['git','rev-parse','--verify','--quiet',rev+'^{tree}'],cwd=repo,capture_output=True)
        if proc.returncode==0 and proc.stdout.decode().strip()==TREE: return rev
    raise ValueError('Neither reviewed commit is available. See the pinned clone in README.md.')

def extract(repo,base):
    # Reconstruct the pinned browser app only. No checkout filters or repository scripts.
    records=call(['git','ls-tree','-r','-z',revision(repo),'index.html','js','css','icons'],repo)
    for rec in records.split(b'\0'):
        if not rec: continue
        meta,rel=rec.decode().split('\t',1)
        mode,kind,blob=meta.split()
        assert kind=='blob' and mode=='100644' and not Path(rel).is_absolute() and '..' not in Path(rel).parts
        path=base/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(call(['git','cat-file','blob',blob],repo))

def lean(tool,out,name):
    version=call([tool,'--version']).decode().strip()
    log=call([tool,'-j1','-DwarningAsError=true','Grid.lean'],HERE).decode()
    (out/name).write_text(log)
    thms=re.findall(r"^theorem (\w+)",(HERE/'Grid.lean').read_text(),flags=re.M)
    assert len(thms)==15 and 'sorryAx' not in log
    for thm in thms:
        lines=[l for l in log.splitlines() if l.startswith("'SecureDocGrid."+thm+"' ")]
        assert len(lines)==1,thm
        line=lines[0]
        if line.endswith('does not depend on any axioms'): continue
        assert 'depends on axioms: [' in line and line.endswith(']')
        assert set(line.split('[')[1][:-1].split(', '))<={'Classical.choice','propext','Quot.sound'}
    return version

def main(repo,out):
    if not __debug__: raise RuntimeError('Run without -O')
    out.mkdir(parents=True,exist_ok=False)
    patch=HERE/'securedoc.patch'
    with TemporaryDirectory() as d:
        base=Path(d)/'base'
        target=Path(d)/'fixed'
        extract(repo,base)
        shutil.copytree(base,target)
        call(['git','apply','--check',str(patch)],target)
        call(['git','apply',str(patch)],target)
        assert sorted(str(f.relative_to(target)) for f in target.rglob('*') if f.is_file() and sha(f)!=sha(base/f.relative_to(target)))==sorted(FILES)
        versions=[lean(os.environ.get('LEAN','lean'),out,'lean.log')]
        if os.environ.get('LEAN_ALT'): versions.append(lean(os.environ['LEAN_ALT'],out,'lean437.log'))
        from negatives import mutate
        (out/'mutations.json').write_text(json.dumps(mutate(os.environ.get('LEAN','lean')),indent=2))
        cert=sat(out,os.environ.get('CADICAL','cadical'))
        with sync_playwright() as pw,pw.chromium.launch(channel=os.environ.get('CHANNEL','chrome'),headless=True) as b:
            original=browser_tests(b,base,out,'original')
            fixed=browser_tests(b,target,out,'fixed')
            word={name:import_ui(b,tree) for name,tree in [('original',base),('fixed',target)]}
        (out/'word-ui.json').write_text(json.dumps(word,indent=2)+'\n')
        a,z=word['original'],word['fixed']
        assert a['control']==z['control'] and all(a[k]!=z[k] for k in a if k!='control')
        assert z['picture'].startswith('<p>Left<img') and z['picture'].endswith('>Right</p>')
        assert 'text-align: center' in z['paragraphs'] and 'First</p><p><br></p><p>Last' in z['paragraphs']
        assert 'New' in z['tracked'] and 'Old' not in z['tracked']
        assert z['alternate']=='<p>Visible</p>' and z['spaces']=='<p>\t&nbsp;</p>'
        for side in [original,fixed]:
            grid=side['tilings']
            assert sorted(grid['keys'])==cert['layouts'] and fingerprint(grid['keys'])==cert['sha256']
            assert grid['checks']==12264 and grid['layouts']==411
            assert grid['plain']['errors']==0
            assert len(side['controls']['out'])==15 and all(r['ok'] for r in side['controls']['out'])
            assert side['ui']['reload']==side['ui']['after']
            assert [r['id'] for r in side['cases']]==list(range(1,21))
        assert original['ui']['before']==fixed['ui']['before']
        assert '<table' not in original['ui']['after'] and '<p>A</p>' in fixed['ui']['after']
        assert '<table' not in original['controls']['pastedAfterDelete']
        assert '<p>A</p>' in fixed['controls']['pastedAfterDelete']
        assert original['controls']['formulaResult']=='(2)/(3)²' and fixed['controls']['formulaResult']=='((2)/(3))²'
        assert all(not x['ok'] and y['ok'] and x['expect']==y['expect'] for x,y in zip(original['cases'],fixed['cases']))
        assert original['tilings']['errors']>0 and fixed['tilings']['errors']==0
        assert len(fixed['extras'])==10 and all(r['ok'] for r in fixed['extras'])
        summary={'commit':revision(repo),'patch':sha(patch),'chrome':fixed['chrome'],'lean':versions,'theorems':15,
                 'cadical':cert['solver'],'layoutDigest':cert['sha256'],'targetedFailures':[20,0],
                 'unchangedControls':15,'postPatchChecks':10,
                 'files':{f:[sha(base/f),sha(target/f)] for f in FILES},
                 'matrix':[{k:v for k,v in x['tilings'].items() if k not in ('first','keys')} for x in [original,fixed]]}
        call(['git','apply','--reverse',str(patch)],target)
        assert all(sha(base/f)==sha(target/f) for f in FILES)
        summary['reverseRestoresFiles']=True
        from independent import run as crosscheck
        crosscheck(out)
        (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
        print('PASS',summary['matrix'][0]['unitToolbar'],summary['matrix'][1]['unitToolbar'])

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('python3 -B replay.py LOCAL_REPO NEW_RESULTS_FOLDER')
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
