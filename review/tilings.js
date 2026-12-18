() => {
    // Enumerate labelled rectangle partitions by covering the first free slot.
    // Oracle: move/delete individual grid slots, then regroup equal labels.
    const root=document.querySelector('#editor');
    const stats={traces:[],unitToolbar:{checks:0,errors:0},plain:{checks:0,errors:0},keys:[],layouts:0, checks:0, errors:0, first:null, byOp:{}};
    const ops=[['deleteColumn',0],['deleteRow',0],['addColumn',0],['addColumn',1],['addRow',0],['addRow',1]];
    const cells = t=>Array.from(t.rows,r=>Array.from(r.cells,c=>[c.textContent,c.colSpan,c.rowSpan]));
    const encode = (a) => a.map((r,y)=>r.flatMap((v,x)=>{
        if(v==='') return [['',1,1]];
        if(r[x-1]===v || (y && a[y-1][x]===v)) return [];
        let w=1,h=1;
        while(r[x+w]===v) w++;
        while(a[y+h]?.[x]===v) h++;
        return [[v,w,h]];
    }));
    const transpose=a=>a[0].map((_,j)=>a.map(row=>row[j]));
    function expect(a,label,op,after) {
        const byRow=op.endsWith('Row'), lines=byRow?transpose(a):a;
        const row=lines.find(r=>r.includes(label));
        let at=row.indexOf(label);
        if(op==='addColumn' && after) at=row.lastIndexOf(label)+1;
        if(op==='addRow' && after) at++;
        const del=op.startsWith('delete');
        if(del && lines[0].length===1) return [];
        const changed=lines.map(r=>{
            const v=r.slice();
            if(del) v.splice(at,1);
            else v.splice(at,0, at && r[at-1]===r[at]?r[at]:'');
            return v;
        });
        return encode(byRow?transpose(changed):changed);
    }
    const sel=getSelection();
    function test(a,n) {
        stats.layouts++;stats.keys.push(a.map(r=>r.join("")).join("/"));
        const html='<table>'+encode(a).map(row=>'<tr>'+row.map(([s,w,h])=>
            '<td colspan="'+w+'" rowspan="'+h+'">'+s+'</td>').join('')+'</tr>').join('')+'</table>';
        for(let i=1;i<=n;i++) for(const [op,after] of ops) {
            const label=String(i), id=op+after;
            const unitToolbar=a.flat().filter(v=>v===label).length===1 && (after===1 || op.startsWith('delete'));
            const plain=a.length*a[0].length===n;
            const target=expect(a,label,op,after);
            Editor.load(html);
            const c=Array.from(root.querySelectorAll('td')).find(c=>c.textContent===label);
            sel.collapse(c.querySelector('p'),0);
            Editor[op](!!after);
            Editor.load(Editor.serialize());
            const t=root.querySelector('table');
            const result=t?cells(t):[];
            stats.traces.push([stats.keys.at(-1),label,id,t ? result : null,JSON.stringify(target)===JSON.stringify(result) && !!(target.length || !t)]);
            const s=stats.byOp[id]??={checks:0,errors:0};
            s.checks++;stats.checks++;
            if(unitToolbar) stats.unitToolbar.checks++;
            if(plain) stats.plain.checks++;
            if(JSON.stringify(target)!==JSON.stringify(result)||(!target.length && t)) {
                if(!stats.first) stats.first={input:a.map(r=>r.slice()),label,id,target,result};
                stats.errors++;s.errors++;
                if(unitToolbar) stats.unitToolbar.errors++;
                if(plain) stats.plain.errors++;
            }
        }
    }
    for(let H=1;H<=3;H++) for(let W=1;W<=3;W++) {
        const a=Array.from({length:H},()=>Array(W).fill(null));
        function visit(n) {
            const y=a.findIndex(r=>r.includes(null));
            if(y<0) return test(a,n);
            const x=a[y].indexOf(null);
            for(let yy=y;yy<H;yy++) for(let xx=x;xx<W;xx++) {
                const rows=a.slice(y,yy+1);
                if(rows.some(r=>r.slice(x,xx+1).some(Boolean))) continue;
                for(const r of rows) r.fill(String(n+1),x,xx+1);
                visit(n+1);
                for(const r of rows) r.fill(null,x,xx+1);
            }
        }
        visit(0);
    }
    return stats;
}
