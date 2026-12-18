"""Generate ordinary Word files in memory, using python-docx, without local documents."""
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from io import BytesIO
from base64 import b64encode, b64decode

def samples():
    def pack(doc):
        buf = BytesIO()
        doc.save(buf)
        return b64encode(buf.getvalue()).decode()
    doc=Document()
    r=doc.add_paragraph().add_run('Left')
    png=b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=')
    r.add_picture(BytesIO(png),width=Inches(.2))
    r.add_text('Right')
    yield 'picture',pack(doc)
    doc=Document()
    cell=doc.add_table(rows=1,cols=1).cell(0,0)
    cell.text='First'
    cell.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
    cell.add_paragraph()
    cell.add_paragraph('Last')
    yield 'paragraphs',pack(doc)
    doc=Document()
    t=doc.add_table(rows=2,cols=1)
    t.cell(0,0).text='Old'
    t.cell(1,0).text='New'
    t.rows[0]._tr.get_or_add_trPr().append(parse_xml(
        '<w:del '+nsdecls('w')+' w:id="1" w:author="Test"/>'))
    yield 'tracked',pack(doc)
    doc=Document()
    doc.add_paragraph()._p.append(parse_xml('<mc:AlternateContent '+nsdecls('w')+
        ' xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:f="urn:future">'
        '<mc:Choice Requires="f"><w:r><w:t>Future</w:t></w:r></mc:Choice>'
        '<mc:Fallback><w:r><w:t>Visible</w:t></w:r></mc:Fallback></mc:AlternateContent>'))
    yield 'alternate',pack(doc)
    doc=Document()
    doc.add_paragraph('\t\u00a0')
    yield 'spaces',pack(doc)
    doc=Document()
    r=doc.add_paragraph().add_run('OK')
    r.bold=r.italic=r.underline=True
    doc.add_paragraph()
    doc.add_paragraph('a\nb')
    yield 'control',pack(doc)
