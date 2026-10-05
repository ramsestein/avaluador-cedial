from pathlib import Path
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor, Twips


OUTPUT = Path(
    "/Users/xborrat/Documents/Avaluador CEDIAL/output/"
    "Dictamen_CEDIAL_Patient_Discovery_revisat.docx"
)
TABLE_HELPERS = Path(
    "/Users/xborrat/.codex/plugins/cache/openai-primary-runtime/documents/"
    "26.727.11326/skills/documents/scripts"
)
sys.path.insert(0, str(TABLE_HELPERS))
from table_geometry import apply_table_geometry  # noqa: E402


BLACK = RGBColor(0x00, 0x00, 0x00)
NAVY = RGBColor(0x1F, 0x4E, 0x79)
BLUE = RGBColor(0x2E, 0x74, 0xB5)
GRAY = RGBColor(0x66, 0x66, 0x66)
LIGHT_GRAY = "F2F4F7"
PALE_BLUE = "EAF2F8"
PALE_GREEN = "EAF4ED"
GREEN = RGBColor(0x1E, 0x71, 0x45)
PALE_AMBER = "FFF4CE"
AMBER = RGBColor(0x8A, 0x5A, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CONTENT_WIDTH_DXA = 9360
TABLE_INDENT_DXA = 120
CELL_MARGINS_DXA = {"top": 100, "bottom": 100, "start": 120, "end": 120}


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_borders(cell, color="D9DEE5", size="6"):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.find(qn("w:tcBorders"))
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        node = tc_borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            tc_borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_run_font(run, name="Arial", size=None, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr()
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_keep_next(paragraph, enabled=True):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = p_pr.find(qn("w:keepNext"))
    if enabled and keep is None:
        keep = OxmlElement("w:keepNext")
        p_pr.append(keep)
    elif not enabled and keep is not None:
        p_pr.remove(keep)


def set_keep_together(paragraph, enabled=True):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = p_pr.find(qn("w:keepLines"))
    if enabled and keep is None:
        keep = OxmlElement("w:keepLines")
        p_pr.append(keep)
    elif not enabled and keep is not None:
        p_pr.remove(keep)


def paragraph_bottom_border(paragraph, color="9AA6B2", size="8", space="4"):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = p_bdr.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        p_bdr.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)
    set_run_font(run, size=8.5, color=GRAY)


def create_decimal_numbering(doc):
    numbering = doc.part.numbering_part.element
    abstract_ids = [
        int(node.get(qn("w:abstractNumId")))
        for node in numbering.findall(qn("w:abstractNum"))
    ]
    num_ids = [
        int(node.get(qn("w:numId")))
        for node in numbering.findall(qn("w:num"))
    ]
    abstract_id = max(abstract_ids, default=0) + 1
    num_id = max(num_ids, default=0) + 1

    abstract = OxmlElement("w:abstractNum")
    abstract.set(qn("w:abstractNumId"), str(abstract_id))
    multi_level = OxmlElement("w:multiLevelType")
    multi_level.set(qn("w:val"), "singleLevel")
    abstract.append(multi_level)

    level = OxmlElement("w:lvl")
    level.set(qn("w:ilvl"), "0")
    start = OxmlElement("w:start")
    start.set(qn("w:val"), "1")
    num_fmt = OxmlElement("w:numFmt")
    num_fmt.set(qn("w:val"), "decimal")
    level_text = OxmlElement("w:lvlText")
    level_text.set(qn("w:val"), "%1.")
    level_jc = OxmlElement("w:lvlJc")
    level_jc.set(qn("w:val"), "left")
    level.extend([start, num_fmt, level_text, level_jc])
    abstract.append(level)
    numbering.append(abstract)

    num = OxmlElement("w:num")
    num.set(qn("w:numId"), str(num_id))
    abstract_ref = OxmlElement("w:abstractNumId")
    abstract_ref.set(qn("w:val"), str(abstract_id))
    num.append(abstract_ref)
    numbering.append(num)
    return num_id


def set_paragraph_numbering(paragraph, num_id):
    p_pr = paragraph._p.get_or_add_pPr()
    num_pr = p_pr.find(qn("w:numPr"))
    if num_pr is None:
        num_pr = OxmlElement("w:numPr")
        p_pr.append(num_pr)
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), "0")
    num = OxmlElement("w:numId")
    num.set(qn("w:val"), str(num_id))
    num_pr.extend([ilvl, num])


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    rel_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "2E74B5")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_fonts = OxmlElement("w:rFonts")
    r_fonts.set(qn("w:ascii"), "Arial")
    r_fonts.set(qn("w:hAnsi"), "Arial")
    r_pr.extend([r_fonts, color, underline])
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.extend([r_pr, text_node])
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_paragraph(
    doc,
    text="",
    *,
    style=None,
    size=11,
    color=BLACK,
    bold=False,
    italic=False,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    before=0,
    after=6,
    line=1.10,
    keep=False,
):
    p = doc.add_paragraph(style=style)
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if text:
        run = p.add_run(text)
        set_run_font(run, size=size, color=color, bold=bold, italic=italic)
    if keep:
        set_keep_together(p)
    return p


def add_rich_paragraph(doc, parts, *, after=6, before=0, line=1.10, keep=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    for text, bold, italic, color in parts:
        run = p.add_run(text)
        set_run_font(run, size=11, color=color, bold=bold, italic=italic)
    if keep:
        set_keep_together(p)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    r = p.add_run(text)
    size = {1: 16, 2: 13, 3: 12}[level]
    color = BLUE if level < 3 else NAVY
    set_run_font(r, size=size, color=color, bold=True)
    p.paragraph_format.space_before = Pt({1: 12, 2: 10, 3: 8}[level])
    p.paragraph_format.space_after = Pt({1: 6, 2: 5, 3: 4}[level])
    p.paragraph_format.line_spacing = 1.0
    set_keep_next(p)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.5 + level * 0.25)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.10
    run = p.add_run(text)
    set_run_font(run, size=11, color=BLACK)
    set_keep_together(p)
    return p


def add_numbered(doc, text, num_id):
    p = doc.add_paragraph(style="List Number")
    set_paragraph_numbering(p, num_id)
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.10
    run = p.add_run(text)
    set_run_font(run, size=11, color=BLACK)
    set_keep_together(p)
    return p


def format_table_text(table, header=True):
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.05
                for run in p.runs:
                    set_run_font(
                        run,
                        size=9.5,
                        color=WHITE if header and row_idx == 0 else BLACK,
                        bold=header and row_idx == 0,
                    )


def build_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    normal.paragraph_format.widow_control = True

    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.bold = True

    # Memo masthead
    p = add_paragraph(doc, "DICTAMEN CEDIAL", size=23, bold=True, after=3)
    p = add_paragraph(
        doc,
        "Projecte Patient Discovery",
        size=15,
        color=GRAY,
        bold=True,
        after=2,
    )
    add_paragraph(
        doc,
        "Circuit institucional de suport al pre-screening de candidats a estudis clínics",
        size=11,
        color=GRAY,
        italic=True,
        after=14,
    )

    metadata = [
        ("Assumpte", "Governança, protecció de dades i contacte amb pacients"),
        ("Data", "29 de juliol de 2026"),
        ("Referència interna", "Pendent d'assignació"),
        ("Estat", "Esborrany per a validació, acta i signatura institucional"),
    ]
    for label, value in metadata:
        add_rich_paragraph(
            doc,
            [
                (f"{label}: ", True, False, BLACK),
                (value, False, False, BLACK),
            ],
            after=2,
        )
    rule = doc.add_paragraph()
    rule.paragraph_format.space_after = Pt(10)
    paragraph_bottom_border(rule)

    # Decision callout
    decision = doc.add_table(rows=1, cols=1)
    cell = decision.cell(0, 0)
    set_cell_shading(cell, PALE_GREEN)
    set_cell_borders(cell, color="93C6A4", size="8")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("DECISIÓ DEL PLENARI")
    set_run_font(r, size=10, color=GREEN, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(
        "Aprovació de la Fase 1 amb abast i condicions: identificació pseudonimitzada, "
        "validació humana, reidentificació institucional controlada i informació al pacient "
        "preferentment integrada en l'activitat assistencial. La Fase 2 s'ha de tramitar "
        "com un projecte separat per establir un model general de consentiment previ i "
        "contacte proactiu."
    )
    set_run_font(r, size=11, color=BLACK, bold=True)
    apply_table_geometry(
        decision,
        [CONTENT_WIDTH_DXA],
        table_width_dxa=CONTENT_WIDTH_DXA,
        indent_dxa=180,
        cell_margins_dxa={"top": 140, "bottom": 140, "start": 180, "end": 180},
    )
    set_repeat_table_header(decision.rows[0])
    add_paragraph(doc, "", after=3)

    add_heading(doc, "1. Objecte i abast del dictamen", 1)
    add_paragraph(
        doc,
        "Aquest dictamen valora el model organitzatiu proposat per Patient Discovery des de "
        "la governança institucional, la protecció de dades personals i les garanties del "
        "contacte amb pacients. L'objecte és delimitar la Fase 1 aprovada pel plenari i fixar "
        "les condicions que n'han de regir la implantació.",
        keep=True,
    )
    add_paragraph(
        doc,
        "El dictamen no substitueix l'avaluació científica o ètica de cada protocol pel CEIm, "
        "ni l'avaluació d'impacte relativa a la protecció de dades, ni les funcions de la "
        "Delegada de Protecció de Dades. Tampoc autoritza la inclusió de cap pacient en un "
        "estudi ni desplega el model generalitzat de contacte proactiu previst per a la "
        "futura Fase 2.",
        keep=True,
    )
    add_paragraph(
        doc,
        "Amb la documentació revisada, el circuit descrit es basa en regles deterministes i "
        "consultes estructurades i no incorpora una decisió automatitzada ni una funcionalitat "
        "d'intel·ligència artificial que requereixi classificació específica en aquest dictamen. "
        "La incorporació futura de models d'aprenentatge automàtic, processament de llenguatge "
        "natural o altres components d'IA requerirà una nova valoració del CEDIAL.",
        keep=True,
    )

    add_heading(doc, "2. Antecedents i base documental", 1)
    add_bullet(
        doc,
        "Proposta de projecte \"Patient Discovery\" (versió 3), amb el circuit de DataNex, "
        "DataNex Notes, validació pseudonimitzada, reidentificació i lliurament al metge tractant.",
    )
    add_bullet(
        doc,
        "Criteri jurídic traslladat per la Delegada de Protecció de Dades, especialment sobre "
        "la base jurídica, la minimització, la separació de funcions i el risc del contacte actiu.",
    )
    add_bullet(
        doc,
        "Acord comunicat de la darrera sessió plenària del CEDIAL: aprovació de la Fase 1 i "
        "encàrrec d'iniciar el projecte institucional de consentiment per a la Fase 2.",
    )
    add_paragraph(
        doc,
        "Abans de la signatura s'han d'incorporar la data de la sessió, la referència de l'acta "
        "i la referència interna de l'expedient.",
        italic=True,
        color=GRAY,
        after=8,
    )

    add_heading(doc, "3. Model operatiu aprovat per a la Fase 1", 1)
    steps = [
        "Definir els criteris d'inclusió i exclusió per a cada protocol clínic actiu, prèviament avaluat pel CEIm.",
        "Executar consultes i filtres sobre repositoris institucionals pseudonimitzats, començant per les dades estructurades i aplicant minimització progressiva.",
        "Lliurar al personal investigador principal únicament un llistat preliminar pseudonimitzat.",
        "Validar clínicament els criteris d'elegibilitat en entorns pseudonimitzats i sense intentar la reidentificació.",
        "Remetre el conjunt final pseudonimitzat al Servei d'Informàtica Clínica, única unitat habilitada per executar la reidentificació institucional.",
        "Comunicar la identitat dels candidats validats exclusivament al metge tractant corresponent, mitjançant un canal institucional segur.",
        "Permetre que el metge tractant valori la pertinència d'informar el pacient, preferentment durant una visita o contacte assistencial ja programat.",
        "Obtenir del pacient, si mostra interès, l'autorització per contactar amb l'equip investigador o facilitar que sigui el pacient qui iniciï el contacte.",
    ]
    steps_num_id = create_decimal_numbering(doc)
    for step in steps:
        add_numbered(doc, step, steps_num_id)

    add_heading(doc, "4. Valoració de protecció de dades", 1)
    add_heading(doc, "4.1 Licitud i finalitat", 2)
    add_paragraph(
        doc,
        "D'acord amb el criteri de la Delegada de Protecció de Dades aportat a l'expedient, "
        "el tractament pot sostenir-se en l'article 6.1.e del RGPD, en relació amb els articles "
        "9.2.h i 9.2.j, sempre que el circuit es mantingui dins la missió institucional, els "
        "protocols hagin estat prèviament avaluats pel CEIm i es preservin les garanties "
        "descrites en aquest dictamen.",
        keep=True,
    )
    add_paragraph(
        doc,
        "La finalitat de la Fase 1 és el suport institucional al pre-screening. La inclusió en "
        "un llistat no determina elegibilitat, no genera cap actuació automàtica sobre el pacient "
        "i no substitueix ni la valoració clínica individual ni el consentiment informat exigible "
        "per participar en cada estudi.",
        keep=True,
    )

    add_heading(doc, "4.2 Minimització, pseudonimització i separació funcional", 2)
    add_paragraph(
        doc,
        "El disseny reforça els principis de limitació de la finalitat, minimització, protecció "
        "de dades des del disseny i seguretat: treball inicial pseudonimitzat, refinament "
        "progressiu de cohortes, accés identificat només al final del circuit i registre dels "
        "accessos i transferències.",
        keep=True,
    )
    add_paragraph(
        doc,
        "La separació tècnica i funcional entre l'equip investigador i la unitat que conserva "
        "la informació de reidentificació és una garantia essencial. El personal investigador "
        "només pot accedir a dades pseudonimitzades, ha d'assumir un compromís exprés de "
        "confidencialitat i no reidentificació, i no pot disposar de les claus o mitjans que "
        "permetin identificar els pacients.",
        keep=True,
    )

    add_heading(doc, "4.3 Reidentificació i accés a la història clínica", 2)
    add_paragraph(
        doc,
        "La reidentificació queda limitada al conjunt final prèviament validat, a protocols "
        "avaluats pel CEIm i a una unitat tècnica autoritzada d'Informàtica Clínica. Aquesta "
        "unitat ha d'actuar sota instruccions documentades, amb control d'accés, traçabilitat "
        "completa i prohibició de lliurar identitats a l'equip investigador quan no coincideixi "
        "amb el metge tractant en el marc assistencial.",
        keep=True,
    )
    add_paragraph(
        doc,
        "L'ús de DataNex Notes o d'altres fonts de text clínic només serà admissible quan sigui "
        "necessari per validar un criteri explícit del protocol i no pugui assolir-se la mateixa "
        "finalitat amb dades estructurades menys intrusives.",
        keep=True,
    )

    add_heading(doc, "4.4 Risc principal: contacte amb el pacient", 2)
    add_paragraph(
        doc,
        "La Fase 1 representa una millora material respecte de pràctiques de pre-screening "
        "que poden comportar consultes directes sobre sistemes d'informació identificats. "
        "La pseudonimització inicial, la minimització progressiva i la reidentificació "
        "centralitzada redueixen l'accés a dades identificades i justifiquen un enfocament "
        "transitori i proporcional mentre es desenvolupa la Fase 2.",
        keep=True,
    )
    warning = doc.add_table(rows=1, cols=1)
    cell = warning.cell(0, 0)
    set_cell_shading(cell, PALE_AMBER)
    set_cell_borders(cell, color="E0B04B", size="8")
    p = cell.paragraphs[0]
    r = p.add_run("RECOMANACIÓ PRIORITÀRIA DURANT LA TRANSICIÓ")
    set_run_font(r, size=10, color=AMBER, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(
        "Com a criteri preferent, la informació sobre un protocol potencialment rellevant "
        "s'hauria d'integrar en una visita o un contacte assistencial ja programat. Mentre "
        "no estigui desplegada la Fase 2, qualsevol contacte iniciat fora d'aquest context "
        "s'hauria de limitar a situacions justificades, ser conduït pel metge tractant, "
        "utilitzar un canal institucional prudent i quedar subjecte a les instruccions "
        "institucionals de protecció de dades."
    )
    set_run_font(r, size=11, color=BLACK, bold=True)
    apply_table_geometry(
        warning,
        [CONTENT_WIDTH_DXA],
        table_width_dxa=CONTENT_WIDTH_DXA,
        indent_dxa=180,
        cell_margins_dxa={"top": 140, "bottom": 140, "start": 180, "end": 180},
    )
    set_repeat_table_header(warning.rows[0])
    add_paragraph(doc, "", after=1)
    add_paragraph(
        doc,
        "La diferència jurídica no és el contingut del missatge, sinó el context. Durant una "
        "visita assistencial existeix una relació clínica activa i una expectativa raonable "
        "d'informació sobre opcions potencialment rellevants. En canvi, el contacte iniciat "
        "fora d'aquest context utilitza dades clíniques per a una finalitat diferenciada de "
        "reclutament i augmenta el risc d'incompatibilitat de finalitats i d'intrusió. Per "
        "això es recomana prioritzar el context assistencial, sense convertir aquesta "
        "preferència en una prohibició absoluta que pugui desincentivar la implantació de "
        "les millores de minimització i pseudonimització de la Fase 1.",
        keep=True,
    )

    add_heading(doc, "5. Acord del CEDIAL", 1)
    scope = doc.add_table(rows=1, cols=3)
    headers = ["Àmbit", "Acord", "Límit o requisit principal"]
    for idx, text in enumerate(headers):
        p = scope.rows[0].cells[idx].paragraphs[0]
        r = p.add_run(text)
        set_run_font(r, size=9.5, color=WHITE, bold=True)
        set_cell_shading(scope.rows[0].cells[idx], "2E74B5")
        set_cell_borders(scope.rows[0].cells[idx])
    rows = [
        (
            "Fase 1",
            "APROVADA AMB CONDICIONS",
            "Circuit pseudonimitzat i informació al pacient preferentment dins un contacte assistencial programat.",
        ),
        (
            "Contacte amb el pacient",
            "RECOMANACIÓ TRANSITÒRIA",
            "Prioritzar el contacte assistencial programat; gestionar de manera proporcional i documentada les excepcions.",
        ),
        (
            "Fase 2",
            "PROJECTE SEPARAT A DESENVOLUPAR",
            "Requereix consentiment previ, explícit, específic i revocable per ser contactat.",
        ),
        (
            "Components d'IA futurs",
            "FORA DE L'ABAST ACTUAL",
            "Qualsevol incorporació d'IA o NLP requereix una nova valoració del CEDIAL.",
        ),
    ]
    for row_values in rows:
        cells = scope.add_row().cells
        for idx, text in enumerate(row_values):
            p = cells[idx].paragraphs[0]
            r = p.add_run(text)
            set_run_font(r, size=9.5, color=BLACK, bold=idx == 1)
            set_cell_borders(cells[idx])
            if len(scope.rows) % 2 == 1:
                set_cell_shading(cells[idx], LIGHT_GRAY)
    set_repeat_table_header(scope.rows[0])
    apply_table_geometry(
        scope,
        [1700, 2800, 4860],
        table_width_dxa=CONTENT_WIDTH_DXA,
        indent_dxa=TABLE_INDENT_DXA,
        cell_margins_dxa=CELL_MARGINS_DXA,
    )
    format_table_text(scope)
    add_paragraph(doc, "", after=2)

    add_heading(doc, "6. Condicions i recomanacions per a la Fase 1", 1)
    conditions = [
        "Documentar, abans de la posada en marxa, l'avaluació d'impacte relativa a la protecció de dades o l'actualització de l'AIPD institucional aplicable, incorporant de manera expressa el risc de reidentificació i el contacte amb pacients.",
        "Incorporar el tractament al registre d'activitats corresponent, amb finalitats, categories de dades, destinataris, terminis de conservació, mesures de seguretat i responsables clarament identificats.",
        "Aplicar el circuit exclusivament a protocols prèviament avaluats pel CEIm i amb criteris d'inclusió i exclusió documentats. La Fase 1 no substitueix cap autorització, consentiment o requisit específic de l'estudi.",
        "Formalitzar la separació tècnica i funcional entre l'equip investigador i Informàtica Clínica, incloent compromisos de confidencialitat i no reidentificació per a tot usuari amb accés a dades pseudonimitzades.",
        "Aplicar control d'accés basat en rols i privilegi mínim. L'accés a DataNex Notes s'ha de justificar cas per cas i limitar a les dades estrictament necessàries.",
        "Mantenir registres auditables de les consultes, filtres, llistats generats, validacions, reidentificacions, lliuraments, accessos i eliminacions, amb revisions periòdiques d'ús.",
        "Definir terminis de conservació i mecanismes de supressió per als llistats preliminars, conjunts finals i llistats identificats; no conservar-los més enllà del necessari per a cada protocol.",
        "Lliurar el llistat identificat només al metge tractant i exclusivament per canal institucional segur. No s'ha de comunicar la identitat del pacient a l'equip investigador abans de l'autorització del pacient, excepte quan coincideixi amb el seu metge tractant i actuï en aquesta condició d'acord amb el circuit institucional.",
        "Prioritzar que la informació al pacient es produeixi dins una activitat assistencial ja programada. Si el metge tractant considera justificat iniciar un contacte fora d'aquest context, s'ha d'aplicar un criteri de necessitat i proporcionalitat, un canal institucional prudent i les instruccions de protecció de dades vigents.",
        "Explicar al pacient que la informació és preliminar, que no implica elegibilitat ni reserva de plaça i que qualsevol participació requerirà el procés d'informació i consentiment propi de l'estudi.",
        "Disposar d'un procediment de gestió d'incidents, accessos indeguts i desviacions del circuit, amb notificació a la DPD i als òrgans institucionals que corresponguin.",
        "Sotmetre a nova valoració qualsevol canvi rellevant: ampliació de dades, nous repositoris, canvi de finalitat, accés de tercers, automatització de la validació, ús d'IA o modificació del canal de contacte.",
    ]
    conditions_num_id = create_decimal_numbering(doc)
    for condition in conditions:
        add_numbered(doc, condition, conditions_num_id)

    add_heading(doc, "7. Desenvolupament de la Fase 2", 1)
    add_paragraph(
        doc,
        "El CEDIAL insta els responsables del projecte, conjuntament amb la Delegada de "
        "Protecció de Dades, Informàtica Clínica, els òrgans de recerca i els representants "
        "assistencials corresponents, a iniciar el projecte institucional de consentiment previ "
        "per ser contactat davant possibles oportunitats de participació en estudis clínics.",
        keep=True,
    )
    add_paragraph(
        doc,
        "Aquest consentiment ha de ser previ, explícit, informat, específic per a la finalitat "
        "de contacte, clarament separat de l'assistència i de l'eventual consentiment per "
        "participar en un estudi, lliure de conseqüències sobre l'atenció sanitària i revocable "
        "amb la mateixa facilitat amb què s'atorga. També ha de permetre definir els canals de "
        "contacte autoritzats i deixar-ne constància traçable.",
        keep=True,
    )
    add_paragraph(
        doc,
        "El desplegament generalitzat de la Fase 2 no forma part d'aquest dictamen. La seva "
        "activació requerirà una proposta específica, l'avaluació de protecció de dades i "
        "ètica corresponent, i un nou acord institucional. Aquest límit no impedeix gestionar "
        "de manera proporcionada contactes puntuals durant la fase de transició.",
        bold=True,
        color=NAVY,
        keep=True,
    )

    add_heading(doc, "8. Seguiment", 1)
    add_paragraph(
        doc,
        "Informàtica Clínica ha de custodiar la documentació operativa i les evidències de "
        "compliment. Es recomana una revisió inicial després dels primers tres mesos de "
        "funcionament o dels primers cinc protocols, el que es produeixi abans, i posteriorment "
        "amb periodicitat almenys anual. La revisió ha d'incloure accessos, reidentificacions, "
        "incidències, falsos positius, ús de DataNex Notes, temps de conservació i compliment "
        "del criteri preferent de contacte assistencial, inclosa la gestió de les excepcions.",
        keep=True,
    )

    add_heading(doc, "9. Conclusió", 1)
    conclusion = doc.add_table(rows=1, cols=1)
    cell = conclusion.cell(0, 0)
    set_cell_shading(cell, PALE_BLUE)
    set_cell_borders(cell, color="8CB5D5", size="8")
    p = cell.paragraphs[0]
    r = p.add_run("FAVORABLE AMB CONDICIONS - FASE 1")
    set_run_font(r, size=13, color=NAVY, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.10
    r = p.add_run(
        "El CEDIAL considera adequat implantar la Fase 1 de Patient Discovery dins l'abast "
        "delimitat en aquest dictamen. L'aprovació queda vinculada al manteniment de la "
        "pseudonimització i separació funcional, la reidentificació centralitzada, la "
        "traçabilitat i l'avaluació prèvia pel CEIm. Durant la transició es recomana que la "
        "informació al pacient s'integri preferentment en l'activitat assistencial, sense "
        "establir una prohibició absoluta de contactes puntuals justificats. La futura Fase 2 "
        "s'ha de tramitar separadament."
    )
    set_run_font(r, size=11, color=BLACK, bold=True)
    apply_table_geometry(
        conclusion,
        [CONTENT_WIDTH_DXA],
        table_width_dxa=CONTENT_WIDTH_DXA,
        indent_dxa=180,
        cell_margins_dxa={"top": 150, "bottom": 150, "start": 180, "end": 180},
    )
    set_repeat_table_header(conclusion.rows[0])
    add_paragraph(doc, "", after=2)

    signatures_heading = add_heading(doc, "10. Validació i signatures", 1)
    p = add_paragraph(doc, "Per al CEDIAL:", bold=True, after=16)
    set_keep_next(p)
    p = add_paragraph(doc, "Nom i càrrec: _______________________________________________", after=12)
    set_keep_next(p)
    p = add_paragraph(doc, "Signatura: __________________________________  Data: _______________", after=16)
    set_keep_next(p)
    add_paragraph(
        doc,
        "Constància de l'acord plenari: acta núm. __________  sessió de data __________",
        after=12,
    )

    add_heading(doc, "Fonts normatives consultades", 2)
    source_entries = [
        (
            "Reglament (UE) 2016/679 (RGPD), especialment articles 5, 6, 9, 25, 30, 32, 35 i 89",
            "https://eur-lex.europa.eu/eli/reg/2016/679/oj",
        ),
        (
            "Llei orgànica 3/2018 (LOPDGDD), disposició addicional dissetena",
            "https://www.boe.es/buscar/act.php?id=BOE-A-2018-16673",
        ),
        (
            "Llei 41/2002, d'autonomia del pacient, articles 16 i 17",
            "https://www.boe.es/buscar/act.php?id=BOE-A-2002-22188",
        ),
        (
            "Llei 14/2007, d'investigació biomèdica",
            "https://www.boe.es/buscar/act.php?id=BOE-A-2007-12945",
        ),
    ]
    for label, url in source_entries:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.25)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(label + ": ")
        set_run_font(r, size=9.5, color=BLACK)
        add_hyperlink(p, "text oficial", url)

    # Final paragraph audit controls
    for paragraph in doc.paragraphs:
        paragraph.paragraph_format.widow_control = True
        if paragraph.style.name.startswith("Heading"):
            set_keep_next(paragraph)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build_document())
