"""Optional replay with a matching Lean, leanchecker, leanexport and Nanoda in PATH."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, os, re, shutil, subprocess as sp
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    if not __debug__: raise RuntimeError('Run without -O')
    src=Path(__file__).resolve().with_name('Grid.lean')
    required={'SecureDocGrid.'+t for t in re.findall(r'^theorem (\w+)',src.read_text(),re.M)}
    allowed=['Classical.choice','Quot.sound','propext']
    assert len(required)==15
    with TemporaryDirectory() as work:
        w=Path(work)
        shutil.copyfile(src,w/src.name)
        env=dict(os.environ,LEAN_PATH=work,LEAN_NUM_THREADS='1')
        def call(*args,stdout=sp.PIPE):
            return sp.run(args,env=env,cwd=w,check=True,stdout=stdout,timeout=140,text=True).stdout
        version=call('lean','--version').strip()
        call('lean','-j1','-DwarningAsError=true','-o','Grid.olean','Grid.lean')
        export=w/'grid.ndjson'
        with export.open('w') as f:
            call('leanexport','Grid','--',*sorted(required),stdout=f)
        ids={0:''}
        thms=set()
        axioms=set()
        with export.open() as f:
            meta=json.loads(next(f))['meta']
            assert meta['lean']['githash'] in version and meta['format']['version']=='3.1.0'
            for line in f:
                rec=json.loads(line)
                if 'in' in rec:
                    val=rec.get('str',rec.get('num'))
                    ids[rec['in']]=(ids[val['pre']]+'.'+str(val.get('str',val.get('i')))).lstrip('.')
                elif 'axiom' in rec:
                    assert not rec['axiom']['isUnsafe']
                    axioms.add(ids[rec['axiom']['name']])
                elif 'thm' in rec:
                    thm=rec['thm']
                    if type(thm.get('value')) is int: thms.add(ids[thm['name']])
        assert required <= thms and sorted(axioms)==allowed
        config=dict(export_file_path=export.name,use_stdin=False,permitted_axioms=allowed,
                    unpermitted_axiom_hard_error=True,num_threads=1,nat_extension=True,
                    string_extension=True,print_success_message=True,pp_output_path='axioms.txt')
        (w/'config.json').write_text(json.dumps(config))
        (w/'axioms.txt').touch()
        result=call('nanoda_bin','config.json').strip()
        assert re.fullmatch(r'Checked [1-9]\d* declarations with no errors',result),result
        print(result,file=__import__('sys').stderr)
        replay=call('leanchecker','--fresh','--verbose','Grid').strip()
        print(json.dumps(dict(toolchain=version,source=digest(src),export=digest(export),names=sorted(required),
            axioms=sorted(axioms),nanoda=result,leanchecker=replay,leanchecker_exit=0,
            tools={t:digest(shutil.which(t)) for t in ('lean','leanchecker','leanexport','nanoda_bin')}),indent=2))
if __name__=='__main__': main()
