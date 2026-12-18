async files => {
    const out = [];
    function check(id, label, actual, expect) {
        out.push({id, label, actual, expect, ok:JSON.stringify(actual)===JSON.stringify(expect)});
    }
    const root = document.querySelector('#editor');
    const one = (selector) => root.querySelector(selector);
    const docs={};
    for (const [k,v] of Object.entries(files)) {
        const bytes=Uint8Array.from(atob(v), c=>c.charCodeAt(0));
        const doc=await Importer.importFile(new Blob([bytes]), k+'.docx');
        const dom=new DOMParser().parseFromString(doc.content,'text/html').body;
        docs[k]=dom;
    }
    check(14,'DOCX cell paragraphs retain layout',Array.from(docs.paragraphs.querySelectorAll('td > p'),p=>
        [p.textContent,p.style.textAlign]),[['First','center'],['',''],['Last','']]);
    return out;
}
