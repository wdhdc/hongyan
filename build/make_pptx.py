# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from PIL import Image

MEDIA = "/tmp/hy/pptx_x/ppt/media"
RED = RGBColor(0x8E, 0x1B, 0x1B)
RED2 = RGBColor(0xC1, 0x27, 0x2D)
GOLD = RGBColor(0xD9, 0xA5, 0x20)
GOLD_D = RGBColor(0x9A, 0x6E, 0x12)
CREAM = RGBColor(0xFB, 0xF4, 0xE8)
INK = RGBColor(0x2B, 0x2B, 0x2B)
GRAY = RGBColor(0x7A, 0x6A, 0x5A)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "思源宋体"
FONT_H = "思源黑体"

W, H = 13.333, 7.5
prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)


def blank():
    return prs.slides.add_slide(prs.slide_layouts[6])


def rich(slide, x, y, w, h, paras, size=10.5, color=INK, font=FONT, line=1.75, gap=10,
         anchor=MSO_ANCHOR.MIDDLE, first_bold=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0; tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, t in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line
        p.space_after = Pt(0 if i == len(paras) - 1 else gap)
        r = p.add_run(); r.text = t
        f = r.font
        f.size = Pt(size); f.color.rgb = color; f.name = font
        f.bold = first_bold and i == 0
        rPr = r._r.get_or_add_rPr()
        ea = rPr.find(qn('a:ea'))
        if ea is None:
            ea = rPr.makeelement(qn('a:ea'), {}); rPr.append(ea)
        ea.set('typeface', font)
    return box


def bg(slide, name):
    for s in list(slide.shapes):
        if s.name == "bgpic":
            s._element.getparent().remove(s._element)
    pic = slide.shapes.add_picture(os.path.join(MEDIA, name), 0, 0, Inches(W), Inches(H))
    pic.name = "bgpic"
    slide.shapes._spTree.remove(pic._element)
    slide.shapes._spTree.insert(2, pic._element)
    return pic


def tb(slide, x, y, w, h, text, size=13, color=INK, bold=False, font=FONT,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=None, line=1.1):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0
    tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line
    r = p.add_run(); r.text = text
    f = r.font
    f.size = Pt(size); f.bold = bold; f.color.rgb = color; f.name = font
    # east asian font
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', font)
    if spacing:
        rPr.set('spc', str(int(spacing * 100)))
    return box


def strip_style(s):
    el = s._element
    st = el.find(qn('p:style'))
    if st is not None:
        el.remove(st)
    spPr = el.spPr
    for tag in ('a:effectLst', 'a:effectDag'):
        for e in spPr.findall(qn(tag)):
            spPr.remove(e)
    spPr.append(spPr.makeelement(qn('a:effectLst'), {}))


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, adj=None, lw=1):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    strip_style(s)
    if adj is not None:
        try:
            s.adjustments[0] = adj
        except Exception:
            pass
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(lw)
    s.shadow.inherit = False
    s.text_frame.text = ""
    return s


def rule(slide, x, y, w, h=0.022, color=RED2):
    rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.RECTANGLE)


def head(slide, ch, title, sub=""):
    tb(slide, 0.78, 0.46, 3.2, 0.3, "第 " + ch["no"] + " 章", 11, GOLD_D, False, FONT_H, spacing=2)
    tb(slide, 0.78, 0.74, 9.6, 0.62, title, 27, RED, True, FONT_H)
    if sub:
        tb(slide, 0.8, 1.40, 8.6, 0.3, sub, 10.5, GRAY, False, FONT)
    rule(slide, 0.78, 1.78, 11.78)
    tb(slide, 11.0, 7.08, 1.55, 0.25, M.GROUP, 7.5, RGBColor(0xB0, 0xA0, 0x90), False, FONT, PP_ALIGN.RIGHT)


def divider(ch, total=5):
    s = blank()
    bg(s, "image4.png")
    # 顶部左标
    tb(s, 0.95, 0.8, 4, 0.35, "CHAPTER " + str(ch['num']).zfill(2) + " / 0" + str(total), 10, GOLD, False, "Times New Roman", spacing=3)
    tb(s, 0.9, 2.2, 5.2, 1.25, ch['name'], 44, WHITE, True, FONT_H, spacing=6)
    tb(s, 0.95, 3.55, 10.5, 0.5, ch['sub'], 15, GOLD, False, FONT, spacing=1)
    rule(s, 0.95, 4.25, 2.6, 0.03, GOLD)
    tb(s, 0.95, 4.45, 10.6, 1.2, ch['divider_sub'], 11, RGBColor(0xF3, 0xE2, 0xD2), False, FONT, line=1.5)
    # 超大章号水印
    tb(s, 10.55, 4.55, 2.4, 1.6, "0" + str(ch['num']), 84, RGBColor(0x5A, 0x12, 0x16), True, "Times New Roman", PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, fill=WHITE, line=RGBColor(0xE2, 0xD2, 0xB8)):
    rect(slide, x, y, w, h, fill=fill, line=line, adj=0.04)


def circle(slide, x, y, d, text, size=18, fill=RED, color=GOLD, font=FONT_H):
    rect(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = slide.shapes[-1].text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = color; r.font.name = font


# ---------------- 1 封面 ----------------
s = blank(); bg(s, "image9.png")
rect(s, 0, 0, W, H, fill=RGBColor(0x14, 0x04, 0x06), shape=MSO_SHAPE.RECTANGLE).fill.transparency = 0.0
# 通过 XML 设置透明度
last = s.shapes[-1]
solidFill = last.fill._xPr.find(qn('a:solidFill'))
alpha = solidFill.find(qn('a:srgbClr')).makeelement(qn('a:alpha'), {'val': '38000'})
solidFill.find(qn('a:srgbClr')).append(alpha)

tb(s, 1.0, 1.45, 11.3, 0.35, M.KICKER + " · 阅读成果汇报", 11, RGBColor(0xF0, 0xC8, 0x80), False, FONT, PP_ALIGN.CENTER, spacing=3)
tb(s, 1.0, 1.95, 11.3, 1.5, M.TITLE, 76, RGBColor(0xF5, 0xD9, 0x8A), True, FONT, PP_ALIGN.CENTER, spacing=8)
rule(s, 5.2, 3.62, 2.95, 0.035, RGBColor(0xD9, 0xA5, 0x20))
tb(s, 1.0, 3.85, 11.3, 0.5, M.SUBTITLE, 21, WHITE, False, FONT, PP_ALIGN.CENTER, spacing=2)
tb(s, 1.0, 6.35, 11.3, 0.35, M.GROUP, 13, RGBColor(0xF0, 0xC8, 0x80), False, FONT, PP_ALIGN.CENTER, spacing=3)

# ---------------- 2 目录 ----------------
s = blank(); bg(s, "image3.png")
tb(s, 0.85, 0.7, 3, 0.35, "CONTENTS", 10, GOLD_D, False, "Times New Roman", spacing=3)
tb(s, 0.8, 1.0, 4, 0.8, "目录", 34, RED, True, FONT_H, spacing=6)
rule(s, 0.85, 1.95, 11.6)
y = 2.3
for ch in M.CHAPTERS:
    circle(s, 0.95, y, 0.62, ch['no'], 17)
    tb(s, 1.78, y + 0.02, 2.4, 0.35, ch['name'], 15.5, RED, True, FONT_H, spacing=2)
    tb(s, 4.0, y + 0.09, 7.4, 0.35, ch['sub'], 10, GRAY, False, FONT)
    tb(s, 11.0, y + 0.05, 1.4, 0.3, "0" + str(ch['num']), 11, RGBColor(0xC0, 0xA8, 0x90), False, "Times New Roman", PP_ALIGN.RIGHT)
    rule(s, 0.95, y + 0.72, 11.4, 0.012, RGBColor(0xE6, 0xD8, 0xC0))
    y += 0.86

# ---------------- 第一章 ----------------
divider(M.CHAPTERS[0])
# 1.1 背景
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[0], "作品与时代背景", "《红岩》是怎样写成的")
yy = 2.0
for t in M.BACKGROUND_PARAS:
    tb(s, 0.8, yy, 6.15, 1.2, t, 9.8, INK, False, FONT, line=1.62)
    yy += 1.18
card(s, 7.25, 2.0, 5.15, 3.3, fill=RGBColor(0xFC, 0xF3, 0xE4), line=RGBColor(0xE2, 0xCC, 0xAA))
tb(s, 7.5, 2.18, 4.6, 0.3, "一部写进几代人记忆的书", 10.5, GOLD_D, True, FONT_H, spacing=1)
lines = [
    "● 1961 年由中国青年出版社出版，一问世便轰动全国。",
    "● 作者罗广斌、杨益言均为渣滓洞、白公馆的幸存者，写的是亲身经历。",
    "● 全书以《挺进报》事件为线索，写狱中斗争，也写出山城黎明前的黑暗。",
    "● 后被改编为电影《烈火中永生》、歌剧《江姐》，成为几代人的红色记忆。",
]
yy = 2.6
for t in lines:
    tb(s, 7.5, yy, 4.62, 0.8, t, 8.6, INK, False, FONT, line=1.5)
    yy += 0.66
xs = 0.8
for badge, k, v in M.FACTS:
    card(s, xs, 5.5, 2.96, 1.12, fill=RGBColor(0xFC, 0xF3, 0xE4), line=RGBColor(0xE0, 0xC8, 0xA4))
    tb(s, xs + 0.22, 5.62, 1.0, 0.3, k, 10, GOLD_D, True, FONT_H, spacing=1)
    tb(s, xs + 0.22, 5.95, 2.52, 0.7, v, 8.6, INK, False, FONT, line=1.45)
    xs += 3.08

# 1.2 故事梗概
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[0], "故事梗概", "一条线索 · 四次转折")
xs = 0.8
for no, t, text in M.PLOT:
    card(s, xs, 2.15, 2.96, 3.35)
    tb(s, xs + 0.2, 2.3, 2.6, 0.55, no, 24, RGBColor(0xE2, 0xC9, 0xA0), True, "Times New Roman")
    tb(s, xs + 0.2, 2.88, 2.6, 0.4, t, 12, RED, True, FONT_H)
    tb(s, xs + 0.2, 3.32, 2.56, 2.0, text, 9, INK, False, FONT, line=1.6)
    xs += 3.08
tb(s, 0.8, 5.85, 11.8, 0.4, "1949 年 11 月 27 日，解放前夕，敌人制造血腥大屠杀；狱中同志在党组织领导下奋起越狱，血与火写成了最后一章。", 9.5, GRAY, False, FONT, line=1.5)

# ---------------- 第二章 ----------------
divider(M.CHAPTERS[1])

# 总览页
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[1], "原著前五章 · 一览", "五章摆开了全书的人物、线索与地点")
y = 2.02
for i, ch in enumerate(M.FIVE_READ):
    if i % 2 == 0:
        rect(s, 0.8, y - 0.04, 11.7, 0.86, fill=RGBColor(0xFD, 0xF7, 0xEB), shape=MSO_SHAPE.RECTANGLE)
    tb(s, 0.92, y + 0.04, 1.35, 0.3, ch["no"], 10, RED, True, FONT_H)
    tb(s, 2.28, y + 0.02, 6.4, 0.3, ch["title"], 10, INK, True, FONT)
    tb(s, 2.28, y + 0.42, 6.4, 0.28, ch["time"] + "　·　" + ch["place"], 8, GRAY, False, FONT)
    tb(s, 8.95, y + 0.02, 0.6, 0.26, "人物", 7.5, RGBColor(0xB0, 0x94, 0x60), False, FONT_H)
    tb(s, 9.35, y + 0.02, 3.1, 0.6, ch["people"], 8, RGBColor(0x8A, 0x6A, 0x1E), False, FONT, line=1.3)
    y += 0.9
tb(s, 0.8, 6.72, 11.8, 0.3, "阅读范围：第一章至第五章。此后各章的人物命运，都从这五章里长出来。", 8, GRAY, False, FONT)

# 逐章详解
for ch in M.FIVE_READ:
    s = blank(); bg(s, "image3.png")
    head(s, M.CHAPTERS[1], ch["no"] + "　" + ch["title"], ch["time"] + "　·　" + ch["place"] + "　·　" + ch["people"])
    rich(s, 0.8, 2.02, 6.85, 4.4, ch["plot"], size=11, line=1.85, gap=12)

    # 右侧细节卡
    card(s, 8.0, 2.0, 4.4, 3.6, fill=RGBColor(0xFC, 0xF3, 0xE4), line=RGBColor(0xE2, 0xCC, 0xAA))
    tb(s, 8.22, 2.14, 3.9, 0.28, "细节与写法", 9.5, GOLD_D, True, FONT_H, spacing=2)
    rich(s, 8.22, 2.46, 3.95, 3.02, ["· " + d for d in ch["details"]],
         size=8.6, line=1.5, gap=7, anchor=MSO_ANCHOR.TOP)

    # 读后记
    card(s, 8.0, 5.74, 4.4, 0.92, fill=RGBColor(0x8E, 0x1B, 0x1B), line=RGBColor(0x6B, 0x10, 0x10))
    tb(s, 8.22, 5.84, 3.95, 0.26, "读后记", 8, RGBColor(0xF0, 0xC8, 0x80), True, FONT_H, spacing=2)
    tb(s, 8.22, 6.12, 3.95, 0.42, ch["takeaway"], 9.8, RGBColor(0xFF, 0xF2, 0xDC), False, FONT, line=1.35)

# ---------------- 第三章 ----------------
divider(M.CHAPTERS[2])
for per in (M.PEOPLE[0], M.PEOPLE[1]):
    s = blank(); bg(s, "image3.png")
    head(s, M.CHAPTERS[2], "人物档案卡 · " + per['name'], "原型：" + per['proto'] + "　·　" + per['role'])
    tb(s, 0.8, 2.02, 1.25, 0.28, "身份", 9.5, GOLD_D, True, FONT_H, spacing=1)
    tb(s, 2.1, 2.0, 4.95, 0.5, per['role'], 9.6, INK, False, FONT, line=1.5)
    rule(s, 0.8, 2.62, 6.2, 0.01, RGBColor(0xE2, 0xD2, 0xB8))
    tb(s, 0.8, 2.78, 1.25, 0.28, "出身经历", 9.5, GOLD_D, True, FONT_H, spacing=1)
    tb(s, 2.1, 2.76, 4.95, 0.8, per['origin'], 9.6, INK, False, FONT, line=1.55)
    rule(s, 0.8, 3.55, 6.2, 0.01, RGBColor(0xE2, 0xD2, 0xB8))
    tb(s, 0.8, 3.72, 1.25, 0.28, "关键事迹", 9.5, GOLD_D, True, FONT_H, spacing=1)
    tb(s, 2.1, 3.7, 4.95, 1.2, per['deeds'], 9.6, INK, False, FONT, line=1.6)
    rule(s, 0.8, 4.9, 6.2, 0.01, RGBColor(0xE2, 0xD2, 0xB8))
    tb(s, 0.8, 5.08, 1.25, 0.28, "性格品格", 9.5, GOLD_D, True, FONT_H, spacing=1)
    tb(s, 2.1, 5.06, 4.95, 0.6, per['traits'], 9.6, INK, False, FONT, line=1.5)

    card(s, 7.25, 2.0, 5.15, 1.15, fill=RGBColor(0xFC, 0xF3, 0xE4), line=RGBColor(0xE2, 0xCC, 0xAA))
    tb(s, 7.5, 2.14, 4.6, 0.28, "人物小传", 9, GOLD_D, True, FONT_H, spacing=1)
    tb(s, 7.5, 2.44, 4.65, 0.62, per['name'] + "　" + per['role'], 9, INK, False, FONT, line=1.5)

    card(s, 7.25, 3.4, 5.15, 2.4, fill=RGBColor(0x8E, 0x1B, 0x1B), line=RGBColor(0x6B, 0x10, 0x10))
    tb(s, 7.5, 3.56, 4.6, 0.28, "经典语段", 9.5, RGBColor(0xF0, 0xC8, 0x80), True, FONT_H, spacing=2)
    tb(s, 7.5, 3.95, 4.65, 1.2, per['quote'], 12.5, RGBColor(0xFF, 0xF2, 0xDC), False, FONT, line=1.8)
    tb(s, 7.5, 5.32, 4.65, 0.28, "—— " + per['name'], 8.5, RGBColor(0xE8, 0xC0, 0xA0), False, FONT, PP_ALIGN.RIGHT)

# 群英谱
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[2], "红岩群英谱", "九人立传 · 一位反面典型作镜")
grid = [(0.8, 2.0), (0.8, 2.85), (0.8, 3.7), (4.65, 2.0), (4.65, 2.85), (4.65, 3.7), (8.5, 2.0), (8.5, 2.85), (8.5, 3.7)]
for (per, (x, y)) in zip(M.PEOPLE, grid):
    neg = per.get('negative')
    card(s, x, y, 3.7, 0.76, fill=RGBColor(0xF6, 0xF0, 0xE6) if not neg else RGBColor(0xEF, 0xEF, 0xEC), line=RGBColor(0xE0, 0xC8, 0xA4))
    circle(s, x + 0.16, y + 0.14, 0.5, per['char'], 13, fill=RGBColor(0x6B, 0x6B, 0x6B) if neg else RED)
    tb(s, x + 0.78, y + 0.1, 2.7, 0.28, per['name'], 9.5, GRAY if neg else RED, True, FONT_H)
    tb(s, x + 0.78, y + 0.4, 2.75, 0.3, per['traits'][:22], 8, GRAY, False, FONT)
rule(s, 0.8, 4.85, 11.7, 0.012, RGBColor(0xE2, 0xD2, 0xB8))
tb(s, 0.8, 5.15, 11.7, 1.2, "许云峰、江姐、华子良、小萝卜头、成岗、刘思扬、齐晓轩、双枪老太婆——八位英烈，一位叛徒；每人为一张独立档案卡。", 12, INK, False, FONT, line=1.7)
tb(s, 0.8, 6.05, 11.7, 0.5, "英雄之所以为英雄，不在天生无畏，而在生死关头仍选择信仰。", 13, RED, True, FONT)

# ---------------- 第四章 ----------------
divider(M.CHAPTERS[3])
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[3], "英雄遗物与故事", "四件遗物 · 四段生命")
xs = 0.8
for rel in M.RELICS:
    card(s, xs, 2.0, 2.96, 2.85)
    circle(s, xs + 0.18, 2.16, 0.55, rel['icon'], 14)
    tb(s, xs + 0.2, 2.85, 2.6, 0.35, rel['title'], 11, RED, True, FONT_H)
    tb(s, xs + 0.2, 3.2, 2.55, 0.3, rel['who'], 8, GOLD_D, False, FONT)
    tb(s, xs + 0.2, 3.48, 2.56, 1.25, rel['story'], 8.6, INK, False, FONT, line=1.5)
    xs += 3.08
tb(s, 0.8, 5.05, 11.8, 0.3, "配图：江姐遗书（复印件）· 小萝卜头的铅笔（复制品）· 狱中绣红旗场景 · 白公馆地牢遗址", 8, GRAY, False, FONT)
card(s, 0.8, 5.55, 11.7, 1.15, fill=RGBColor(0x8E, 0x1B, 0x1B), line=RGBColor(0x6B, 0x10, 0x10))
tb(s, 1.15, 5.72, 11.0, 0.8, "遗物不语，历史有声：一支铅笔头、一封遗书、一面红旗、一条暗道，都是他们把生命留在黎明之前的证据。", 12, RGBColor(0xFF, 0xF2, 0xDC), False, FONT, line=1.6)

s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[3], "历史现场：红岩遗址与纪念地", "一处遗址 · 一段记忆")
y = 2.0
for i, (name, text) in enumerate(M.SITES):
    col = i % 2
    row = i // 2
    x = 0.8 + col * 6.0
    yy = 1.98 + row * 1.55
    tb(s, x, yy, 5.6, 0.3, "◆ " + name, 10.5, RED, True, FONT_H)
    tb(s, x + 0.05, yy + 0.35, 5.5, 1.0, text, 8.3, INK, False, FONT, line=1.4)
tb(s, 0.8, 6.66, 11.8, 0.3, "走进这些地方，那段血与火的历史便不再只是纸上的文字。", 8.5, GRAY, False, FONT)

# ---------------- 第五章 ----------------
divider(M.CHAPTERS[4])
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[4], "封面设计创意：" + M.COVER_NAME, "取名 · 主色 · 主图 · 点缀")
s.shapes.add_picture(os.path.join(MEDIA, "image8.png"), Inches(0.85), Inches(2.0), height=Inches(4.6))
tb(s, 0.85, 6.72, 3.4, 0.25, "纪念册封面（设计稿）", 7.5, GRAY, False, FONT)
tb(s, 4.35, 2.0, 8.1, 0.55, "取名寓意：" + M.COVER_IDEA, 10.5, INK, False, FONT, line=1.5)
y = 2.6
for i, (k, v) in enumerate(M.COVER_ELEMS):
    tb(s, 4.35, y, 2.0, 0.3, str(i + 1) + "　" + k, 10, RED, True, FONT_H)
    tb(s, 4.35, y + 0.3, 8.0, 0.55, v, 8.5, INK, False, FONT, line=1.4)
    y += 0.83

# 精神 + 结语
s = blank(); bg(s, "image3.png")
head(s, M.CHAPTERS[4], "红岩精神", "信仰 · 斗争 · 奉献 · 必胜")
y = 2.0
for n, k, v in M.SPIRIT:
    circle(s, 0.85, y, 0.5, n, 12, fill=RED, color=GOLD)
    tb(s, 1.55, y + 0.04, 3.4, 0.3, k, 11, RED, True, FONT_H)
    tb(s, 5.0, y + 0.06, 7.5, 0.55, v, 8.5, INK, False, FONT, line=1.4)
    y += 0.85
rule(s, 0.85, 5.5, 11.6, 0.012, RGBColor(0xE0, 0xD0, 0xB8))
tb(s, 0.85, 5.62, 11.6, 0.3, M.SPIRIT_NOTE, 8.5, GRAY, False, FONT)
tb(s, 0.85, 6.25, 11.6, 0.95, "读红岩，我们懂得了信仰的重量；讲红岩，我们传承红色的基因；愿我们都能成为红岩精神的传承者。", 15, RED, True, FONT, PP_ALIGN.CENTER, line=1.6)

# ---------------- 结束页 ----------------
s = blank(); bg(s, "image9.png")
rect(s, 0, 0, W, H, fill=RGBColor(0x14, 0x04, 0x06), shape=MSO_SHAPE.RECTANGLE)
last = s.shapes[-1]
solidFill = last.fill._xPr.find(qn('a:solidFill'))
alpha = solidFill.find(qn('a:srgbClr')).makeelement(qn('a:alpha'), {'val': '45000'})
solidFill.find(qn('a:srgbClr')).append(alpha)
tb(s, 1.0, 2.35, 11.3, 0.4, "读红岩，知信仰之重", 15, RGBColor(0xF3, 0xE2, 0xD2), False, FONT, PP_ALIGN.CENTER, spacing=2)
tb(s, 1.0, 2.85, 11.3, 0.4, "讲红岩，传红色基因", 15, RGBColor(0xF3, 0xE2, 0xD2), False, FONT, PP_ALIGN.CENTER, spacing=2)
tb(s, 1.0, 3.35, 11.3, 0.4, "做红岩精神的传承者", 15, RGBColor(0xF3, 0xE2, 0xD2), False, FONT, PP_ALIGN.CENTER, spacing=2)
tb(s, 1.0, 4.35, 11.3, 0.9, "谢谢大家！", 44, RGBColor(0xF5, 0xD9, 0x8A), True, FONT, PP_ALIGN.CENTER, spacing=6)
rule(s, 5.4, 5.4, 2.5, 0.03, GOLD)
tb(s, 1.0, 5.6, 11.3, 0.35, M.GROUP + " · " + M.TITLE, 10, RGBColor(0xD8, 0xB8, 0x98), False, FONT, PP_ALIGN.CENTER, spacing=2)

if __name__ == "__main__":
    out = sys.argv[1]
    prs.save(os.path.join(out, "红岩记忆·演示.pptx"))
    print("slides", len(prs.slides.__iter__.__self__._sldIdLst))
