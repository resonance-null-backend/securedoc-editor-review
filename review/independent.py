"""Enumerate internal joins, then check every observed outcome by interval arithmetic."""
from pathlib import Path
import collections, gzip, json, sys

OPS = ('deleteColumn0','deleteRow0','addColumn0','addColumn1','addRow0','addRow1')

def partitions(h,w):
    # Every tiled grid can be formed by joining adjacent slots inside each cell.
    edges=[(i,i+d) for i in range(w*h) for d in
           (([1] if i%w+1<w else [])+([w] if i+w<w*h else []))]
    unique={}
    for mask in range(1<<len(edges)):
        color=list(range(w*h))
        for bit,(i,j) in enumerate(edges):
            if mask>>bit&1:
                a,b=color[i],color[j]
                color=[a if c==b else c for c in color]
        tags={c:str(j) for j,c in enumerate(dict.fromkeys(color),1)}
        boxes={}
        for c,tag in tags.items():
            slots=[divmod(i,w) for i,v in enumerate(color) if v==c]
            y,x=zip(*slots)
            if (max(x)-min(x)+1)*(max(y)-min(y)+1)!=len(slots): break
            boxes[tag]=[(min(x),max(x)+1),(min(y),max(y)+1)]
        else:
            key='/'.join(''.join(tags[v] for v in color[r:r+w]) for r in range(0,len(color),w))
            unique[key]=boxes
    return 1<<len(edges),unique

def outcome(boxes,tag,op,w,h):
    axis=int('Row' in op)
    size=[w,h]
    add=op.startswith('add')
    at=boxes[tag][axis][0]
    if op.endswith('1'):
        at=at+1 if axis else boxes[tag][0][1]
    if not add and size[axis]==1: return None
    size[axis]+=1 if add else -1
    rows=[[] for _ in range(size[1])]
    free=set(range(size[1-axis]))
    def place(xy,name):
        (x,x1),(y,y1)=xy
        rows[y].append((x,[name,x1-x,y1-y]))
    for name,pair in boxes.items():
        updated=pair.copy()
        lo,hi=pair[axis]
        if add:
            if lo<at<hi: free.difference_update(range(*pair[1-axis]))
            updated[axis]=(lo+(lo>=at),hi+(hi>at))
        else:
            updated[axis]=(lo-(lo>at),hi-(hi>at))
        if updated[axis][0]<updated[axis][1]: place(updated,name)
    if add:
        for i in free:
            p=[(at,at+1),(i,i+1)]
            place(p[::-1] if axis else p,'')
    return [[cell for _,cell in sorted(r)] for r in rows]

def run(folder):
    expected={}
    counts={}
    masks=0
    for h in range(1,4):
        for w in range(1,4):
            n,grids=partitions(h,w)
            counts[f'{h}x{w}']=len(grids)
            masks+=n
            for key,boxes in grids.items():
                expected[key,]=None
                for tag in boxes:
                    for op in OPS: expected[key,tag,op]=outcome(boxes,tag,op,w,h)
    layouts=sorted(k[0] for k in expected if len(k)==1)
    assert layouts==json.loads((folder/'sat.json').read_text())['layouts']
    for k in layouts: del expected[k,]
    assert len(expected)==12264
    report=dict(masks=masks,counts=counts,layouts=len(layouts),edits=len(expected))
    for side in ['original','fixed']:
        seen=set()
        failed=collections.Counter()
        for key,tag,op,actual,ok in json.loads(gzip.decompress((folder/(side+'.json.gz')).read_bytes())):
            k=(key,tag,op)
            assert k not in seen
            seen.add(k)
            correct=expected[k]==actual
            assert correct==ok,(side,k,expected[k],actual)
            if not correct: failed[op]+=1
        assert seen==set(expected)
        stats=json.loads((folder/(side+'.json')).read_text())['tilings']
        assert sorted(stats['keys'])==layouts
        assert sum(failed.values())==stats['errors']
        assert all(failed[op]==stats['byOp'][op]['errors'] for op in OPS)
        report[side]=dict(disagreementsWithJSVerdict=0,appMismatches=sum(failed.values()))
    (folder/'independent.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    print(run(Path(sys.argv[1])))
