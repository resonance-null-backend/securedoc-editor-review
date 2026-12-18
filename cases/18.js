async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const paste = s=>DocHtml.pasteAction({items:[],getData:t=>t==='text/plain'?s:''}).text;
    const multi='$$x$$ and $$y$$';
    check(18,'two separate formulas are not a single formula',paste(multi),multi);
    return out;
}
