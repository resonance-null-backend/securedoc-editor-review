async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const paste = s=>DocHtml.pasteAction({items:[],getData:t=>t==='text/plain'?s:''}).text;
    check(20,'a named Greek symbol followed by a subscript',paste('$$\\alpha_i+\\pi2$$'),'α_i+π2');
    return out;
}
