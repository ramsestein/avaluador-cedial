from pathlib import Path
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

# Reuse the document design helpers already present in the workspace.
sys.path.insert(0, "/Users/xborrat/.codex/plugins/cache/openai-primary-runtime/documents/26.730.11710/skills/documents/scripts")
import build_patient_discovery_dictamen as base

OUTPUT = Path("/Users/xborrat/Documents/Avaluador CEDIAL/output/Dictamen_CEDIAL_VeuClinCat.docx")

BLACK = RGBColor(0x00, 0x00, 0x00)
NAVY = RGBColor(0x1F, 0x4E, 0x79)
BLUE = RGBColor(0x2E, 0x74, 0xB5)
GRAY = RGBColor(0x66, 0x66, 0x66)
GREEN = RGBColor(0x1E, 0x71, 0x45)
AMBER = RGBColor(0x8A, 0x5A, 0x00)
RED = RGBColor(0x9C, 0x2C, 0x2C)
PALE_BLUE = "EAF2F8"
PALE_GREEN = "EAF4ED"
PALE_AMBER = "FFF4CE"
PALE_RED = "FBEAEA"
LIGHT_GRAY = "F2F4F7"
CONTENT_WIDTH_DXA = 9360


def set_cell_shading(cell, fill):
    base.set_cell_shading(cell, fill)


def set_cell_borders(cell, color="D9DEE5", size="6"):
    base.set_cell_borders(cell, color=color, size=size)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if cant_split is None:
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr_text, fld_char2])
    base.set_run_font(run, size=8.5, color=GRAY)


def add_hyperlink(paragraph, text, url):
    base.add_hyperlink(paragraph, text, url)


def add_heading(doc, text, level=1):
    return base.add_heading(doc, text, level)


def add_para(doc, text="", **kwargs):
    return base.add_paragraph(doc, text, **kwargs)


def add_rich(doc, parts, **kwargs):
    return base.add_rich_paragraph(doc, parts, **kwargs)


def add_bullet(doc, text, level=0):
    return base.add_bullet(doc, text, level)


def add_table(doc, headers, rows, widths, *, header_fill="2E74B5", font_size=9.2):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_cell_shading(cell, header_fill)
        set_cell_borders(cell, color="B8C6D6", size="6")
    base.set_repeat_table_header(table.rows[0])
    for row_data in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row_data):
            cells[i].text = value
            set_cell_borders(cells[i])
            if len(table.rows) % 2 == 0:
                set_cell_shading(cells[i], "FAFBFC")
    for row in table.rows:
        set_row_cant_split(row)
    for row_i, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.03
                for run in p.runs:
                    base.set_run_font(
                        run,
                        size=font_size,
                        color=RGBColor(0xFF, 0xFF, 0xFF) if row_i == 0 else BLACK,
                        bold=row_i == 0,
                    )
    base.apply_table_geometry(
        table,
        widths,
        table_width_dxa=sum(widths),
        indent_dxa=0,
        cell_margins_dxa={"top": 90, "bottom": 90, "start": 110, "end": 110},
    )
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_callout(doc, title, text, fill=PALE_AMBER, title_color=AMBER):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    set_cell_borders(cell, color="D8C98B", size="8")
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(title)
    base.set_run_font(r, size=10, color=title_color, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    base.set_run_font(r, size=10.5, color=BLACK, bold=True)
    set_row_cant_split(table.rows[0])
    base.apply_table_geometry(
        table,
        [CONTENT_WIDTH_DXA],
        table_width_dxa=CONTENT_WIDTH_DXA,
        indent_dxa=0,
        cell_margins_dxa={"top": 140, "bottom": 140, "start": 170, "end": 170},
    )
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_source(doc, label, url):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(label + ": ")
    base.set_run_font(r, size=9.5, color=BLACK)
    add_hyperlink(p, "text oficial", url)


def build_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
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
    normal.font.size = Pt(10.8)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    normal.paragraph_format.widow_control = True
    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        style = doc.styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
        style.font.bold = True

    # Header and footer.
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = header.add_run("CEDIAL · INFORME DE VALORACIÓ")
    base.set_run_font(r, size=8.5, color=GRAY, bold=True)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer.add_run("VeuClinCat · 31 de juliol de 2026 · Pàgina ")
    base.set_run_font(r, size=8.5, color=GRAY)
    add_page_number(footer)

    # Cover.
    add_para(doc, "DICTAMEN CEDIAL", size=23, bold=True, after=4)
    add_para(doc, "Projecte VeuClinCat", size=17, color=GRAY, bold=True, after=3)
    add_para(
        doc,
        "Assistent digital de veu i text per a l’acompanyament del pacient en cirurgia de cataractes",
        size=11.5,
        color=GRAY,
        italic=True,
        after=16,
    )
    metadata = [
        ("Promotors", "Dra. Laura Pelegrín Colás i Dr. Alfonso Beltrán Arasa"),
        ("Centre", "Institut Clínic d’Oftalmologia · Hospital Clínic de Barcelona"),
        ("Data de valoració", "31 de juliol de 2026"),
        ("Referència interna", "No indicada en la documentació aportada"),
        ("Estat", "Valoració pendent de requeriment d’informació"),
    ]
    for label, value in metadata:
        add_rich(doc, [(label + ": ", True, False, BLACK), (value, False, False, BLACK)], after=2)
    rule = doc.add_paragraph()
    rule.paragraph_format.space_after = Pt(12)
    base.paragraph_bottom_border(rule)
    add_callout(
        doc,
        "CONCLUSIÓ OPERATIVA",
        "No es valida encara la posada en servei clínica del chatbot ni del mòdul terapèutic. Es pot continuar el desenvolupament documental i tècnic, però el pilot amb pacients queda condicionat a la qualificació MDR, la validació clínica, el protocol terapèutic definitiu, el CEIm i la documentació de protecció de dades.",
        fill=PALE_RED,
        title_color=RED,
    )
    add_para(doc, "Document de treball per a validació institucional. No substitueix la decisió del plenari ni el criteri de l’autoritat competent, de l’organisme notificat, del CEIm, de protecció de dades o del servei jurídic.", size=9.5, color=GRAY, italic=True, after=12)
    doc.add_page_break()

    # 1. Identification.
    add_heading(doc, "1. Identificació i objecte", 1)
    add_para(doc, "Projecte / solució / versió: VeuClinCat, prototip funcional d’assistent digital de veu i text; la versió reguladora no consta formalment identificada.")
    add_para(doc, "Tipus de petició i fase: desenvolupament intern i innovació sanitària, amb pilot previst en condicions reals i implantació posterior condicionada.")
    add_para(doc, "Objecte del dictamen: valorar preliminarment l’abast CEDIAL, el rol de l’HCB, la possible qualificació com a software sanitari segons MDR/IVDR, la classificació orientativa de les funcions i les evidències necessàries abans del pilot.")
    add_para(doc, "Base documental revisada: memòria VeuClinCat-1.docx, incloent els apartats 5.4, 5.7–5.10, el catàleg de 126 preguntes de l’Annex II i l’Annex IV sobre el protocol postoperatori.")
    add_callout(doc, "RESERVA DE BASE DOCUMENTAL", "La valoració es basa en la informació aportada pel responsable del projecte. S’entén que aquesta informació és certa, que la solució no s’utilitzarà per a finalitats diferents de les descrites i que qualsevol canvi rellevant es comunicarà per a una eventual reavaluació.", fill=PALE_BLUE, title_color=BLUE)

    # 2. Executive summary.
    add_heading(doc, "2. Síntesi executiva", 1)
    for text in [
        "VeuClinCat és un prototip integrat a El Meu Clínic per a pacients sotmesos a cirurgia de cataractes, amb mòduls d’informació, tractament, calendari, recomanacions, preguntes freqüents i chatbot de text i veu.",
        "El projecte no és exclusivament informatiu: descriu instruccions sobre col·liris i adherència, recomanacions farmacològiques, interpretació de símptomes i derivació a urgències.",
        "Les funcions clíniques apunten preliminarment a MDSW subjecte al MDR, principalment per la via de la Regla 11. La documentació no permet confirmar que totes les funcions siguin classe IIa; algunes funcions de triatge podrien ser IIb.",
        "La via IVDR no sembla aplicable en l’abast actual perquè no es processen mostres humanes ni resultats d’IVD. La via MDR i la interacció amb l’AI Act s’han d’analitzar conjuntament.",
        "La conclusió és valoració pendent: falten la finalitat prevista tancada, el mapa modular, la qualificació MDR, el rol de l’HCB, la validació clínica i tècnica, el protocol terapèutic aprovat, l’AIPD i la documentació reguladora del pilot.",
    ]:
        add_bullet(doc, text)

    # 3. Description and categorization.
    add_heading(doc, "3. Descripció, rol i categorització", 1)
    add_table(
        doc,
        ["Element", "Informació aportada", "Valoració CEDIAL", "Pendents"],
        [
            ("Finalitat prevista", "Informació, educació sanitària i acompanyament perioperatori en cirurgia de cataractes.", "Parcialment definida.", "Separar finalitat educativa, terapèutica, de triatge i de derivació."),
            ("RIA / AI Act", "Sistema conversacional amb NLP, veu i respostes basades en contingut validat.", "Aplicable al triatge.", "Classificar el sistema i els mòduls, no només les preguntes."),
            ("Pràctiques prohibides", "No se n’observa cap indici en la documentació.", "Sense indici.", "Confirmar-ho en la revisió de dades, prompts i ús real."),
            ("MDR / IVDR", "El projecte declara que no és producte sanitari, però inclou funcions clíniques.", "MDR probable per a diversos mòduls; IVDR no aparentment aplicable.", "Qualificació formal i Regla 11."),
            ("Rol de l’HCB", "Desenvolupador i integrador institucional aparent; també desplegador.", "Pendent de validar.", "Determinar fabricant, proveïdor, desplegador o circuit in-house."),
            ("Fase", "Prototip funcional; pilot de 100–150 pacients previst.", "Pilot en condicions reals.", "CEIm i circuit regulador abans de l’activació."),
            ("Dades", "Ús a El Meu Clínic, dades de pacient i registres d’interacció.", "Dades personals i probablement de salut.", "AIPD, fluxos, proveïdors i conservació."),
        ],
        [1750, 2950, 1900, 2760],
    )
    add_para(doc, "La qualificació reguladora s’ha de fer per finalitat i per mòdul. El fet que una part de la plataforma sigui administrativa o d’accessibilitat no exclou que altres mòduls siguin MDSW.", after=8)

    # 4. MDR analysis.
    add_heading(doc, "4. Anàlisi MDR/IVDR i funcions potencialment sanitàries", 1)
    add_para(doc, "El MDR inclou el software dins la definició de producte sanitari quan està destinat a diagnòstic, prevenció, monitoratge, pronòstic, tractament o alleujament d’una malaltia. La guia MDCG 2019-11 rev.1 confirma que la ubicació tecnològica —web, aplicació o núvol— no altera la qualificació i que una aplicació pot contenir mòduls sanitaris i no sanitaris.")
    add_table(
        doc,
        ["Mòdul / funció", "Valoració preliminar", "Regla / risc orientatiu", "Condició de disseny"],
        [
            ("Autenticació, calendari, contactes, idioma i navegació", "No MDSW per si sol.", "No aplica Regla 11.", "Separar-lo del mòdul clínic, sense excloure’l de l’avaluació d’usabilitat si és necessari per a la seguretat."),
            ("Contingut educatiu general sobre cataractes i cirurgia", "Probablement no MDSW si és genèric i no personalitzat.", "Risc clínic limitat.", "No presentar-lo com a diagnòstic, tractament o decisió individual."),
            ("Instruccions sobre gotes, intervals, durada i dosis oblidades", "MDSW probable.", "Regla 11(a), probablement IIa com a mínim.", "Protocol aprovat, respostes tancades, control de versions i derivació davant excepcions."),
            ("Cronograma i recordatori del tractament", "MDSW probable si es presenta com a suport a l’adherència terapèutica.", "Regla 11(a); classe pendent.", "No generar ni modificar pautes sense qualificació i validació específiques."),
            ("Interpretació de símptomes i recomanacions", "MDSW probable.", "Regla 11(a); IIa o IIb segons conseqüència d’un error.", "No permetre resposta clínica lliure sense barreres i supervisió."),
            ("Detecció de signes d’alarma i derivació a urgències", "MDSW probable i funció crítica.", "Possiblement IIb si un error pot causar deteriorament greu o intervenció.", "Validar falsos negatius, escalat, missatges d’urgència i fallades del sistema."),
            ("Personalització futura amb història clínica", "MDSW clar.", "Nova classificació; potencial increment de classe.", "Reavaluació abans d’integrar dades o activar recomanacions individuals."),
        ],
        [1950, 2450, 2150, 2810],
        font_size=8.8,
    )
    add_para(doc, "El projecte descriu una resposta que reconeix un quadre compatible amb sequedat ocular, recomana llàgrimes artificials, desaconsella determinades actuacions i deriva a l’oftalmòleg si persisteix. Aquesta funció excedeix la simple reproducció d’informació i és rellevant per a la qualificació MDSW.")
    add_callout(doc, "PUNT CRÍTIC DE LA REGLE 11", "No és suficient classificar totes les preguntes clíniques com a classe IIa. La Regla 11 preveu classe IIb quan una decisió incorrecta pot causar un deteriorament greu de la salut o una intervenció quirúrgica, especialment en funcions de triatge de dolor intens, pèrdua brusca de visió, secreció, flashes o sospita de complicació.", fill=PALE_RED, title_color=RED)

    add_heading(doc, "4.1. MDR o IVDR", 2)
    add_para(doc, "Amb la informació disponible, la via pertinent és el MDR. El projecte no descriu l’anàlisi de mostres humanes, dades de laboratori ni sortides basades principalment en proves diagnòstiques in vitro. L’IVDR només s’hauria de reobrir si una futura versió utilitzés dades d’IVD per proporcionar informació sobre patologia, pronòstic o resposta al tractament.")

    # 5 AI Act.
    add_heading(doc, "5. AI Act i classificació de risc d’IA", 1)
    add_para(doc, "La memòria classifica les preguntes individualment com a risc limitat o alt. Aquesta anàlisi és útil per a la governança clínica, però no constitueix la classificació jurídica del sistema d’IA. La classificació s’ha de fer sobre el sistema o mòdul segons la seva finalitat, autonomia, influència en decisions i relació amb la normativa de productes.")
    add_bullet(doc, "Si el component conversacional és un sistema d’IA integrat en un MDSW que requereix avaluació de conformitat per tercers segons el MDR, cal analitzar la via d’alt risc de l’article 6.1 de l’AI Act.")
    add_bullet(doc, "Si no s’activa aquesta via, el chatbot que interactua directament amb pacients haurà de complir les obligacions de transparència aplicables als sistemes que interactuen amb persones.")
    add_bullet(doc, "Cal determinar si l’HCB és només desplegador o també proveïdor/fabricant del sistema o del mòdul, especialment si el desenvolupa o el posa en servei amb el seu propi nom.")
    add_bullet(doc, "La possible excepció de baix risc per a usos estrets, preparatoris o sense influència material no es pot invocar sense documentar-la i no resol la qualificació MDR.")

    # 6 Evidence matrix.
    add_heading(doc, "6. Matriu de requisits i evidències", 1)
    add_table(
        doc,
        ["Requisit", "Informació aportada", "Evidència revisada", "Valoració", "Acció necessària"],
        [
            ("Finalitat prevista i claims", "Educació, acompanyament, adherència, símptomes i derivació.", "Memòria i prototip.", "Pendent", "Redactar finalitat reguladora per mòdul i limitar les afirmacions d’ús."),
            ("Identificació i versió", "Prototip funcional d’alta fidelitat.", "No consta versió reguladora ni fitxa de producte.", "Pendent", "Assignar identificador, versió, propietari i control de canvis."),
            ("Qualificació MDR/IVDR", "Anàlisi preliminar de 126 preguntes.", "Annex II.", "Insuficient", "Fer qualificació modular formal i justificar Regla 11."),
            ("Protocol farmacològic", "Votacions internes; protocol en redacció.", "Annex IV.", "No conforme per al pilot clínic", "Aprovar protocol i validar cada resposta i excepció."),
            ("Validació clínica i software V&V", "Pilot previst; mètriques d’usabilitat i seguretat.", "Pla metodològic.", "Pendent", "Provar escenaris, errors, derivacions i resposta multilingüe abans de l’ús real."),
            ("Gestió de riscos i ciberseguretat", "Descripció general de filtratge i supervisió.", "No consta expedient tècnic.", "Pendent", "Aportar risk management, threat model, logs, backup i resposta a incidents."),
            ("Protecció de dades", "Referència a dades anonimitzades/seudonimitzades i consentiment.", "No consta AIPD ni mapa de dades.", "Pendent", "Completar AIPD, rols, proveïdors, transferències i retenció."),
            ("CEIm i pilot", "Presentació prevista abans de pacients reals.", "No consta resolució.", "Pendent", "Obtenir aprovació i determinar si aplica circuit d’investigació clínica MDR/AEMPS."),
            ("Conformitat / CE / in-house", "Esment genèric de certificacions necessàries.", "No consten documents.", "Pendent", "Determinar circuit de conformitat o justificació de l’exempció institucional aplicable."),
        ],
        [1750, 2250, 1800, 1250, 2310],
        font_size=8.4,
    )

    # 7 conditions.
    add_heading(doc, "7. Consideracions, derivacions i condicions", 1)
    add_table(
        doc,
        ["Condició / derivació", "Responsable", "Evidència esperada", "Abans de", "Efecte si no es compleix"],
        [
            ("Tancar finalitat prevista i mapa de mòduls", "Promotors + regulació + jurídic", "Document de claims i arquitectura reguladora.", "Pilot i activació clínica", "No activar funcions clíniques."),
            ("Qualificació MDR i Regla 11", "Responsable regulador / HCB", "Informe formal amb classe per mòdul i justificació.", "Pilot amb respostes clíniques", "Derivació a AEMPS/organisme notificat si escau."),
            ("Aprovar protocol postoperatori", "Servei d’Oftalmologia", "Protocol final aprovat i control de versions.", "Mòdul de tractament", "Desactivar pautes i recomanacions farmacològiques."),
            ("Validar seguretat de les respostes", "Clínica + tecnologia", "Bateria de proves, falsos negatius, falsos positius i criteris d’aturada.", "Pilot amb pacients", "No desplegar el chatbot clínic."),
            ("Completar AIPD i contractes de dades", "DPD / seguretat / compres", "AIPD, DPA, fluxos de veu/text, proveïdors i retenció.", "Qualsevol tractament real", "No iniciar el pilot."),
            ("Obtenir aprovació ètica i definir circuit regulador", "CEIm + responsables del projecte", "Resolució CEIm i, si escau, circuit AEMPS/MDR.", "Inclusió de participants", "No incloure pacients."),
            ("Definir governança i vigilància", "Direcció assistencial + responsable clínic", "Comitè de continguts, registre d’incidents i revisió periòdica.", "Desplegament institucional", "Suspensió o reavaluació del sistema."),
        ],
        [2050, 1800, 2300, 1500, 1710],
        font_size=8.2,
    )
    add_para(doc, "Qualsevol canvi de finalitat, versió, dades, integració amb història clínica, població, idioma, nivell d’autonomia o ús de models externs haurà de ser objecte de revisió abans de la seva activació.")

    # 8 conclusion.
    add_heading(doc, "8. Conclusió", 1)
    add_callout(doc, "VALORACIÓ PENDENT DE LA RECEPCIÓ I VERIFICACIÓ D’EVIDÈNCIES", "La documentació actual no permet validar la posada en servei clínica de VeuClinCat. El desenvolupament tècnic pot continuar, però el pilot amb pacients i l’activació del mòdul terapèutic o de triatge queden condicionats a la qualificació MDR, la validació clínica i tècnica, el protocol terapèutic aprovat, el CEIm, la protecció de dades i la determinació del rol regulador de l’HCB.", fill=PALE_AMBER, title_color=AMBER)
    add_para(doc, "La proposta és compatible amb una nova valoració quan es presenti la documentació mínima requerida. No es formula una conclusió favorable, favorable amb condicions o no favorable perquè l’expedient encara no permet validar la classificació ni el circuit de conformitat.")
    add_para(doc, "Possible conflicte d’interès: no consta informació sobre la participació de membres del CEDIAL en el projecte. Si n’hi ha, la persona afectada s’haurà d’abstenir de la valoració i se n’haurà de deixar constància.", color=GRAY, italic=True)

    # 9 Sources.
    add_heading(doc, "9. Fonts normatives i orientacions consultades", 1)
    add_source(doc, "Reglament (UE) 2017/745 sobre els productes sanitaris, versió consolidada", "https://eur-lex.europa.eu/eli/reg/2017/745/2026-01-01/eng")
    add_source(doc, "MDCG 2019-11 rev.1, Guidance on Qualification and Classification of Software, juny de 2025", "https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en?filename=mdcg_2019_11_en.pdf")
    add_source(doc, "Reglament (UE) 2024/1689 — AI Act, articles 6 i 50", "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024R1689")
    add_para(doc, "Document del projecte revisat: VeuClinCat-1.docx (fitxer adjunt de l’expedient).", size=9.5, after=4)
    add_para(doc, "Nota: la guia MDCG és orientativa i no substitueix una decisió vinculant de l’autoritat competent ni del Tribunal de Justícia de la Unió Europea.", size=9.2, color=GRAY, italic=True, after=10)

    # 10 signatures.
    add_heading(doc, "10. Validació institucional", 1)
    add_para(doc, "Per al CEDIAL:", bold=True, after=14)
    add_para(doc, "Nom i càrrec: _______________________________________________", after=10)
    add_para(doc, "Signatura: __________________________________  Data: _______________", after=14)
    add_para(doc, "Constància de l’acord plenari: acta núm. __________  sessió de data __________", after=10)

    for paragraph in doc.paragraphs:
        paragraph.paragraph_format.widow_control = True
        if paragraph.style.name.startswith("Heading"):
            base.set_keep_next(paragraph)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build_document())
