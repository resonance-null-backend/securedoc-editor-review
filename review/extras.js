() => {
    const root=document.querySelector('#editor'), results=[];
    function check(name,condition) {results.push({name,ok:!!condition});}
    function edit(html,target,op,after=true) {
        Editor.load('<table>'+html+'</table>');
        const t=root.querySelector('table');
        const cell=Array.from(t.querySelectorAll('td,th')).find(c=>c.textContent===target);
        getSelection().collapse(cell.querySelector('p') || cell,0);
        Editor[op](after);
        Editor.load(Editor.serialize());
        return root.querySelector('table');
    }
    const two='<tr><td>A</td><td>B</td></tr>';
    const nested='<tr><td><table><tr><td>X</td><td>Y</td></tr></table></td><td>B</td></tr>';
    let t=edit(nested,'B','addColumn');
    check('nested table untouched by column insert',t.rows[0].cells.length===3 && t.querySelector('table').rows[0].cells.length===2);
    t=edit(nested,'Y','deleteColumn');
    check('inner edit cannot remove outer columns',t.rows[0].cells.length===2 && t.textContent==='XB');
    check('nested rows cannot keep deleted outer table alive',!edit(nested,'B','deleteRow'));
    t=edit('<colgroup><col span="2"></colgroup>'+two,'A','deleteColumn');
    check('explicit col shrinks',t.querySelector('col').span===1);
    t=edit('<colgroup span="2"></colgroup>'+two,'A','addColumn');
    check('explicit colgroup expands',t.querySelector('colgroup').span===3);
    t=edit('<thead><tr><th colspan="2">H</th></tr></thead><tbody>'+two+'</tbody><tfoot><tr><td>C</td><td>D</td></tr></tfoot>','B','deleteColumn');
    check('header body footer retain logical coordinates',t?.textContent==='HAC' && t.rows.length===3);
    t=edit('<tr><td rowspan="2">X</td><td>Y</td></tr><tr><td>Z</td></tr>','Y','addRow');
    check('row insertion respects prior coverage',t.rows[0].cells[0].rowSpan===3 && t.rows[1].cells.length===1);
    t=edit('<tr><td colspan="100">H</td></tr><tr>'+'<td>A</td>'.repeat(100)+'</tr>','A','addColumn');
    check('span capacity refuses the entire edit',t.rows[0].cells[0].colSpan===100 && t.rows[1].cells.length===100);
    t=edit('<tr><td rowspan="2">X</td><td>Y</td><td rowspan="2">Z</td></tr><tr><td>W</td></tr>','Y','deleteRow');
    check('migrated anchors keep left-to-right order',t.textContent==='XWZ');
    const saved=DocHtml.store('<table><tr><td><span style="font-family:Roboto Serif">X</span></td></tr></table>');
    check('new paragraph font stable on second save',saved===DocHtml.store(saved) &&
        saved.includes('Roboto Serif') && saved.includes('>X</p>'));
    return results;
}
