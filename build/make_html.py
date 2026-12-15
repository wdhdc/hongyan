# -*- coding: utf-8 -*-
"""红岩记忆 · 交互演示（单文件、口令加密、图片可点击放大）

用法：python3 build/make_html.py <输出目录> [密码]
"""
import base64
import json
import os
import secrets
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

import model as M

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "html_assets")
ITER = 310000
AAD = b"hongyan-demo"

IMGS = {
    "sculpture": "sculpture.jpg",
    "zhazidong": "zhazidong.jpg",
    "zhazidong_gate": "zhazidong_gate.jpg",
    "baigongguan": "baigongguan.jpg",
    "hongyancun": "hongyancun.jpg",
    "jiangjie": "jiangjie.jpg",
    "xuxiaoxuan": "xuxiaoxuan.jpg",
    "xiaoluobo": "xiaoluobo.jpg",
    "bookcover": "bookcover.jpg",
    "flag": "flag.jpg",
    "cover": "cover.png",
}


def pic(key, cap, cls=""):
    return ('<figure class="pic %s"><img data-k="%s" alt="%s" title="点击放大">'
            '<figcaption>%s</figcaption></figure>' % (cls, key, cap, cap))


def build_slides():
    slides, notes, info = [], [], {}

    def slide(body, note="", cls="", bg=""):
        attr = ' data-bg="%s"' % bg if bg else ""
        slides.append('<section class="slide %s"%s><div class="wrap">%s</div></section>'
                      % (cls, attr, body))
        notes.append(note)

    def divider(ch, bg):
        slide('<div class="veil"></div><div class="divider anim">'
              '<div class="dnum">第 %s 章</div><div class="dname">%s</div>'
              '<div class="drule"></div><div class="dsub">%s</div></div>'
              % (ch["no"], ch["name"], ch["divider_sub"]), "", "dark", bg)

    # 1 封面
    slide('<div class="veil"></div><div class="hero anim">'
          '<div class="kicker">《红岩》阅读序列化成果</div>'
          '<h1>红岩记忆</h1><div class="sub">——为英雄立传，让精神可感</div>'
          '<div class="hrule"></div><div class="group">红星读书小组</div>'
          '<div class="hint">方向键翻页　·　单击图片放大　·　右下角 ☰ 是讲解批注（按 N）</div></div>',
          "各位老师、同学，大家好。我们是红星读书小组，今天汇报《红岩》的阅读成果。",
          "dark", "sculpture")

    # 2 目录
    targets = [2, 5, 12, 16, 19]
    toc = "".join(
        '<button class="toc-item" data-goto="%d"><span class="num">%s</span>'
        '<span class="tw"><b>%s</b><em>%s</em></span></button>'
        % (targets[k], ch["no"], ch["name"], ch["sub"])
        for k, ch in enumerate(M.CHAPTERS))
    slide('<div class="chip">目录</div><h1 class="title">今天的五个部分</h1>'
          '<div class="sub">点任意一行，直接跳到那一章</div><div class="rule"></div>'
          '<div class="toc-grid">%s</div>' % toc,
          "汇报分五部分：作品与背景、原著前五章细读、人物档案、遗物与现场、封面与精神。")

    # 3-4 第一章
    divider(M.CHAPTERS[0], "zhazidong_gate")
    facts = "".join('<div class="fact"><b>%s</b><span>%s</span></div>' % (k, v) for _, k, v in M.FACTS)
    slide('<div class="chip">第一章 · 红岩之魂</div><h1 class="title">一部写进几代人记忆的书</h1>'
          '<div class="rule"></div>'
          '<div class="cols two"><div class="txt">%s</div>%s</div><div class="facts">%s</div>'
          % ("".join("<p>%s</p>" % t for t in M.BACKGROUND_PARAS),
             pic("bookcover", "《红岩》初版封面（青松图）", "book"), facts),
          "《红岩》1961 年出版，作者罗广斌、杨益言都是渣滓洞、白公馆的幸存者。")

    plot = "".join('<div class="card"><div class="num">%s</div><h3>%s</h3><p>%s</p></div>' % (no, t, tx)
                   for no, t, tx in M.PLOT)
    slide('<div class="chip">第一章 · 故事梗概</div><h1 class="title">一条线索 · 四次转折</h1>'
          '<div class="rule"></div><div class="cols four">%s</div>'
          '<p class="body note-gray">1949 年 11 月 27 日，解放前夕，敌人制造血腥大屠杀；'
          '狱中同志在党组织领导下奋起越狱，血与火写成了最后一章。</p>' % plot,
          "小说以《挺进报》事件为线索，写了被捕、狱中斗争、大屠杀与越狱突围。")

    # 5-10 第二章
    divider(M.CHAPTERS[1], "zhazidong")
    rows = "".join(
        '<button class="ovrow" data-info="ch%d"><span class="ovno">%s</span>'
        '<span class="ovmain"><b>%s</b><em>%s　·　%s</em></span>'
        '<span class="ovp">%s</span></button>'
        % (i, c["no"], c["title"], c["time"], c["place"], c["people"])
        for i, c in enumerate(M.FIVE_READ))
    slide('<div class="chip">第二章 · 章回脉络</div><h1 class="title">原著前五章 · 一览</h1>'
          '<div class="sub">五章摆开了全书的人物、线索与地点　·　点一行看该章提要</div>'
          '<div class="rule"></div><div class="ovlist">%s</div>' % rows,
          "第二章只取原著前五章，逐章细读。这五章把人物、线索、地点都摆上了台面。")

    for i, c in enumerate(M.FIVE_READ):
        info["ch%d" % i] = {"t": "%s　%s" % (c["no"], c["title"]),
                            "b": "时间：%s\n地点：%s\n人物：%s\n\n%s\n\n细节与写法：%s\n\n读后记：%s"
                            % (c["time"], c["place"], c["people"], "\n".join(c["plot"]),
                               "；".join(c["details"]), c["takeaway"])}
        det = "".join("<li>%s</li>" % d for d in c["details"])
        slide('<div class="chip">第二章 · 前五章细读</div>'
              '<h1 class="title"><span class="cno">%s</span>%s</h1>'
              '<div class="meta">%s　·　%s　·　%s</div><div class="rule"></div>'
              '<div class="cols read"><div class="readtext">%s</div>'
              '<div class="side"><div class="detbox"><div class="detcap">细 节 与 写 法</div><ul>%s</ul></div>'
              '<div class="take"><div class="detcap light">读 后 记</div><p>%s</p></div></div></div>'
              % (c["no"], c["title"], c["time"], c["place"], c["people"],
                 "".join("<p>%s</p>" % t for t in c["plot"]), det, c["takeaway"]),
              "这一章延续前面的线索，把人物和地点的关系再推进一步。")

    # 11-15 第三章
    divider(M.CHAPTERS[2], "baigongguan")
    p = M.PEOPLE[0]
    slide('<div class="chip">第三章 · 群英档案</div><h1 class="title">许云峰</h1>'
          '<div class="sub">原型：%s　·　%s</div><div class="rule"></div>'
          '<div class="cols bio"><div class="portrait">%s</div><div class="txt">'
          '<div class="field"><b>身份</b><span>%s</span></div>'
          '<div class="field"><b>出身经历</b><span>%s</span></div>'
          '<div class="field"><b>关键事迹</b><span>%s</span></div>'
          '<div class="field"><b>性格品格</b><span>%s</span></div></div></div>'
          '<div class="quote"><div class="q">%s</div><div class="by">—— %s</div></div>'
          % (p["proto"], p["role"], pic("xuxiaoxuan", "许晓轩（1916—1949），许云峰、齐晓轩的原型之一", "port"),
             p["role"], p["origin"], p["deeds"], p["traits"], p["quote"], p["name"]),
          "许云峰的原型是许晓轩，白公馆狱中临时党支部书记。")

    p = M.PEOPLE[1]
    slide('<div class="chip">第三章 · 群英档案</div><h1 class="title">江姐</h1>'
          '<div class="sub">原型：%s　·　%s</div><div class="rule"></div>'
          '<div class="cols bio"><div class="portrait">%s</div><div class="txt">'
          '<div class="field"><b>身份</b><span>%s</span></div>'
          '<div class="field"><b>出身经历</b><span>%s</span></div>'
          '<div class="field"><b>关键事迹</b><span>%s</span></div>'
          '<div class="field"><b>性格品格</b><span>%s</span></div></div></div>'
          '<div class="quote"><div class="q">%s</div><div class="by">—— %s</div></div>'
          % (p["proto"], p["role"], pic("jiangjie", "江竹筠（1920—1949），江姐原型", "port"),
             p["role"], p["origin"], p["deeds"], p["traits"], p["quote"], p["name"]),
          "江姐原型江竹筠，负责《挺进报》发行，被捕后受尽酷刑。")

    for p in M.PEOPLE:
        info["p_" + p["name"]] = {
            "t": "%s（原型：%s）" % (p["name"], p["proto"]),
            "b": "身份：%s\n\n出身经历：%s\n\n关键事迹：%s\n\n性格品格：%s\n\n经典语段：%s"
                 % (p["role"], p["origin"], p["deeds"], p["traits"], p["quote"])}
    minis = "".join(
        '<button class="mini%s" data-info="p_%s"><span class="av">%s</span>'
        '<span class="mi"><b>%s</b><em>%s</em></span></button>'
        % (" neg" if p.get("negative") else "", p["name"], p["char"], p["name"], p["traits"])
        for p in M.PEOPLE)
    slide('<div class="chip">第三章 · 群英谱</div><h1 class="title">九人立传 · 一位反面典型作镜</h1>'
          '<div class="sub">点任意一张，看他的档案要点</div><div class="rule"></div>'
          '<div class="grid9">%s</div>'
          '<p class="body note-gray">许云峰、江姐、华子良、小萝卜头、成岗、刘思扬、齐晓轩、双枪老太婆——'
          '八位英烈，一位叛徒，每人为一张独立档案卡。</p>' % minis,
          "八位英烈加一位叛徒，各有档案卡。点开可以看细节。")

    # 16-17 第四章
    divider(M.CHAPTERS[3], "hongyancun")
    relics = "".join('<div class="card relic"><div class="ric">%s</div><h3>%s</h3>'
                     '<div class="cap">%s</div><p>%s</p></div>' % (r["icon"], r["title"], r["who"], r["story"])
                     for r in M.RELICS)
    slide('<div class="chip">第四章 · 遗物与现场</div><h1 class="title">英雄遗物与故事</h1>'
          '<div class="sub">四件遗物 · 四段生命　·　点图放大</div><div class="rule"></div>'
          '<div class="relic-grid">%s</div>'
          '<div class="pics-row two">%s%s</div>'
          % (relics, pic("flag", "狱中绣制的五星红旗（白公馆陈列）", "wide"),
             pic("bookcover", "小说《红岩》初版封面", "wide")),
          "四件遗物：托孤遗书、铅笔头、狱中红旗、地牢暗道。红旗是凭想象绣的，五颗星摆成“一心向党”。")

    sites = "".join('<div class="site"><b>%s</b><p>%s</p></div>' % (n, t) for n, t in M.SITES)
    slide('<div class="chip">第四章 · 历史现场</div><h1 class="title">红岩遗址与纪念地</h1>'
          '<div class="sub">一处遗址 · 一段记忆　·　点图放大</div><div class="rule"></div>'
          '<div class="sites">%s</div>'
          '<div class="pics-row">%s%s%s%s</div>'
          % (sites,
             pic("zhazidong", "渣滓洞集中营旧址", "sm"),
             pic("baigongguan", "白公馆看守所旧址", "sm"),
             pic("hongyancun", "红岩村 · 八路军驻渝办事处", "sm"),
             pic("sculpture", "歌乐山烈士陵园 · 烈士群雕", "sm")),
          "渣滓洞、白公馆、红岩村、歌乐山烈士陵园——走进这些地方，历史就不只是纸上的字。")

    # 18-20 第五章
    divider(M.CHAPTERS[4], "sculpture")
    elems = "".join('<div class="card"><h3>%s</h3><p>%s</p></div>' % (k, v) for k, v in M.COVER_ELEMS)
    slide('<div class="chip">第五章 · 封面创意</div><h1 class="title">我们自己的这本《红岩记忆》</h1>'
          '<div class="sub">取名 · 主色 · 主图 · 点缀</div><div class="rule"></div>'
          '<div class="cols two"><div class="coverwrap">%s</div><div class="elems">%s</div></div>'
          % (pic("cover", "纪念册封面设计稿"), elems),
          "封面的四个设计选择：整体基调、主色、主图、点缀。")

    spirit = "".join('<div class="card"><div class="num">%s</div><h3>%s</h3><p>%s</p></div>' % s
                     for s in M.SPIRIT)
    slide('<div class="chip">第五章 · 红岩精神</div><h1 class="title">四个词，四代人都听得懂</h1>'
          '<div class="rule"></div><div class="cols four">%s</div>'
          '<p class="body note-gray">%s</p>' % (spirit, M.SPIRIT_NOTE),
          "红岩精神：坚定的理想信念、宁死不屈的斗争、舍己为人的奉献、乐观坚定的必胜信念。")

    # 21 互动：考一考
    quiz = [
        ("小说开篇，余新江到书店找的是谁？", ["许云峰", "甫志高", "成岗"], 1,
         "第一章写的就是余新江向甫志高汇报厂里的情况。"),
        ("郑克昌第一次露面，是在哪个地方？", ["沙坪书店", "渣滓洞", "长江码头"], 0,
         "他以“追求进步的青年”身份进书店，试探联络站。"),
        ("江姐在码头看到的惨状，指的是什么？", ["壮丁被绳串着押上船", "难友被押赴刑场", "学生被军警驱赶"], 0,
         "第四章写江姐临行前在码头看见壮丁被绳索串着押走。"),
        ("白公馆狱中同志绣红旗，靠的是什么？", ["一张照片", "想象", "广播里的描述"], 1,
         "他们只知道国旗是五星红旗，就凭想象把五星摆成了“一心向党”的样子。"),
    ]
    qhtml = "".join(
        '<div class="quiz" data-ans="%d"><div class="qq">%d. %s</div><div class="opts">%s</div>'
        '<div class="fb"></div></div>'
        % (ans, i + 1, q, "".join('<button class="opt" data-i="%d">%s</button>' % (j, o)
                                  for j, o in enumerate(opts)))
        for i, (q, opts, ans, exp) in enumerate(quiz))
    expl = json.dumps({str(i): q[3] for i, q in enumerate(quiz)}, ensure_ascii=False)
    slide('<div class="chip">互动 · 考一考</div><h1 class="title">四个问题，看看谁听进去了</h1>'
          '<div class="sub">点选项，立刻知道对错　·　可以一直点到答对</div><div class="rule"></div>'
          '<div class="quiz-wrap" data-exp=\'%s\'>%s</div>' % (expl, qhtml),
          "最后做个小测验，四个问题都在前五章里。")

    # 22 结语
    slide('<div class="veil"></div><div class="hero anim">'
          '<div class="kicker">结语</div>'
          '<h1 class="end">%s</h1><div class="hrule"></div>'
          '<div class="sub">%s　%s</div>'
          '<div class="group">红星读书小组　·　谢谢</div></div>'
          % (M.ENDING[0].rstrip("；"), M.ENDING[1].rstrip("；"), M.ENDING[2]),
          "读红岩，我们懂得了信仰的重量。汇报到此结束，谢谢大家。",
          "dark", "sculpture")

    return "".join(slides), notes, info


CSS = """
:root{--red:#8e1b1b;--red2:#c1272d;--gold:#d9a520;--gold-l:#f0c86e;--cream:#fbf4e8;
 --ink:#2b2b2b;--gray:#8a7a6a;--line:#e3d3bd}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%;overflow:hidden;background:#140607;color:var(--ink);
 font-family:"PingFang SC","Microsoft YaHei","微软雅黑",sans-serif;-webkit-tap-highlight-color:transparent}
#gate{position:fixed;inset:0;z-index:3000;display:flex;align-items:center;justify-content:center;padding:20px;
 background:radial-gradient(circle at 50% 30%,#3b0d10,#0e0405 72%)}
.gate-box{width:min(92vw,420px);padding:34px 28px;text-align:center;border-radius:16px;
 background:rgba(255,255,255,.06);border:1px solid rgba(255,215,150,.22)}
.gate-box .star{color:var(--gold-l);font-size:30px;letter-spacing:.3em}
.gate-box h1{color:var(--gold-l);font-size:28px;letter-spacing:.16em;margin:10px 0 6px}
.gate-box p{color:rgba(255,225,190,.7);font-size:13px;margin-bottom:20px}
#pw{width:100%;padding:12px 14px;border-radius:8px;border:1px solid rgba(255,215,150,.28);
 background:rgba(0,0,0,.35);color:#fff;font-size:16px;text-align:center;letter-spacing:.1em;outline:none}
#unlock{margin-top:14px;width:100%;padding:12px;border:0;border-radius:8px;cursor:pointer;
 background:linear-gradient(135deg,#c1272d,#8e1b1b);color:#fff;font-size:15px;font-weight:700;letter-spacing:.1em}
#unlock:disabled{opacity:.65;cursor:default}
.gate-err{min-height:18px;margin-top:10px;color:#ff9a9a;font-size:13px}
#deck{position:fixed;inset:0}
.slide{position:absolute;inset:0;overflow-y:auto;opacity:0;visibility:hidden;transform:scale(1.015);
 transition:opacity .5s ease,transform .5s ease,visibility .5s;background:var(--cream);
 background-size:cover;background-position:center}
.slide.on{opacity:1;visibility:visible;transform:scale(1);z-index:2;animation:slideIn .5s cubic-bezier(.2,.8,.2,1) both}
@keyframes slideIn{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.wrap{min-height:100%;display:flex;flex-direction:column;justify-content:center;
 padding:6vh 5vw 11vh}
.slide.dark .wrap{align-items:center;text-align:center}
.slide .veil{position:absolute;inset:0;z-index:0;pointer-events:none;
 background:linear-gradient(180deg,rgba(18,4,6,.72),rgba(18,4,6,.9))}
.wrap>*{position:relative;z-index:1}
.wrap>.veil{position:absolute;z-index:0}
.anim{opacity:0;transform:translateY(18px);transition:opacity .55s cubic-bezier(.2,.7,.2,1),transform .55s cubic-bezier(.2,.7,.2,1)}
.slide.on .anim{opacity:1;transform:none}
.hero{max-width:1000px}
.hero .kicker{color:var(--gold-l);letter-spacing:.34em;font-size:clamp(11px,1.2vw,15px)}
.hero h1{color:#fff;font-size:clamp(44px,7.6vw,104px);letter-spacing:.14em;font-weight:800;margin:.12em 0 .1em;
 text-shadow:0 8px 34px rgba(0,0,0,.45)}
.hero h1.end{font-size:clamp(24px,3.2vw,42px);letter-spacing:.06em;line-height:1.6}
.hero .sub{color:rgba(255,240,225,.92);font-size:clamp(13px,1.7vw,22px)}
.hero .hrule{width:min(34vw,360px);height:2px;margin:18px auto;
 background:linear-gradient(90deg,transparent,var(--gold),transparent)}
.hero .group{color:rgba(240,205,160,.92);letter-spacing:.24em;font-size:clamp(11px,1.3vw,15px);margin-top:6px}
.hero .hint{margin-top:22px;color:rgba(255,235,215,.6);font-size:12px;letter-spacing:.08em}
.divider{text-align:center}
.divider .dnum{color:var(--gold-l);letter-spacing:.4em;font-size:clamp(11px,1.2vw,15px)}
.divider .dname{text-shadow:0 6px 30px rgba(0,0,0,.55);color:#fff;font-size:clamp(32px,5.4vw,72px);letter-spacing:.1em;font-weight:800;margin:.16em 0}
.divider .drule{width:min(28vw,300px);height:1px;margin:0 auto;background:rgba(240,200,140,.6)}
.divider .dsub{text-shadow:0 2px 12px rgba(0,0,0,.5);color:rgba(255,240,222,.92);margin-top:16px;letter-spacing:.18em;font-size:clamp(11px,1.3vw,15px)}
.chip{display:inline-block;align-self:flex-start;color:var(--red2);letter-spacing:.24em;font-size:clamp(10px,1.05vw,13px);
 padding:4px 10px;border:1px solid var(--line);border-radius:2px;margin-bottom:10px}
.title{font-size:clamp(22px,3.2vw,44px);color:var(--red);font-weight:800;letter-spacing:.03em;line-height:1.3}
.title .cno{color:var(--red2);margin-right:.5em}
.sub{color:var(--gray);font-size:clamp(11px,1.2vw,14px);margin-top:.5em;letter-spacing:.04em}
.meta{color:var(--gray);font-size:clamp(10px,1.1vw,13px);margin-top:.6em;letter-spacing:.06em}
.rule{height:2px;margin:clamp(12px,2vh,20px) 0;background:linear-gradient(90deg,var(--red2),rgba(193,39,45,.05))}
.body{font-size:clamp(12px,1.35vw,16px);line-height:1.9;color:var(--ink);text-align:justify}
.note-gray{color:var(--gray);margin-top:clamp(10px,1.6vh,18px)}
.cols{display:grid;gap:clamp(14px,2vw,30px)}
.cols.two{grid-template-columns:1.2fr .8fr;align-items:start}
.cols.bio{grid-template-columns:.95fr 1.05fr;align-items:center}
.cols.three{grid-template-columns:1.6fr .7fr .7fr;align-items:start}
.cols.four{grid-template-columns:repeat(4,1fr)}
.cols.read{grid-template-columns:1.5fr 1fr;align-items:start;gap:clamp(16px,2.4vw,36px)}
.txt p{font-size:clamp(12px,1.3vw,15.5px);line-height:1.95;text-align:justify;margin-bottom:.85em;color:var(--ink)}
.card{background:#fff;border-left:3px solid var(--red2);padding:clamp(12px,1.5vw,20px);border-radius:2px;
 box-shadow:0 8px 22px rgba(120,60,40,.06)}
.card h3{font-size:clamp(13px,1.5vw,18px);color:var(--red);margin-bottom:.4em}
.card p{font-size:clamp(11px,1.15vw,13.5px);line-height:1.8;color:#40393a}
.card .num{color:var(--gold);font-weight:800;font-size:clamp(15px,1.9vw,24px)}
.card .cap{color:var(--gray);font-size:clamp(10px,1.05vw,12.5px);margin-bottom:.5em}
.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);
 margin-top:clamp(12px,2vh,20px);border:1px solid var(--line)}
.facts .fact{background:#fff;padding:clamp(8px,1.2vw,14px)}
.facts .fact b{display:block;color:var(--gold);font-size:clamp(10px,1.05vw,12.5px);letter-spacing:.1em;margin-bottom:.3em}
.facts .fact span{font-size:clamp(10px,1.1vw,13px);line-height:1.7;color:var(--ink)}
.pic{margin:0;background:#fff;padding:10px 10px 8px;border:1px solid var(--line);border-radius:2px;
 box-shadow:0 10px 26px rgba(120,60,40,.1);cursor:zoom-in;transition:transform .25s}
.pic:hover{transform:translateY(-3px);box-shadow:0 18px 42px rgba(96,22,22,.18)}
.pic img{display:block;width:100%;height:auto;border-radius:1px}
.pic figcaption{margin-top:.55em;font-size:clamp(9px,1vw,11.5px);color:var(--gray);text-align:center;letter-spacing:.03em}
.pic.book img{max-height:44vh;object-fit:contain;margin:0 auto}
.pic.book{transform:rotate(-1.2deg)}
.pic.book:hover{transform:rotate(0) translateY(-3px)}
.portrait{display:flex;justify-content:center}
.pic.port{width:auto;display:inline-block}
.pic.port img{width:auto;max-width:100%;max-height:42vh;object-fit:contain;margin:0 auto}
.pic.sm img{max-height:22vh;object-fit:cover}
.relic-grid{display:grid;grid-template-columns:1fr 1fr;gap:clamp(8px,1.2vh,14px) clamp(10px,1.4vw,18px)}
.card.relic{padding:clamp(10px,1.2vw,16px)}
.card.relic p{font-size:clamp(10px,1.1vw,12.5px);line-height:1.7}
.pics-row.two{grid-template-columns:1fr 1fr;gap:clamp(10px,1.6vw,24px);margin-top:clamp(8px,1.2vh,14px)}
.pic.wide img{max-height:12vh;object-fit:cover}
.pics-row{display:grid;grid-template-columns:repeat(4,1fr);gap:clamp(10px,1.4vw,18px);margin-top:clamp(12px,2vh,20px)}
.relics-col{display:grid;gap:clamp(8px,1.2vh,14px)}
.card.relic .ric{color:var(--gold);font-size:clamp(15px,1.9vw,22px);margin-bottom:.2em}
.ovlist{display:flex;flex-direction:column;gap:clamp(6px,.9vh,10px)}
.ovrow{display:grid;grid-template-columns:.9fr 3.4fr 2.2fr;gap:clamp(8px,1.4vw,20px);align-items:baseline;
 text-align:left;font:inherit;cursor:pointer;background:rgba(255,255,255,.7);border:0;border-left:3px solid var(--red2);
 padding:clamp(7px,1.1vh,12px) clamp(10px,1.4vw,18px);transition:background .2s,transform .2s}
.ovrow:hover{background:#fff;transform:translateX(3px)}
.ovno{color:var(--red2);font-weight:700;font-size:clamp(12px,1.45vw,17px);letter-spacing:.08em}
.ovmain b{display:block;font-size:clamp(13px,1.55vw,18px);color:var(--ink)}
.ovmain em{display:block;margin-top:.3em;font-style:normal;font-size:clamp(10px,1.1vw,12.5px);color:var(--gray)}
.ovp{font-size:clamp(10px,1.1vw,12.5px);color:#8a6a1e;line-height:1.7}
.readtext p{font-size:clamp(12px,1.3vw,15px);line-height:1.95;text-align:justify;margin-bottom:.9em;color:var(--ink)}
.detbox{background:#fcf3e4;border:1px solid #e6d2b0;padding:clamp(11px,1.4vw,18px)}
.detcap{font-size:clamp(9px,.95vw,11px);letter-spacing:.24em;color:#8a6a1e;font-weight:700;margin-bottom:.7em}
.detcap.light{color:#f0c880}
.detbox ul{list-style:none;display:flex;flex-direction:column;gap:clamp(6px,.9vh,10px)}
.detbox li{font-size:clamp(11px,1.2vw,13.5px);line-height:1.8;padding-left:1em;position:relative}
.detbox li::before{content:"·";position:absolute;left:0;color:#8a6a1e;font-weight:700}
.take{margin-top:clamp(9px,1.3vh,14px);background:#8e1b1b;padding:clamp(10px,1.3vw,16px)}
.take p{color:#fff2dc;font-size:clamp(11px,1.2vw,14px);line-height:1.75;font-weight:600}
.field{display:grid;grid-template-columns:5em 1fr;gap:.6em;padding:.55em 0;border-bottom:1px dashed var(--line)}
.field b{color:var(--red2);font-size:clamp(10px,1.1vw,13px);letter-spacing:.06em}
.field span{font-size:clamp(11px,1.2vw,13.5px);line-height:1.8}
.quote{margin-top:clamp(12px,2vh,22px);background:#8e1b1b;padding:clamp(13px,1.8vw,24px);text-align:center}
.quote .q{color:#fff2dc;font-size:clamp(12px,1.5vw,17px);line-height:1.85;letter-spacing:.02em}
.quote .by{margin-top:.6em;color:rgba(255,226,190,.8);font-size:clamp(10px,1.1vw,12.5px)}
.grid9{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(8px,1.2vw,14px)}
.mini{display:flex;align-items:center;gap:.6em;text-align:left;font:inherit;cursor:pointer;
 background:#fff;border:1px solid var(--line);padding:clamp(8px,1vw,12px);transition:all .2s}
.mini:hover{border-color:var(--red2);transform:translateY(-2px)}
.mini.neg{border-color:#c9b6a0;background:#f7f2ea}
.mini .av{flex:0 0 auto;width:2.1em;height:2.1em;display:grid;place-items:center;border-radius:50%;
 background:var(--red);color:#fff;font-size:clamp(12px,1.4vw,16px)}
.mini.neg .av{background:#6d5b4a}
.mini .mi b{display:block;font-size:clamp(11px,1.25vw,14px);color:var(--ink)}
.mini .mi em{display:block;font-style:normal;font-size:clamp(9px,1vw,11.5px);color:var(--gray);line-height:1.5}
.sites{display:grid;grid-template-columns:1fr 1fr;gap:.4em clamp(16px,3vw,44px)}
.site b{color:var(--red2);font-size:clamp(11px,1.3vw,14px)}
.site p{font-size:clamp(10px,1.15vw,13px);line-height:1.75;color:var(--ink);margin:.2em 0 .6em}
.coverwrap img{max-height:58vh;object-fit:contain;margin:0 auto}
.elems{display:grid;gap:clamp(8px,1.2vh,14px)}
.toc-grid{display:grid;grid-template-columns:1fr 1fr;gap:clamp(10px,1.8vh,22px) clamp(20px,4vw,70px)}
.toc-item{display:flex;align-items:center;gap:clamp(10px,1.4vw,18px);text-align:left;font:inherit;cursor:pointer;
 background:none;border:0;padding:.5em .2em;border-bottom:1px solid var(--line);transition:all .2s}
.toc-item:hover{border-color:var(--red2);transform:translateX(4px)}
.toc-item .num{flex:0 0 auto;width:clamp(30px,3vw,42px);height:clamp(30px,3vw,42px);border-radius:50%;
 display:grid;place-items:center;background:var(--red);color:#fff;font-size:clamp(13px,1.6vw,19px)}
.toc-item .tw b{display:block;color:var(--red);font-size:clamp(14px,1.8vw,22px);letter-spacing:.04em}
.toc-item .tw em{display:block;font-style:normal;color:var(--gray);font-size:clamp(10px,1.1vw,13px);margin-top:.2em}
.quiz-wrap{display:grid;grid-template-columns:1fr 1fr;gap:clamp(10px,1.6vw,20px) clamp(14px,2.4vw,32px)}
.quiz{background:#fff;border-top:3px solid var(--red2);padding:clamp(10px,1.4vw,18px)}
.quiz .qq{font-size:clamp(11px,1.3vw,14.5px);font-weight:700;color:var(--ink);margin-bottom:.6em}
.opts{display:flex;flex-wrap:wrap;gap:.5em}
.opt{font:inherit;cursor:pointer;padding:.35em .8em;border:1px solid var(--line);background:#fdfaf4;
 font-size:clamp(10px,1.15vw,13px);color:var(--ink);transition:all .18s}
.opt:hover{border-color:var(--red2);background:#fff}
.opt.right{background:#e8f0df;border-color:#6f8f4b;color:#3f5626;font-weight:700}
.opt.wrong{background:#fbe6e4;border-color:#c1272d;color:#8e1b1b}
.fb{margin-top:.6em;font-size:clamp(10px,1.1vw,12.5px);color:var(--gray);line-height:1.7;min-height:1.2em}
#toolbar{position:fixed;right:18px;bottom:16px;z-index:1500;display:flex;align-items:center;gap:10px;
 background:rgba(28,10,10,.72);border:1px solid rgba(255,215,150,.18);border-radius:40px;
 padding:6px 10px}
#toolbar button{width:30px;height:30px;border-radius:50%;border:0;cursor:pointer;color:#f6e2c6;
 background:rgba(255,255,255,.08);font-size:14px;line-height:1}
#toolbar button:hover{background:rgba(255,255,255,.18)}
#toolbar .nav{display:flex;align-items:center;gap:6px;color:#f6e2c6;font-size:12px;letter-spacing:.08em}
#counter{min-width:3.6em;text-align:center}
#pbar{position:fixed;left:0;top:0;height:3px;width:0;background:linear-gradient(90deg,#c1272d,#e6b45a);z-index:1600;transition:width .3s}
#notes{position:fixed;top:0;right:0;bottom:0;width:min(88vw,360px);z-index:1700;transform:translateX(102%);
 transition:transform .32s;background:#1b0a0b;color:#f0dcc2;display:flex;flex-direction:column;
 border-left:1px solid rgba(255,215,150,.2)}
#notes.open{transform:none}
#notes .nh{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;
 border-bottom:1px solid rgba(255,215,150,.16);font-size:13px;letter-spacing:.16em}
#notes .nh button{background:none;border:0;color:#f0dcc2;font-size:16px;cursor:pointer}
#notes .nb{padding:16px;font-size:13.5px;line-height:1.95;color:#e8d6bd;overflow-y:auto}
.modal{position:fixed;inset:0;z-index:2000;display:none;align-items:center;justify-content:center;padding:24px;
 background:rgba(15,4,5,.62)}
.modal.show{display:flex}
.modal-box{width:min(92vw,660px);max-height:82vh;overflow-y:auto;background:var(--cream);border-top:4px solid var(--red2);
 padding:clamp(18px,2.4vw,30px)}
.modal-box .mh{display:flex;justify-content:space-between;align-items:flex-start;gap:1em;margin-bottom:.7em}
.modal-box .mt{font-size:clamp(15px,1.9vw,21px);color:var(--red);font-weight:800}
.modal-box .mc{background:none;border:0;font-size:18px;cursor:pointer;color:var(--gray)}
.modal-box .mb{font-size:clamp(12px,1.3vw,14.5px);line-height:1.95;color:var(--ink);white-space:pre-wrap;text-align:justify}
#lightbox{position:fixed;inset:0;z-index:2500;display:none;align-items:center;justify-content:center;
 background:rgba(8,3,4,.94);padding:4vh 6vw;cursor:zoom-out}
#lightbox.show{display:flex}
body.lb-open #toolbar{opacity:0;pointer-events:none}
#lightbox img{max-width:92vw;max-height:82vh;height:auto;box-shadow:0 20px 60px rgba(0,0,0,.6)}
#lb-cap{position:absolute;bottom:2.6vh;left:0;right:0;text-align:center;color:rgba(255,235,215,.8);
 font-size:13px;letter-spacing:.08em}
#lb-count{position:absolute;top:3vh;right:5vw;color:rgba(255,235,215,.7);font-size:12px;letter-spacing:.1em}
.lb-btn{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:44px;border-radius:50%;border:0;
 background:rgba(255,255,255,.1);color:#fff;font-size:20px;cursor:pointer}
#lb-prev{left:2.4vw} #lb-next{right:2.4vw}

/* 侧边点导航 */
#dots{position:fixed;left:14px;top:50%;transform:translateY(-50%);z-index:1450;display:flex;
 flex-direction:column;gap:7px;padding:8px 6px;border-radius:20px;background:rgba(28,10,10,.4);
 backdrop-filter:blur(4px);opacity:.55;transition:opacity .25s}
#dots:hover{opacity:1}
#dots button{width:6px;height:6px;padding:0;border:0;border-radius:3px;cursor:pointer;
 background:rgba(255,235,215,.45);transition:all .25s}
#dots button:hover{background:rgba(255,235,215,.9)}
#dots button.cur{height:18px;background:linear-gradient(180deg,#e6b45a,#c1272d)}
@media(max-width:900px){#dots{display:none}}
#ink{position:fixed;inset:0;z-index:1400;display:none;cursor:crosshair;touch-action:none}
#ink.on{display:block}

/* ===== 动效 ===== */
@keyframes rise{from{opacity:0;transform:translateY(26px) scale(.985)}to{opacity:1;transform:none}}
.wrap > *.in,.ovrow.in,.mini.in,.quiz.in,.toc-item.in,.site.in,.field.in,.card.in,.pic.in{
 animation:rise .58s cubic-bezier(.2,.75,.25,1) backwards;animation-delay:calc(var(--i,0) * 48ms)}
/* 标题逐字 */
.hsplit{letter-spacing:0!important}
.hsplit > span{display:inline-block;animation:chIn .58s cubic-bezier(.2,.8,.2,1) backwards;
 animation-delay:calc(var(--i,0) * 32ms)}
@keyframes chIn{from{opacity:0;transform:translateY(.5em) rotate(1.2deg);filter:blur(4px)}to{opacity:1;transform:none;filter:none}}
.hero h1,.divider .dname{animation:tglow 7s ease-in-out infinite}
@keyframes tglow{0%,100%{text-shadow:0 8px 30px rgba(0,0,0,.42)}50%{text-shadow:0 8px 42px rgba(255,132,96,.3)}}
/* 翻页方向 */
body.back .slide.on{animation-name:slideInBack}
@keyframes slideIn{from{opacity:0;transform:translateY(14px) scale(.994)}to{opacity:1;transform:none}}
@keyframes slideInBack{from{opacity:0;transform:translateY(-14px) scale(.994)}to{opacity:1;transform:none}}
/* 分隔页 Ken Burns */
.slide.dark{background-image:none}
.slide.dark::before{content:"";position:absolute;inset:-3.5%;z-index:0;background-image:var(--bg,none);
 background-size:cover;background-position:center;animation:kb 30s ease-in-out infinite alternate}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.07)}}
/* 细线展开 */
.rule{transform:scaleX(0);transform-origin:left;transition:transform .95s cubic-bezier(.2,.8,.2,1) .18s}
.slide.on .rule{transform:scaleX(1)}
/* 分隔页金线扫光 */
.drule{position:relative;overflow:hidden}
.drule::after{content:"";position:absolute;top:-3px;left:-46%;width:46%;height:7px;
 background:linear-gradient(90deg,transparent,#ffe8bb,transparent);animation:sheen 3.4s 1s ease-in-out infinite}
@keyframes sheen{0%{transform:translateX(0)}55%,100%{transform:translateX(330%)}}
/* 目录行指示条 */
.toc-item,.ovrow{position:relative}
.toc-item::before,.ovrow::before{content:"";position:absolute;left:-2px;top:9%;bottom:9%;width:3px;
 background:linear-gradient(180deg,var(--red2),var(--gold));transform:scaleY(0);transform-origin:top;
 transition:transform .32s cubic-bezier(.2,.8,.2,1)}
.toc-item:hover::before,.ovrow:hover::before{transform:scaleY(1)}
/* 旧页离场 */
.slide{filter:blur(0);transition:opacity .18s ease,transform .18s ease,visibility .18s,filter .2s ease}
.slide:not(.on){filter:blur(3px)}
/* 立体倾斜 */
.card,.mini,.pic{transition:transform .3s cubic-bezier(.2,.8,.2,1),box-shadow .3s;will-change:transform}
.pic:not(.book){overflow:hidden}
.pic:not(.book) img{transition:transform .55s cubic-bezier(.2,.8,.2,1)}
.pic:not(.book):hover img{transform:scale(1.04)}
/* 灯箱 */
#lightbox{backdrop-filter:blur(7px);-webkit-backdrop-filter:blur(7px)}
#lightbox img{opacity:0;transform:scale(.93);transition:transform .42s cubic-bezier(.2,.8,.2,1),opacity .3s}
#lightbox.show img{opacity:1;transform:none}
/* 进度条流光 */
#pbar{overflow:hidden}
#pbar::after{content:"";position:absolute;top:0;bottom:0;width:64px;left:0;
 background:linear-gradient(90deg,transparent,rgba(255,255,255,.8),transparent);animation:pflow 2.1s linear infinite}
@keyframes pflow{from{transform:translateX(-66px)}to{transform:translateX(66px)}}
/* 侧边点导航脉冲 */
#dots button{position:relative}
#dots button.cur{animation:dotglow 2.6s ease-in-out infinite}
@keyframes dotglow{0%,100%{box-shadow:0 0 0 0 rgba(230,180,90,.4)}55%{box-shadow:0 0 0 6px rgba(230,180,90,0)}}
/* 答题反馈 */
@keyframes shake{10%,90%{transform:translateX(-2px)}30%,70%{transform:translateX(3px)}50%{transform:translateX(-4px)}}
@keyframes pop{0%{transform:scale(1)}45%{transform:scale(1.07)}100%{transform:scale(1)}}
.opt.wrong{animation:shake .42s}
.opt.right{animation:pop .48s,okglow .85s ease-out}
@keyframes okglow{0%{box-shadow:0 0 0 0 rgba(46,125,50,.45)}100%{box-shadow:0 0 0 18px rgba(46,125,50,0)}}
@media(max-width:900px){
 .cols.two,.cols.three,.cols.four,.cols.read,.pics-row,.quiz-wrap,.toc-grid{grid-template-columns:1fr}
 .grid9{grid-template-columns:repeat(2,1fr)}
 .facts{grid-template-columns:1fr 1fr}
 .sites{grid-template-columns:1fr}
 .slide{padding:6vh 5vw 11vh}
 .pic.sm img{max-height:18vh}
}
"""

JS = r"""
var CT='__CT__', SALT='__SALT__', IV='__IV__', ITER=__ITER__, AAD='__AAD__';
function b64(s){var bin=atob(s),u=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u;}
var TE=new TextEncoder();
async function deriveKey(pw,salt){
  var base=await crypto.subtle.importKey('raw',TE.encode(pw),'PBKDF2',false,['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2',salt:salt,iterations:ITER,hash:'SHA-256'},
    base,{name:'AES-GCM',length:256},false,['decrypt']);
}
async function unlock(){
  var pw=document.getElementById('pw').value.trim();
  var err=document.getElementById('err'),btn=document.getElementById('unlock');
  if(!pw){err.textContent='请输入密码';return;}
  err.textContent='';btn.disabled=true;btn.textContent='解密中…';
  try{
    var key=await deriveKey(pw,b64(SALT));
    var pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:b64(IV),additionalData:TE.encode(AAD)},key,b64(CT));
    var data=JSON.parse(new TextDecoder().decode(pt));
    window.IMG=data.imgs||{};
    document.getElementById('deck').innerHTML=data.h;
    document.getElementById('gate').style.display='none';
    document.getElementById('deck').style.display='block';
    window.NOTES=data.notes||[];window.INFO=data.info||{};
    boot();
  }catch(e){
    err.textContent='密码不对，再试一次';btn.disabled=false;btn.textContent='解密并进入';
  }
}
document.getElementById('unlock').addEventListener('click',unlock);
document.getElementById('pw').addEventListener('keydown',function(e){if(e.key==='Enter')unlock();});

var slides=[],cur=0,busy=false,penOn=false,lbList=[],lbIdx=0;
function boot(){
  slides=[].slice.call(document.querySelectorAll('.slide'));
  document.querySelectorAll('img[data-k]').forEach(function(im){
    var k=im.getAttribute('data-k');if(window.IMG[k])im.src=window.IMG[k];
  });
  slides.forEach(function(s){
    var k=s.getAttribute('data-bg');
    if(k&&window.IMG[k]){s.style.setProperty('--bg','url("'+window.IMG[k]+'")');}
  });
  document.getElementById('deck').addEventListener('click',function(e){
    if(penOn)return;
    var img=e.target.closest('img[data-k]');
    if(img){openLB(img);return;}
    var opt=e.target.closest('.opt');
    if(opt){answer(opt);return;}
    var g=e.target.closest('[data-goto]');
    if(g){go(parseInt(g.getAttribute('data-goto'),10));return;}
    var n=e.target.closest('[data-info]');
    if(n){openInfo(n.getAttribute('data-info'));return;}
    if(e.target.closest('.quiz'))return;
    go(cur+1);
  });
  document.addEventListener('keydown',onKey);
  var sx=0,sy=0;
  document.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;sy=e.touches[0].clientY;},{passive:true});
  document.addEventListener('touchend',function(e){
    if(document.getElementById('lightbox').classList.contains('show'))return;
    if(penOn)return;
    var dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;
    if(Math.abs(dx)>50&&Math.abs(dx)>Math.abs(dy))go(cur+(dx<0?1:-1));
  },{passive:true});
  var wheelLock=0;
  document.addEventListener('wheel',function(e){
    if(document.getElementById('lightbox').classList.contains('show'))return;
    if(document.querySelector('.modal.show'))return;
    var now=Date.now();if(now-wheelLock<800)return;
    if(Math.abs(e.deltaY)<24)return;
    wheelLock=now;go(cur+(e.deltaY>0?1:-1));
  },{passive:true});
  window.addEventListener('resize',function(){if(penOn)sizeInk();});
  var dots=document.getElementById('dots');
  slides.forEach(function(_,i){
    var b=document.createElement('button');
    b.title=(i+1)+' / '+slides.length;
    b.addEventListener('click',function(e){e.stopPropagation();go(i);});
    dots.appendChild(b);
  });
  apply();
}
function onKey(e){
  if(document.getElementById('gate').style.display!=='none')return;
  if(document.getElementById('lightbox').classList.contains('show')){
    if(e.key==='Escape')closeLB();
    else if(e.key==='ArrowRight'||e.key===' ')stepLB(1);
    else if(e.key==='ArrowLeft')stepLB(-1);
    e.preventDefault();return;
  }
  if(document.querySelector('.modal.show')){if(e.key==='Escape')closeModal();return;}
  if(['ArrowRight','ArrowDown','PageDown',' ','Enter'].indexOf(e.key)>=0){go(cur+1);e.preventDefault();}
  else if(['ArrowLeft','ArrowUp','PageUp','Backspace'].indexOf(e.key)>=0){go(cur-1);e.preventDefault();}
  else if(e.key==='Home')go(0);
  else if(e.key==='End')go(slides.length-1);
  else if(e.key==='n'||e.key==='N')toggleNotes();
  else if(e.key==='p'||e.key==='P')togglePen();
}
function go(n){
  if(busy||!slides.length)return;busy=true;
  var t=Math.max(0,Math.min(slides.length-1,n));
  document.body.classList.toggle('back',t<cur);
  cur=t;apply();
  setTimeout(function(){busy=false;},380);
}
function splitTitle(el){
  if(!el||el.dataset.split)return;
  var txt=el.textContent;
  el.dataset.split='1';
  el.classList.add('hsplit');
  el.textContent='';
  txt.split('').forEach(function(c,i){
    var sp=document.createElement('span');
    sp.style.setProperty('--i',i);
    sp.textContent=(c===' '?'\u00a0':c);
    el.appendChild(sp);
  });
}
function animateIn(sl){
  if(!sl)return;
  splitTitle(sl.querySelector('.divider .dname'));
  splitTitle(sl.querySelector('.hero h1:not(.end)'));
  var seen=[],kids=[];
  [].slice.call(sl.querySelectorAll('.wrap > *, .ovrow, .mini, .quiz, .toc-item, .site, .field, .card, .pic'))
    .forEach(function(el){
      if(el.classList.contains('veil')||el.classList.contains('hsplit'))return;
      if(seen.indexOf(el)>=0)return;seen.push(el);kids.push(el);
    });
  kids.forEach(function(el,i){el.classList.remove('in');el.style.setProperty('--i',Math.min(i,9));});
  void sl.offsetWidth;
  kids.forEach(function(el){el.classList.add('in');});
}
function apply(){
  slides.forEach(function(s,i){s.classList.toggle('on',i===cur);});
  var ds=document.querySelectorAll('#dots button');
  ds.forEach(function(b,i){b.classList.toggle('cur',i===cur);});
  animateIn(slides[cur]);
  var c=document.getElementById('counter');if(c)c.textContent=(cur+1)+'/'+slides.length;
  document.getElementById('pbar').style.width=(slides.length>1?cur/(slides.length-1)*100:100)+'%';
  var nb=document.getElementById('nb');if(nb)nb.textContent=(window.NOTES&&window.NOTES[cur])?window.NOTES[cur]:'（本页无批注）';
  clearInk();
}
function openLB(img){
  var page=img.closest('.slide');
  lbList=[].slice.call(page.querySelectorAll('img[data-k]')).filter(function(i){return i.getAttribute('src');});
  lbIdx=lbList.indexOf(img);if(lbIdx<0)lbIdx=0;
  showLB(true);
}
function showLB(flip){
  var im=lbList[lbIdx];if(!im)return;
  document.body.classList.add('lb-open');
  var el=document.getElementById('lb-img');
  el.style.transition='';el.style.transform='';el.style.opacity='';
  el.src=im.src;
  var nw=im.naturalWidth||600,nh=im.naturalHeight||600;
  var sc=Math.min(innerWidth*0.9/nw,innerHeight*0.82/nh,2.2);
  el.style.width=Math.round(nw*sc)+'px';
  document.getElementById('lb-cap').textContent=im.getAttribute('alt')||'';
  document.getElementById('lb-count').textContent=(lbIdx+1)+' / '+lbList.length;
  document.getElementById('lightbox').classList.add('show');
  var nav=lbList.length>1?'block':'none';
  document.getElementById('lb-prev').style.display=nav;
  document.getElementById('lb-next').style.display=nav;
  if(flip){
    var o=im.getBoundingClientRect(),r=el.getBoundingClientRect();
    if(o.width>4&&r.width>4){
      var dx=(o.left+o.width/2)-(r.left+r.width/2);
      var dy=(o.top+o.height/2)-(r.top+r.height/2);
      var k=Math.max(.1,Math.min(o.width/r.width,o.height/r.height));
      el.style.transition='none';
      el.style.transform='translate('+dx.toFixed(1)+'px,'+dy.toFixed(1)+'px) scale('+k.toFixed(3)+')';
      el.style.opacity='.35';
      void el.offsetWidth;
      el.style.transition='transform .42s cubic-bezier(.2,.85,.2,1),opacity .3s ease';
      el.style.transform='none';el.style.opacity='1';
    }
  }
}
function stepLB(d){if(!lbList.length)return;lbIdx=(lbIdx+d+lbList.length)%lbList.length;showLB(false);}
function closeLB(){document.getElementById('lightbox').classList.remove('show');document.body.classList.remove('lb-open');}
document.getElementById('lightbox').addEventListener('click',function(e){
  if(e.target.closest('.lb-btn'))return;closeLB();
});
document.getElementById('lb-prev').addEventListener('click',function(e){e.stopPropagation();stepLB(-1);});
document.getElementById('lb-next').addEventListener('click',function(e){e.stopPropagation();stepLB(1);});
function openInfo(id){
  var it=(window.INFO||{})[id];if(!it)return;
  document.getElementById('m-title').textContent=it.t||'';
  document.getElementById('m-body').textContent=it.b||'';
  document.getElementById('modal').classList.add('show');
}
function closeModal(){document.getElementById('modal').classList.remove('show');}
document.getElementById('m-close').addEventListener('click',function(e){e.stopPropagation();closeModal();});
document.getElementById('modal').addEventListener('click',function(e){if(e.target.id==='modal')closeModal();});
function toggleNotes(){
  var n=document.getElementById('notes');
  n.classList.toggle('open');
  document.getElementById('t-notes').style.background=n.classList.contains('open')?'rgba(230,180,90,.35)':'';
}
document.getElementById('t-notes').addEventListener('click',function(e){e.stopPropagation();toggleNotes();});
document.getElementById('notes-close').addEventListener('click',function(e){e.stopPropagation();document.getElementById('notes').classList.remove('open');});
var cv=document.getElementById('ink'),ctx=cv.getContext('2d'),drawing=false;
function sizeInk(){cv.width=innerWidth*devicePixelRatio;cv.height=innerHeight*devicePixelRatio;
  cv.style.width=innerWidth+'px';cv.style.height=innerHeight+'px';
  ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);}
function togglePen(){
  penOn=!penOn;cv.classList.toggle('on',penOn);
  document.getElementById('t-pen').style.background=penOn?'rgba(230,60,60,.45)':'';
  if(penOn)sizeInk();
}
function clearInk(){if(ctx)ctx.clearRect(0,0,innerWidth,innerHeight);}
document.getElementById('t-pen').addEventListener('click',function(e){e.stopPropagation();togglePen();});
document.getElementById('t-clear').addEventListener('click',function(e){e.stopPropagation();clearInk();});
cv.addEventListener('pointerdown',function(e){drawing=true;ctx.beginPath();ctx.moveTo(e.clientX,e.clientY);});
cv.addEventListener('pointermove',function(e){
  if(!drawing)return;ctx.lineWidth=5;ctx.lineCap='round';ctx.strokeStyle='#e23b3b';
  ctx.lineTo(e.clientX,e.clientY);ctx.stroke();});
cv.addEventListener('pointerup',function(){drawing=false;});
document.getElementById('t-full').addEventListener('click',function(e){
  e.stopPropagation();
  if(document.fullscreenElement)document.exitFullscreen();
  else if(document.documentElement.requestFullscreen)document.documentElement.requestFullscreen();
});
/* 卡片/图片立体倾斜（仅桌面指针） */
var fine=matchMedia('(pointer:fine)').matches;
if(fine){
  document.getElementById('deck').addEventListener('mousemove',function(e){
    if(penOn)return;
    var t=e.target.closest('.pic,.card,.mini');
    if(!t)return;
    var r=t.getBoundingClientRect();
    var dx=(e.clientX-r.left)/r.width-.5, dy=(e.clientY-r.top)/r.height-.5;
    t.style.transform='perspective(720px) rotateY('+(dx*12).toFixed(2)+'deg) rotateX('+(-dy*12).toFixed(2)+'deg) translateY(-3px)';
  });
  document.getElementById('deck').addEventListener('mouseout',function(e){
    var t=e.target.closest('.pic,.card,.mini');
    if(t&&!t.contains(e.relatedTarget))t.style.transform='';
  });
}
document.getElementById('t-prev').addEventListener('click',function(e){e.stopPropagation();go(cur-1);});
document.getElementById('t-next').addEventListener('click',function(e){e.stopPropagation();go(cur+1);});
function answer(btn){
  var q=btn.closest('.quiz'),ans=parseInt(q.getAttribute('data-ans'),10),pick=parseInt(btn.getAttribute('data-i'),10);
  var wrap=q.closest('.quiz-wrap'),exp=JSON.parse(wrap.getAttribute('data-exp')||'{}');
  var all=[].slice.call(wrap.querySelectorAll('.quiz')),idx=all.indexOf(q);
  var fb=q.querySelector('.fb');
  q.querySelectorAll('.opt').forEach(function(o){o.classList.remove('right','wrong');});
  if(pick===ans){
    btn.classList.add('right');fb.textContent='对了。'+(exp[idx]||'');
  }else{
    btn.classList.add('wrong');fb.textContent='不对，再想想。答对了才给解析。';
  }
}
"""

TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>红岩记忆 · 阅读成果汇报</title>
<style>__CSS__</style>
</head>
<body>
<div id="gate">
  <div class="gate-box">
    <div class="star">★</div>
    <h1>红岩记忆</h1>
    <p>内容已加密 · 请输入密码</p>
    <input id="pw" type="password" placeholder="请输入密码" autocomplete="off" spellcheck="false">
    <button id="unlock">解密并进入</button>
    <div class="gate-err" id="err"></div>
  </div>
</div>
<div id="deck" style="display:none"></div>
<canvas id="ink"></canvas>
<div id="lightbox">
  <img id="lb-img" alt="">
  <div id="lb-count"></div>
  <button class="lb-btn" id="lb-prev">‹</button>
  <button class="lb-btn" id="lb-next">›</button>
  <div id="lb-cap"></div>
</div>
<aside id="notes">
  <div class="nh"><span>讲 解 批 注</span><button id="notes-close">✕</button></div>
  <div class="nb" id="nb"></div>
</aside>
<div id="modal" class="modal">
  <div class="modal-box">
    <div class="mh"><div class="mt" id="m-title"></div><button class="mc" id="m-close">✕</button></div>
    <div class="mb" id="m-body"></div>
  </div>
</div>
<div id="toolbar">
  <button id="t-pen" title="标注笔（P）">✎</button>
  <button id="t-clear" title="清除标注">⌫</button>
  <button id="t-notes" title="讲解批注（N）">☰</button>
  <button id="t-full" title="全屏">⛶</button>
  <div class="nav"><button id="t-prev">‹</button><b id="counter">1/1</b><button id="t-next">›</button></div>
</div>
<div id="dots"></div>
<div id="pbar"></div>
<script>__JS__</script>
</body>
</html>
"""


def build(outdir, password="bilibili444.mc"):
    os.makedirs(outdir, exist_ok=True)
    h, notes, info = build_slides()
    imgs = {}
    for k, f in IMGS.items():
        p = os.path.join(ASSETS, "c_" + f)
        if not os.path.exists(p):
            continue
        raw = open(p, "rb").read()
        imgs[k] = "data:image/%s;base64,%s" % ("png" if f.endswith(".png") else "jpeg",
                                               base64.b64encode(raw).decode())
    payload = json.dumps({"h": h, "imgs": imgs, "notes": notes, "info": info},
                         ensure_ascii=False).encode()

    salt = secrets.token_bytes(16)
    iv = secrets.token_bytes(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                     iterations=ITER).derive(password.encode())
    ct = AESGCM(key).encrypt(iv, payload, AAD)

    js = (JS.replace("__CT__", base64.b64encode(ct).decode())
            .replace("__SALT__", base64.b64encode(salt).decode())
            .replace("__IV__", base64.b64encode(iv).decode())
            .replace("__ITER__", str(ITER))
            .replace("__AAD__", AAD.decode()))
    html = TPL.replace("__CSS__", CSS).replace("__JS__", js)

    out = os.path.join(outdir, "红岩记忆·演示.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("html bytes", len(html.encode()), "slides", h.count('<section class="slide'))
    return out


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "红岩记忆"
    pw = sys.argv[2] if len(sys.argv) > 2 else "bilibili444.mc"
    build(outdir, pw)