async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const pair='<tr><td>A</td><td>B</td></tr>';
    const round = html => { Editor.load(html);const saved=Editor.serialize();Editor.load(saved);return saved; };
    round('<div style="font-family:Roboto Flex"><div style="font-family:Roboto Serif"><p><b style="font-family:Roboto Flex">A</b> B</p></div><p>C</p></div>');
    check(9,'explicit return to base font inside a different family',getComputedStyle(one('b')).fontFamily.replaceAll('"',''),'Roboto Flex');
    return out;
}
