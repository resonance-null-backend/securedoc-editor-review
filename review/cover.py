"""Enumerate every rectangle exact cover with CaDiCaL. Independent of DOM layout."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys

def fingerprint(keys):
    assert len(set(keys))==len(keys)
    return sha256(('\n'.join(sorted(keys))+'\n').encode()).hexdigest()

def enumerate_covers(H,W,solver):
    rects=[{(i,j) for i in range(y,bottom) for j in range(x,right)}
           for y in range(H) for x in range(W)
           for bottom in range(y+1,H+1) for right in range(x+1,W+1)]
    points={(i,j) for i in range(H) for j in range(W)}
    clauses=[]
    for p in sorted(points):
        options=[k for k,r in enumerate(rects,1) if p in r]
        clauses.append(options)
        clauses.extend([-i,-j] for i,j in combinations(options,2))
    keys=[]
    while True:
        cnf='p cnf %s %s\n'%(len(rects),len(clauses))+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
        call=subprocess.run([solver,'-q'],input=cnf,capture_output=True,text=True,timeout=10)
        if call.returncode==20 and 's UNSATISFIABLE' in call.stdout: break
        assert call.returncode==10 and 's SATISFIABLE' in call.stdout, (call.stdout,call.stderr)
        model=[int(s) for l in call.stdout.splitlines() if l.startswith('v ') for s in l.split()[1:] if int(s)>0]
        chunks=sorted((rects[k-1] for k in model),key=min)
        assert set().union(*chunks)==points and sum(map(len,chunks))==H*W
        labels={p:str(i) for i,r in enumerate(chunks,1) for p in r}
        keys.append('/'.join(''.join(labels[y,x] for x in range(W)) for y in range(H)))
        clauses.append([-i for i in model])  # exact covers cannot contain a different exact cover
    return keys,sha256(cnf.encode()).hexdigest()

def run(out,solver='cadical'):
    result={'solver':subprocess.check_output([solver,'--version'],text=True).strip(),'grids':{}}
    keys=[]
    for h in range(1,4):
        for w in range(1,4):
            got,terminal=enumerate_covers(h,w,solver)
            result['grids'][f'{h}x{w}']={'count':len(got),'terminal':'UNSAT','cnf_sha256':terminal}
            keys.extend(got)
    result.update(total=len(keys),sha256=fingerprint(keys),layouts=sorted(keys))
    (out/'sat.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['total'],result['sha256'])
    return result
if __name__=='__main__':
    run(Path(sys.argv[1]))
