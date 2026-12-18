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
    check(2,'partial deletion preserves a merged cell',edit(
        '<tr><td>A</td><td>B</td><td>C</td></tr><tr><td>D</td><td colspan="2">E</td></tr>',
        'B','deleteColumn'),[['A','C'],['D','E']]);
    return out;
}
