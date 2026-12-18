async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const pair='<tr><td>A</td><td>B</td></tr>';
    const round = html => { Editor.load(html);const saved=Editor.serialize();Editor.load(saved);return saved; };
    round('<table>\n<tbody>\n'+pair+'\n</tbody></table>');
    check(10,'source indentation must not create visible lines',root.querySelectorAll(':scope > br').length,0);
    return out;
}
