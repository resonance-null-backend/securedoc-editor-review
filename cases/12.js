async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const pair='<tr><td>A</td><td>B</td></tr>';
    const round = html => { Editor.load(html);const saved=Editor.serialize();Editor.load(saved);return saved; };
    const v='<span style="color:red"><span style="font-weight:bold">X</span></span>';
    const a=round('<p>'+v+v+'</p>');
    check(12,'nested style canonicalization reaches a fixed point',[Editor.serialize()===a,root.textContent],[true,'XX']);
    return out;
}
