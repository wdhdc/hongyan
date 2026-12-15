# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

RED = RGBColor(0x8E, 0x1B, 0x1B)
RED2 = RGBColor(0xC1, 0x27, 0x2D)
GOLD = RGBColor(0x9A, 0x6E, 0x12)
INK = RGBColor(0x2B, 0x2B, 0x2B)
GRAY = RGBColor(0x6B, 0x5A, 0x4A)


def cnfont(run, name="宋体"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)


def set_cell_border(cell, color="D9C9A8", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), sz)
        el.set(qn('w:color'), color)
        borders.append(el)
    tcPr.append(borders)


def set_widths(tb, widths):
    tb.autofit = False
    tblPr = tb._tbl.tblPr
    layout = OxmlElement('w:tblLayout'); layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)
    for row in tb.rows:
        for i, c in enumerate(row.cells):
            c.width = widths[i]
    for i, w in enumerate(widths):
        tb.columns[i].width = w


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader'); el.set(qn('w:val'), "true")
    trPr.append(el)


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("红岩记忆 · 红星读书小组　")
    run.font.size = Pt(8.5); run.font.color.rgb = GRAY; cnfont(run)
    fld = OxmlElement('w:fldSimple'); fld.set(qn('w:instr'), 'PAGE')
    r = OxmlElement('w:r'); t = OxmlElement('w:t'); t.text = "1"
    r.append(t); fld.append(r)
    p._p.append(fld)


def setup(doc):
    st = doc.styles['Normal']
    st.font.size = Pt(10.5); st.font.color.rgb = INK
    st.font.name = '宋体'; st.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    pf = st.paragraph_format
    pf.line_spacing = 1.6
    pf.space_after = Pt(6)

    for name, size, color in (('Heading 1', 20, RED), ('Heading 2', 13, RED2), ('Heading 3', 11.5, GOLD)):
        s = doc.styles[name]
        s.font.size = Pt(size); s.font.bold = True; s.font.color.rgb = color
        s.font.name = '黑体'; s.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        s.paragraph_format.space_before = Pt(18 if name == 'Heading 1' else 12)
        s.paragraph_format.space_after = Pt(8)
        s.paragraph_format.line_spacing = 1.3

    sec = doc.sections[0]
    sec.page_width = Cm(21); sec.page_height = Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.6)
    sec.top_margin = Cm(2.4); sec.bottom_margin = Cm(2.2)
    page_number_footer(sec)


def para(doc, text, size=10.5, color=INK, align=None, indent=True, bold=False,
         space_before=None, space_after=None, font="宋体", line=1.7):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line
    r = p.add_run(text)
    r.font.size = Pt(size); r.font.color.rgb = color; r.bold = bold
    cnfont(r, font)
    return p


def chapter_head(doc, ch, en_sub):
    h = doc.add_heading(level=1)
    h.paragraph_format.space_before = Pt(6)
    h.paragraph_format.page_break_before = True
    lab = h.add_run("第 " + ch["no"] + " 章　")
    lab.font.size = Pt(11); lab.font.color.rgb = GOLD; cnfont(lab, "黑体")
    run = h.add_run(ch["name"])
    run.font.size = Pt(21); run.font.color.rgb = RED; cnfont(run, "黑体")
    sub = doc.add_paragraph()
    sub.paragraph_format.space_after = Pt(10)
    sr = sub.add_run("　" + ch["sub"] + "　·　" + en_sub)
    sr.font.size = Pt(9.5); sr.font.color.rgb = GRAY; cnfont(sr, "宋体")
    # 分隔线
    pr = doc.add_paragraph()
    pr.paragraph_format.space_before = Pt(0); pr.paragraph_format.space_after = Pt(12)
    pPr = pr._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '8')
    bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), 'C1272D')
    pbdr.append(bottom); pPr.append(pbdr)


def h2(doc, text):
    h = doc.add_heading(level=2)
    r = h.add_run(text)
    r.font.size = Pt(13); r.font.color.rgb = RED2; cnfont(r, "黑体")
    return h


def h3(doc, text, color=GOLD):
    h = doc.add_heading(level=3)
    r = h.add_run(text)
    r.font.size = Pt(11.5); r.font.color.rgb = color; cnfont(r, "黑体")
    return h


def build_album(path):
    doc = Document()
    setup(doc)

    # ---- 封面
    for _ in range(3):
        doc.add_paragraph()
    para(doc, "★", size=26, color=RED2, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_after=6)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(M.TITLE); r.font.size = Pt(46); r.font.bold = True; r.font.color.rgb = RED; cnfont(r, "黑体")
    r.font.character_spacing = Pt(6)
    para(doc, M.SUBTITLE, size=15, color=GOLD, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_before=8)
    pr = doc.add_paragraph(); pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr.paragraph_format.space_before = Pt(14)
    rr = pr.add_run("—" * 26); rr.font.color.rgb = RGBColor(0xD9, 0xA5, 0x20); rr.font.size = Pt(9)
    for _ in range(4):
        doc.add_paragraph()
    para(doc, "《红岩》阅读序列化成果 · 纪念册", size=11, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    para(doc, M.GROUP + " 编", size=12, color=INK, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_before=6)
    doc.add_page_break()

    # ---- 目录
    doc.add_heading("目录", level=1)
    for ch in M.CHAPTERS:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.line_spacing = 1.9
        r = p.add_run(f"第 {ch['no']} 章　")
        r.font.size = Pt(11.5); r.font.color.rgb = GOLD; cnfont(r, "黑体")
        r2 = p.add_run(ch["name"])
        r2.font.size = Pt(12.5); r2.font.color.rgb = RED; r2.bold = True; cnfont(r2, "黑体")
        r3 = p.add_run("　" + ch["sub"])
        r3.font.size = Pt(10); r3.font.color.rgb = GRAY; cnfont(r3)
    doc.add_paragraph()
    para(doc, "全书分为五章：第一章回到作品与时代，第二章逐章细读原著前五章，第三章为英雄立传，第四章由遗物与遗址还原现场，第五章落回封面创意与红岩精神。",
         size=9.5, color=GRAY)
    doc.add_page_break()

    # ---- 第一章
    chapter_head(doc, M.CHAPTERS[0], "The Soul of Red Crag")
    h2(doc, "一、作品与时代背景")
    for t in M.BACKGROUND_PARAS:
        para(doc, t, size=10, line=1.55, space_after=2)
    # 四个要点做成小表
    tb = doc.add_table(rows=2, cols=4)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(tb, [Cm(3.9)] * 4)
    for i, (badge, k, v) in enumerate(M.FACTS):
        c0 = tb.cell(0, i); c1 = tb.cell(1, i)
        for c in (c0, c1):
            set_cell_border(c)
        shade(c0, "8E1B1B")
        shade(c1, "FDF7EE")

        cell_p = c0.paragraphs[0]; cell_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cell_p.add_run(k); run.font.size = Pt(12); run.bold = True
        run.font.color.rgb = RGBColor(0xF0, 0xC8, 0x60); cnfont(run, "黑体")
        cp = c1.paragraphs[0]
        cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = cp.add_run(v); r1.font.size = Pt(9); r1.font.color.rgb = INK; cnfont(r1)

    h2(doc, "二、故事梗概")
    for no, title, text in M.PLOT:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.space_before = Pt(7)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        r = p.add_run(no + "　")
        r.font.size = Pt(11); r.bold = True; r.font.color.rgb = RED2; cnfont(r, "Times New Roman")
        r2 = p.add_run(title)
        r2.font.size = Pt(11); r2.bold = True; r2.font.color.rgb = RED; cnfont(r2, "黑体")
        q = para(doc, text, size=9.5)
        q.paragraph_format.space_before = Pt(1)
        q.paragraph_format.space_after = Pt(2)
        q.paragraph_format.line_spacing = 1.4
        q.paragraph_format.keep_together = True

    # ---- 第二章
    chapter_head(doc, M.CHAPTERS[1], "Five Chapters, Closely Read")
    para(doc, M.FIVE_NOTE)

    # 总览表
    h2(doc, "五章一览")
    tb = doc.add_table(rows=len(M.FIVE_READ) + 1, cols=4)
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    tb.style = 'Table Grid'
    heads = ["章", "对仗小标题", "时间", "地点"]
    widths = [Cm(2.0), Cm(7.4), Cm(3.4), Cm(3.2)]
    set_widths(tb, widths)
    for i, h in enumerate(heads):
        c = tb.cell(0, i); shade(c, "8E1B1B")
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h); r.font.size = Pt(9); r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xF3, 0xDC); cnfont(r, "黑体")
    for ri, ch in enumerate(M.FIVE_READ, start=1):
        bg = "FBF4E8" if ri % 2 else "FFFFFF"
        for ci, val in enumerate((ch["no"], ch["title"], ch["time"], ch["place"])):
            c = tb.rows[ri].cells[ci]; shade(c, bg)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.25
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            r.font.color.rgb = RED if ci in (0, 1) else INK
            r.bold = ci == 0
            cnfont(r, "黑体" if ci in (0, 1) else "宋体")

    # 逐章细读
    for ch in M.FIVE_READ:
        doc.add_paragraph()
        h = doc.add_heading(level=2)
        r0 = h.add_run(ch["no"] + "　")
        r0.font.size = Pt(12); r0.font.color.rgb = GOLD; cnfont(r0, "黑体")
        r1 = h.add_run(ch["title"])
        r1.font.size = Pt(13); r1.font.color.rgb = RED; cnfont(r1, "黑体")

        # 元信息行
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(6)
        for k, v in (("时间", ch["time"]), ("地点", ch["place"]), ("人物", ch["people"])):
            kr = p.add_run(k + "　")
            kr.font.size = Pt(8.5); kr.bold = True; kr.font.color.rgb = GOLD; cnfont(kr, "黑体")
            vr = p.add_run(v + "　　")
            vr.font.size = Pt(8.5); vr.font.color.rgb = GRAY; cnfont(vr)

        for t in ch["plot"]:
            para(doc, t, size=10)

        # 细节
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(2)
        r = p.add_run("细节与写法")
        r.font.size = Pt(9.5); r.bold = True; r.font.color.rgb = RED2; cnfont(r, "黑体")
        for d in ch["details"]:
            pd = doc.add_paragraph()
            pd.paragraph_format.left_indent = Cm(0.5)
            pd.paragraph_format.space_after = Pt(1)
            pd.paragraph_format.line_spacing = 1.4
            rd = pd.add_run("· " + d)
            rd.font.size = Pt(9); rd.font.color.rgb = INK; cnfont(rd)

        # 读后记
        pt = doc.add_paragraph()
        pt.paragraph_format.left_indent = Cm(0.5)
        pt.paragraph_format.space_before = Pt(6)
        rt = pt.add_run("读后记　" + ch["takeaway"])
        rt.font.size = Pt(9.5); rt.italic = True; rt.font.color.rgb = RED; cnfont(rt)

    # ---- 第三章
    chapter_head(doc, M.CHAPTERS[2], "Portraits of Heroes")
    para(doc, "任务要求：挑选书中最精妙的人物描写细节、片段进行摘录，制作《红岩群英人物档案卡》。我们为九位代表性人物（含一位反面典型）各做一张卡，包含姓名、原型、身份、出身经历、关键事迹、性格品格与经典语段。")
    for i, per in enumerate(M.PEOPLE, 1):
        h3(doc, f"{i:02d}　{per['name']}", RED if not per.get('negative') else GRAY)
        tb = doc.add_table(rows=5, cols=2)
        tb.alignment = WD_TABLE_ALIGNMENT.CENTER
        tb.style = 'Table Grid'
        fields = [("原型", per['proto']), ("身份", per['role']), ("出身经历", per['origin']),
                  ("关键事迹", per['deeds']), ("性格品格", per['traits'])]
        for ri, (k, v) in enumerate(fields):
            c0, c1 = tb.rows[ri].cells
            c0.width = Cm(2.4); c1.width = Cm(13.2)
            shade(c0, "F6E9D8")
            p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r0 = p0.add_run(k); r0.font.size = Pt(9); r0.bold = True
            r0.font.color.rgb = GOLD; cnfont(r0, "黑体")
            p1 = c1.paragraphs[0]
            p1.paragraph_format.line_spacing = 1.35
            r1 = p1.add_run(v); r1.font.size = Pt(9.5); r1.font.color.rgb = INK; cnfont(r1)
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run("经典语段　")
        r.font.size = Pt(9); r.bold = True; r.font.color.rgb = RED2; cnfont(r, "黑体")
        r2 = p.add_run(per['quote'])
        r2.font.size = Pt(9.5); r2.italic = True; r2.font.color.rgb = RED; cnfont(r2, "宋体")

    # ---- 第四章
    chapter_head(doc, M.CHAPTERS[3], "Relics and Sites")
    h2(doc, "一、英雄遗物")
    para(doc, "任务要求：搜集书中令我们印象最深刻的英雄遗物图片，讲述关于这位英雄的故事。")
    for rel in M.RELICS:
        h3(doc, rel['title'] + "　· " + rel['who'])
        para(doc, rel['story'])
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run(rel['note'])
        r.font.size = Pt(8.5); r.font.color.rgb = GRAY; r.italic = True; cnfont(r)
    h2(doc, "二、历史现场：红岩遗址与纪念地")
    for name, text in M.SITES:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        r = p.add_run("◆ " + name)
        r.font.size = Pt(10.5); r.bold = True; r.font.color.rgb = RED; cnfont(r, "黑体")
        para(doc, text, size=9.5, indent=True)

    # ---- 第五章
    chapter_head(doc, M.CHAPTERS[4], "Cover and Spirit")
    h2(doc, "一、封面设计创意")
    h3(doc, "纪念册名称：" + M.COVER_NAME)
    para(doc, "取名寓意：" + M.COVER_IDEA)
    h3(doc, "封面设计要素")
    for i, (k, v) in enumerate(M.COVER_ELEMS, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run(f"{i}. {k}：")
        r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RED; cnfont(r, "黑体")
        r2 = p.add_run(v)
        r2.font.size = Pt(10); r2.font.color.rgb = INK; cnfont(r2)
    h2(doc, "二、红岩精神")
    for n, k, v in M.SPIRIT:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.4)
        r = p.add_run(n + "　")
        r.font.size = Pt(11); r.bold = True; r.font.color.rgb = GOLD; cnfont(r, "Times New Roman")
        r2 = p.add_run(k + "　")
        r2.font.size = Pt(10.5); r2.bold = True; r2.font.color.rgb = RED; cnfont(r2, "黑体")
        r3 = p.add_run(v)
        r3.font.size = Pt(8.5); r3.font.color.rgb = GRAY; cnfont(r3)
    para(doc, M.SPIRIT_NOTE, size=9.5, color=GRAY)
    h2(doc, "三、结语：让精神可感")
    for line in M.ENDING:
        para(doc, line, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    para(doc, M.GROUP + " 敬献", size=10, color=GRAY, align=WD_ALIGN_PARAGRAPH.RIGHT, indent=False, space_before=10)

    doc.save(path)


def build_script(path):
    doc = Document()
    setup(doc)
    para(doc, M.KICKER + " · 讲解稿件", size=9.5, color=GOLD, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(M.TITLE); r.font.size = Pt(30); r.bold = True; r.font.color.rgb = RED; cnfont(r, "黑体")
    para(doc, M.SUBTITLE, size=12, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    para(doc, M.GROUP, size=10, color=GRAY, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_before=4)
    para(doc, "按五章顺序组织 · 对应演示文稿 · 建议讲解 8—10 分钟", size=9, color=GRAY,
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_before=10)

    pr = doc.add_paragraph()
    pPr = pr._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr'); bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single'); bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1'); bottom.set(qn('w:color'), 'D9C9A8')
    pbdr.append(bottom); pPr.append(pbdr)

    for i, (place, text) in enumerate(M.SCRIPT, 1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{i:02d}　")
        r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0xB8, 0x8A, 0x2A); cnfont(r, "Times New Roman")
        r2 = p.add_run(place)
        r2.font.size = Pt(10.5); r2.bold = True; r2.font.color.rgb = RED; cnfont(r2, "黑体")
        para(doc, text, size=11, line=1.8)
    doc.save(path)


if __name__ == "__main__":
    out = sys.argv[1]
    build_album(os.path.join(out, "红岩记忆·纪念册.docx"))
    build_script(os.path.join(out, "红岩记忆·讲解稿.docx"))
    print("docx ok")
