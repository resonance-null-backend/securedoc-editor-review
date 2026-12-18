"""Mutation checks. A successful compilation of the modified proof is a failure."""
from pathlib import Path
import tempfile, os, re, subprocess as sp
def mutate(lean):
    src=Path(__file__).with_name('Grid.lean').read_text()
    trials={}
    with tempfile.TemporaryDirectory() as d:
        for key,needle,wrong,name in [
            ('cut-boundary','if b ≤ k then b','if b < k then b','cut_iff'),
            ('crossing','if s.lo < k then s.lo','if s.lo ≤ k then s.lo','insert_crossing')]:
            assert src.count(needle)==1
            fake=src.replace(needle,wrong)
            f=Path(d)/'Wrong.lean'
            f.write_text(fake)
            r=sp.run([lean,'-j1',f.name],cwd=d,capture_output=True,text=True,timeout=60)
            begin=fake[:fake.index('theorem '+name)].count('\n')+1
            stop=fake[:fake.index('\ntheorem ',fake.index('theorem '+name))].count('\n')+1
            loc=[l for l in r.stdout.splitlines() if (m:=re.match(r'Wrong.lean:(\d+):\d+: error',l)) and begin<=int(m[1])<=stop]
            assert r.returncode==1 and loc,(name,r.stdout[:400])
            trials[key]=dict(rejectedAt=name,edit=[needle,wrong],diagnostic=loc[0])
    return trials
