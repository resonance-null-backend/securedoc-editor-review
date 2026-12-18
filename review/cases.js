async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const rows = () => one('table') ? Array.from(one('table').rows, r =>
        Array.from(r.cells, c=> c.textContent+(c.colSpan>1?'×'+c.colSpan:'')+
                    (c.rowSpan>1?'↓'+c.rowSpan:''))) : [];
    function edit(html, target, method) {
        Editor.load('<table>'+html+'</table>');
        const cell = Array.from(root.querySelectorAll('td,th')).find(c=>c.textContent===target);
        if (!cell) throw new Error('test setup: no cell '+target);
        window.getSelection().collapse(cell.querySelector('p') || cell,0);
        Editor[method](true);
        const saved=Editor.serialize();
        Editor.load(saved);
        return rows();
    }
    const head='<tr><th colspan="2">H</th></tr>';
    const pair='<tr><td>A</td><td>B</td></tr>';
    const vertical='<tr><td rowspan="2">A</td><td>B</td></tr><tr><td>C</td></tr>';
    check(1,'single header is not a one-column table',edit(head+pair,'B','deleteColumn'),[['H'],['A']]);
    check(2,'partial deletion preserves a merged cell',edit(
        '<tr><td>A</td><td>B</td><td>C</td></tr><tr><td>D</td><td colspan="2">E</td></tr>',
        'B','deleteColumn'),[['A','C'],['D','E']]);
    check(3,'earlier rowspan shifts the target column',edit(vertical,'C','deleteColumn'),[['A↓2'],[]]);
    edit('<tr><td><table><tr><td>X</td><td>Y</td></tr></table></td><td>B</td></tr>','B','deleteColumn');
    check(4,'inner table is a different edit scope',one('table table')?.textContent,'XY');
    check(5,'insertion inside a spanning header',edit(head+pair,'A','addColumn'),[['H×3'],['A','','B']]);
    check(6,'inserted row covers logical width',edit(head+pair,'H','addRow'),[['H×2'],['',''],['A','B']]);
    check(7,'deleting through an older rowspan must shorten it',edit(vertical+
        '<tr><td>D</td><td>E</td></tr>','C','deleteRow'),[['A','B'],['D','E']]);
    check(8,'rowspan anchor must survive in next row',edit(vertical,'B','deleteRow'),[['A','C']]);
    const round = html => { Editor.load(html);const saved=Editor.serialize();Editor.load(saved);return saved; };
    round('<div style="font-family:Roboto Flex"><div style="font-family:Roboto Serif"><p><b style="font-family:Roboto Flex">A</b> B</p></div><p>C</p></div>');
    check(9,'explicit return to base font inside a different family',getComputedStyle(one('b')).fontFamily.replaceAll('"',''),'Roboto Flex');
    round('<table>\n<tbody>\n'+pair+'\n</tbody></table>');
    check(10,'source indentation must not create visible lines',root.querySelectorAll(':scope > br').length,0);
    round('<pre>\n\nCode</pre>');
    check(11,'leading newline in a pre block survives reload',one('pre').textContent,'\nCode');
    const v='<span style="color:red"><span style="font-weight:bold">X</span></span>';
    const a=round('<p>'+v+v+'</p>');
    check(12,'nested style canonicalization reaches a fixed point',[Editor.serialize()===a,root.textContent],[true,'XX']);
    const docs={};
    for (const [k,v] of Object.entries(files)) {
        const bytes=Uint8Array.from(atob(v), c=>c.charCodeAt(0));
        const doc=await Importer.importFile(new Blob([bytes]), k+'.docx');
        const dom=new DOMParser().parseFromString(doc.content,'text/html').body;
        docs[k]=dom;
    }
    const pic=docs.picture;
    pic.querySelector('img')?.replaceWith('[IMG]');
    check(13,'DOCX mixed run retains drawing order',pic.textContent,'Left[IMG]Right');
    check(14,'DOCX cell paragraphs retain layout',Array.from(docs.paragraphs.querySelectorAll('td > p'),p=>
        [p.textContent,p.style.textAlign]),[['First','center'],['',''],['Last','']]);
    check(15,'DOCX tracked deletion of an entire row',docs.tracked.textContent,'New');
    check(16,'DOCX compatibility fallback selected exactly once',docs.alternate.textContent,'Visible');
    check(17,'DOCX whitespace-only run is real content',docs.spaces.textContent,'\t\u00a0');
    const paste = s=>DocHtml.pasteAction({items:[],getData:t=>t==='text/plain'?s:''}).text;
    const multi='$$x$$ and $$y$$';
    check(18,'two separate formulas are not a single formula',paste(multi),multi);
    check(19,'a power on a fraction applies to the whole quotient',paste('$$\\frac{2}{3}^{2}$$'),'((2)/(3))²');
    check(20,'a named Greek symbol followed by a subscript',paste('$$\\alpha_i+\\pi2$$'),'α_i+π2');
    return out;
}
