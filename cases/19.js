async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const paste = s=>DocHtml.pasteAction({items:[],getData:t=>t==='text/plain'?s:''}).text;
    check(19,'a power on a fraction applies to the whole quotient',paste('$$\\frac{2}{3}^{2}$$'),'((2)/(3))²');
    return out;
}
