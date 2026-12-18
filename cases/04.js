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
    edit('<tr><td><table><tr><td>X</td><td>Y</td></tr></table></td><td>B</td></tr>','B','deleteColumn');
    check(4,'inner table is a different edit scope',one('table table')?.textContent,'XY');
    return out;
}
