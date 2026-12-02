from __future__ import annotations

from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).parent
template_path = ROOT / "template-source.html"
template = template_path.read_text(encoding="utf-8")

# Humanistic history lesson: the skill's Kraft Paper theme preset.
template = template.replace('lang="zh-CN"', 'lang="zh-TW"')
template = template.replace(
    "<title>[必填] 替换为 PPT 标题 · Deck Title</title>",
    "<title>讀線索，推時代｜歷史段考解析</title>",
)
template = re.sub(r'\s*<link rel="preconnect" href="https://fonts\.googleapis\.com">', "", template)
template = re.sub(r'\s*<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>', "", template)
template = re.sub(r'\s*<link href="https://fonts\.googleapis\.com/css2\?[^"]+" rel="stylesheet">', "", template)
for old, new in (
    ("--ink:#0a0a0b;", "--ink:#2a1e13;"),
    ("--ink-rgb:10,10,11;", "--ink-rgb:42,30,19;"),
    ("--paper:#f1efea;", "--paper:#eedfc7;"),
    ("--paper-rgb:241,239,234;", "--paper-rgb:238,223,199;"),
    ("--paper-tint:#e8e5de;", "--paper-tint:#e0d0b6;"),
    ("--ink-tint:#18181a;", "--ink-tint:#3a2a1d;"),
):
    template = template.replace(old, new, 1)
template = template.replace(
    '--mono:"IBM Plex Mono",ui-monospace,monospace;',
    '--mono:Consolas,"Courier New",monospace;',
).replace(
    '--serif-en:"Playfair Display","Source Serif 4",Georgia,serif;',
    '--serif-en:Georgia,"Times New Roman",serif;',
).replace(
    '--serif-body-en:"Source Serif 4",Georgia,serif;',
    '--serif-body-en:Georgia,"Times New Roman",serif;',
).replace(
    '--serif-zh:"Noto Serif SC",source-han-serif-sc,serif;',
    '--serif-zh:"Noto Serif TC","PMingLiU","Microsoft JhengHei",serif;',
).replace(
    '--sans-zh:"Noto Sans SC",source-han-sans-sc,sans-serif;',
    '--sans-zh:"Microsoft JhengHei UI","Microsoft JhengHei",sans-serif;',
)
# Keep the deck fully local and usable from file://; icons and animation are optional.
template = re.sub(
    r'<script src="https://unpkg\.com/lucide@latest/dist/umd/lucide\.min\.js"></script>\s*'
    r'<script>lucide\.createIcons\(\);</script>',
    "",
    template,
)
template = re.sub(
    r'<!-- ============ Motion One 动效引擎.*?</script>\s*</body>',
    "</body>",
    template,
    flags=re.S,
)


def e(s: str) -> str:
    return escape(s, quote=True)


def chrome(page: int, category: str = "課堂解析") -> str:
    return f"""
    <div class="chrome">
      <div class="left"><span>福科國中</span><span class="sep"></span><span>歷史課堂 · {e(category)}</span></div>
      <div class="right"><span>115 學年度</span><span>{page:02d} / 19</span></div>
    </div>"""


def foot(label: str, page: int) -> str:
    return f"""
    <div class="foot">
      <div class="title">二年級社會科第二次定期評量 · {e(label)}</div>
      <div>{page:02d} — 19</div>
    </div>"""


def slide(classes: str, page: int, inner: str, label: str, category: str = "課堂解析") -> str:
    return f"""
  <section class="slide {classes}" aria-label="{page} / 19：{e(label)}">
    {chrome(page, category)}
    {inner}
    {foot(label, page)}
  </section>"""


slides: list[str] = []

# 01 — Cover
slides.append("""
  <section class="slide hero dark" aria-label="封面：讀線索，推時代">
    <div class="chrome">
      <div class="left"><span>福科國中</span><span class="sep"></span><span>歷史課堂</span></div>
      <div class="right"><span>115 學年度</span><span>第二次定期評量</span></div>
    </div>
    <div class="frame" style="display:grid;grid-template-columns:1.1fr .9fr;align-content:center;align-items:center;gap:5vw;min-height:76vh">
      <div>
        <div class="kicker">課堂逐題解析 · HISTORY 01—16</div>
        <h1 class="h-hero" style="font-size:8.2vw;line-height:1.12">讀線索，<br>推時代</h1>
      </div>
      <div style="max-width:35vw">
        <p class="h-sub">歷史段考解析</p>
        <p class="lead" style="margin-top:3vh">從制度、人物與文化交流，找出題幹背後的歷史脈絡。</p>
        <div class="rule" style="margin:4vh 0 2vh"></div>
        <div class="meta-row"><span>二年級社會科</span><span>·</span><span>教師授課版</span></div>
      </div>
    </div>
    <div class="foot"><div class="title">臺中市立福科國中</div><div>HISTORY · 2026</div></div>
  </section>""")

# 02 — Overview and primary-source pages
slides.append(slide("light", 2, """
    <div class="frame" style="display:grid;grid-template-columns:1fr 1fr;gap:4vw;align-items:center;padding-top:2vh">
      <div>
        <div class="kicker">先看全貌 · READ THE CLUES</div>
        <h2 class="h-xl" style="font-size:5.2vw">16 題，<br>四條歷史線索</h2>
        <p class="body-zh" style="max-width:42vw;margin-top:2.5vh">解題先辨認題型，再把線索接回時代背景。這份試題主要考查制度社會、人物事件、族群政權與文化交流。</p>
        <div class="grid-2-6-6" style="margin-top:3vh;gap:1.8vw 2vh">
          <div class="rowline"><div class="k">制度</div><div class="v">宋代文武、夜市、理學</div><div class="m">01</div></div>
          <div class="rowline"><div class="k">人物</div><div class="v">李清照、利瑪竇、鄭和</div><div class="m">02</div></div>
          <div class="rowline"><div class="k">政權</div><div class="v">蒙古、元代階級、宋遼</div><div class="m">03</div></div>
          <div class="rowline"><div class="k">交流</div><div class="v">伊斯蘭、唐蕃往來</div><div class="m">04</div></div>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:1.5vw;align-items:center">
        <figure class="frame-img fit-contain" style="height:45vh"><img src="images/history-page-01.png" alt="歷史試題原卷第一頁，題目一至十"></figure>
        <figure class="frame-img fit-contain" style="height:45vh"><img src="images/history-page-02.png" alt="歷史試題原卷第二頁，題目十一至十六"></figure>
      </div>
    </div>""", "16 題，四條歷史線索", "試題全貌"))

questions = [
    dict(title="宋代為何「好男不當兵」？", ans="C", clue="文人政治", body="宋代推行重文抑武，文官地位較高，武將受文官節制。民間俗語反映從軍地位不高，與宋代文人政治的社會觀感相符。", take="文官居上，武將受制", topic="制度與社會"),
    dict(title="鐘錶祖師如何促進中西交流？", ans="B", clue="利瑪竇・穿儒服傳教", body="明末耶穌會傳教士利瑪竇學習中文、穿儒服，與士人交往並介紹歐洲鐘錶等西方知識。《坤輿萬國全圖》也與利瑪竇相關。", take="利瑪竇以中國文化接近士人", topic="人物與交流"),
    dict(title="中西文化交流為何受阻？", ans="B", clue="康熙禮儀之爭 → 雍正禁教", body="康熙年間，中國禮儀之爭先使清廷與天主教會衝突升高；其後，部分傳教士介入宮廷政爭，關係進一步惡化。到雍正年間，清廷才下令禁教，中西文化交流因此受阻。", take="先禮儀之爭與政爭，後雍正禁教", topic="人物與交流"),
    dict(title="伊斯蘭文化交流留下什麼？", ans="B", clue="元代・回回藥方", body="元代穆斯林（回回）活動頻繁，醫藥知識交流留下「回回藥方」等記錄。清靜寺在泉州、懷聖寺在廣州；怛羅斯之役後西傳的著名技術是造紙術。", take="回回知識隨交流傳入", topic="文化與交流"),
    dict(title="李清照因何國破家散？", ans="B", clue="聯金滅遼 → 靖康之變", body="北宋末年宋廷與金結盟攻遼，之後金軍南下，發生靖康之變，北宋滅亡，李清照隨後南渡。", take="聯金攻遼，埋下北宋亡國伏筆", topic="人物與事件"),
    dict(title="宋代夜市繁盛的關鍵是？", ans="C", clue="坊市限制逐漸鬆弛", body="宋代城市商業發達，坊市界線與營業時間限制逐漸鬆弛，夜市、早市盛行。南宋臨安仍有繁盛夜市，並未消失。", take="坊市限制鬆，夜市自然旺", topic="制度與社會"),
    dict(title="西塔拉不可能經歷哪件事？", ans="D", clue="先排年代，再判先後", body="西塔拉在忽必烈建立元朝以前已遇害。蒙古滅南宋發生於 1279 年，因此是她不可能經歷的事件。", take="辨認年代先後", topic="族群與政權"),
    dict(title="若活到元朝，西塔拉屬哪一階級？", ans="B", clue="阿拉伯、波斯人士", body="元代將人民大致分為蒙古人、色目人、漢人、南人四等。來自阿拉伯、波斯一帶者通常被歸入色目人。", take="阿拉伯、波斯多歸色目", topic="族群與政權"),
    dict(title="哪一項是理學的正確描述？", ans="A", clue="儒學吸收佛、道思想", body="宋代儒者吸收佛、道思想，重新詮釋儒家經典，形成理學。朱熹是南宋人，集理學大成；他為四書作注，不是四書的作者。", take="儒學吸收佛、道思想", topic="思想與文化"),
    dict(title="吐蕃「赭面」習俗如何傳入唐人生活？", ans="D", clue="唐蕃聯姻", body="唐朝曾以文成公主、金城公主與吐蕃聯姻，促進政治與文化交流。習俗傳播可反映長期交往的影響。", take="和親帶動文化往來", topic="文化與交流"),
    dict(title="鄭和下西洋帶來何種影響？", ans="D", clue="朝貢體制下的貿易", body="鄭和船隊航行於南海、印度洋，最遠到達非洲東岸，並未抵達美洲。明朝以朝貢與冊封制度，與各國進行貿易。", take="朝貢名義下的遠洋貿易", topic="人物與交流"),
    dict(title="哪一組曾建立相對對等關係？", ans="C", clue="北宋與遼", body="北宋與遼簽訂澶淵之盟，約定兄弟之國，呈現相對對等的外交關係。", take="澶淵之盟，宋遼相對平等", topic="族群與政權"),
    dict(title="地瓜、馬鈴薯、玉米原產哪一洲？", ans="B", clue="三種作物的共同原生地", body="題圖提到地瓜、旋風薯條（馬鈴薯）及玉米。三種作物均原產於美洲，因此應回答「美洲」。", take="三種作物都來自美洲", topic="飲食與交流"),
    dict(title="蒙古與清朝的正確敘述？", ans="A", clue="蒙古帝國版圖", body="題目中的「□□」指元朝前身的蒙古政權，「☆☆」指清朝。蒙古帝國勢力橫跨歐亞；康、雍、乾盛世則屬清朝。", take="蒙古勢力曾席捲歐亞", topic="族群與政權"),
    dict(title="元代阿拉伯商人可能經歷什麼？", ans="C", clue="泉州・色目人", body="元代泉州是重要貿易港，朝廷重用色目人，部分人擔任財政及行政職務，因此可能受聘處理財政。", take="色目人可參與政務", topic="族群與政權"),
    dict(title="明末官員日記可能記下什麼？", ans="D", clue="商品經濟・海外貿易", body="明末商品經濟與海外貿易發展，絲綢、瓷器外銷興盛，商業家族可能獲利。明代寶鈔後期信用低落，白銀與銅錢仍廣泛使用。", take="外銷商品帶動商業獲利", topic="經濟與社會"),
]

theme_cycle = [
    "dark", "light", "dark", "light", "hero light", "dark", "light", "dark",
    "light", "hero dark", "light", "dark", "light", "dark", "light", "hero light",
]

for i, q in enumerate(questions, start=1):
    page = i + 2
    theme = theme_cycle[i - 1]
    title = e(q["title"])
    body = e(q["body"])
    takeaway = e(q["take"])
    clue = e(q["clue"])
    answer = e(q["ans"])
    topic = e(q["topic"])

    # Rotate four structures for visual rhythm while keeping the answer readable.
    mode = i % 4
    if i == 13:
        content = f"""
      <div class="frame grid-2-7-5" style="padding-top:4vh;align-items:center">
        <div>
          <div class="kicker">題目 13 · 圖像線索</div>
          <h2 class="h-xl" style="font-size:4vw">{title}</h2>
          <p class="body-zh" style="margin-top:2.5vh">{body}</p>
          <div class="callout" style="margin-top:3vh"><span class="q-big">答案 {answer} · 美洲</span></div>
        </div>
        <figure class="frame-img fit-contain" style="height:49vh">
          <img src="images/13-food-panel.png" alt="原卷題圖：夜市食物及地瓜、馬鈴薯、玉米原生地判讀">
          <figcaption class="img-cap">原卷情境圖 · 美洲作物判讀</figcaption>
        </figure>
      </div>"""
    elif i == 3:
        steps = [
            ("康熙年間", "中國禮儀之爭", "清廷與天主教會衝突升高"),
            ("其後", "傳教士介入政爭", "宮廷關係進一步惡化"),
            ("雍正年間", "清廷下令禁教", "中西文化交流受阻"),
        ]
        cells = "".join(
            f'<div class="step"><div class="step-nb">{e(period)}</div>'
            f'<div class="step-title">{e(event)}</div><div class="step-desc">{e(effect)}</div></div>'
            for period, event, effect in steps
        )
        content = f"""
      <div class="frame" style="padding-top:3vh">
        <div class="kicker">題目 03 · 時序辨析</div>
        <h2 class="h-xl" style="font-size:4.5vw">{title}</h2>
        <div class="pipeline" data-cols="3" style="margin-top:7vh;gap:3vw">{cells}</div>
        <div class="callout" style="margin-top:6vh"><span class="q-big">答案 {answer} · {takeaway}</span></div>
      </div>"""
    elif i == 5 or i == 7:
        if i == 5:
            steps = [("01","聯金攻遼"),("02","金軍南下"),("03","靖康之變"),("04","李清照南渡")]
            note = "把人物命運放回事件順序，就能判斷國破家散的歷史背景。"
        else:
            steps = [("01","蒙古西征"),("02","忽必烈建元"),("03","1279 滅南宋")]
            note = "西塔拉在忽必烈建元前已遇害，故不可能經歷蒙古滅南宋。"
        cells = "".join(
            f'<div class="step"><div class="step-nb">{n}</div><div class="step-title">{e(t)}</div></div>'
            for n, t in steps
        )
        content = f"""
      <div class="frame" style="padding-top:3vh">
        <div class="kicker">題目 {i:02d} · 時序推理</div>
        <h2 class="h-xl" style="font-size:4.5vw">{title}</h2>
        <div class="pipeline" data-cols="{len(steps)}" style="margin-top:6vh;gap:2vw">{cells}</div>
        <div class="split" style="margin-top:5vh;align-items:center">
          <p class="lead" style="max-width:58vw">{e(note)}</p>
          <div class="callout" style="min-width:18vw"><span class="q-big">答案 {answer}</span><span class="cite">{takeaway}</span></div>
        </div>
      </div>"""
    elif mode == 0:
        content = f"""
      <div class="frame grid-2-7-5" style="padding-top:4vh;align-items:center">
        <div class="center" style="text-align:center;border-right:1px solid currentColor;padding-right:3vw">
          <div class="kicker">題目 {i:02d} · {topic}</div>
          <div class="big-num">{answer}</div>
          <div class="h3-zh" style="margin-top:2vh">正確選項</div>
        </div>
        <div>
          <div class="kicker">線索｜{clue}</div>
          <h2 class="h-xl" style="font-size:4.1vw">{title}</h2>
          <p class="body-zh" style="margin-top:2.6vh">{body}</p>
          <div class="callout" style="margin-top:2.6vh"><span class="q-big">{takeaway}</span></div>
        </div>
      </div>"""
    elif mode == 1:
        content = f"""
      <div class="frame" style="padding-top:3vh">
        <div class="kicker">題目 {i:02d} · {topic}</div>
        <h2 class="h-xl" style="font-size:4.2vw;max-width:82vw">{title}</h2>
        <div class="grid-3" style="margin-top:5vh;align-items:start">
          <div class="pillar"><div class="ic">01</div><div class="t">抓線索</div><div class="d">{clue}</div></div>
          <div class="pillar"><div class="ic">02</div><div class="t">連脈絡</div><div class="d">{body}</div></div>
          <div class="pillar"><div class="ic">03</div><div class="t">選答案</div><div class="d">正解 <strong style="font-size:3vw">{answer}</strong><br>{takeaway}</div></div>
        </div>
      </div>"""
    elif mode == 2:
        content = f"""
      <div class="frame grid-2-6-6" style="padding-top:4vh;align-items:center">
        <div>
          <div class="kicker">題目 {i:02d} · {topic}</div>
          <h2 class="h-xl" style="font-size:4.2vw">{title}</h2>
          <p class="lead" style="margin-top:3vh">{clue}</p>
        </div>
        <div style="border-left:1px solid currentColor;padding-left:4vw">
          <div class="mid-num" style="font-size:7vw">答案 {answer}</div>
          <p class="body-zh" style="margin-top:2.7vh">{body}</p>
          <div class="meta-row" style="margin-top:3vh"><span>記憶點</span><span>·</span><span>{takeaway}</span></div>
        </div>
      </div>"""
    else:
        content = f"""
      <div class="frame" style="padding-top:3vh;display:grid;grid-template-columns:.78fr 1.22fr;gap:5vw;align-items:center">
        <div>
          <div class="kicker">HISTORY · {i:02d}</div>
          <div class="h2-zh" style="margin-bottom:2vh">{topic}</div>
          <div class="big-num" style="font-size:10vw">{answer}</div>
          <div class="tag" style="margin-top:2vh">正解</div>
        </div>
        <div>
          <h2 class="h-xl" style="font-size:4.2vw">{title}</h2>
          <div class="rowline" style="margin-top:2.5vh"><div class="k">線索</div><div class="v">{clue}</div><div class="m">CLUE</div></div>
          <p class="body-zh" style="margin-top:2.5vh">{body}</p>
          <div class="callout" style="margin-top:2.5vh"><span class="q-big">{takeaway}</span></div>
        </div>
      </div>"""
    slides.append(slide(theme, page, content, q["title"], f"歷史第 {i} 題"))

# 19 — full-subject answer key, intentionally no non-history explanations.
history = "C B B B B C D B A D D C B A C D".split()
civics = "B A B A D B A B D D D B D C D C D".split()
geography = "C A A B D C D B B A A B D C D B C".split()


def answer_rows(start: int, vals: list[str]) -> str:
    rows = []
    for offset in range(0, len(vals), 5):
        group = vals[offset:offset + 5]
        first = start + offset
        items = "".join(
            f'<span style="white-space:nowrap"><b style="font-size:.82em;opacity:.72">{first+j:02d}</b>'
            f' <strong>{v}</strong></span>'
            for j, v in enumerate(group)
        )
        rows.append(
            f'<div style="display:flex;gap:2.1vw;align-items:center;min-height:3.5vh;'
            f'font-family:var(--serif-en);font-size:1.45vw">{items}</div>'
        )
    return "".join(rows)

answers_html = f"""
  <section class="slide dark" aria-label="全科答案表">
    {chrome(19, "答案速查")}
    <div class="frame" style="padding-top:2vh;display:flex;flex-direction:column;justify-content:center">
      <div class="kicker">答案速查 · 原卷答案卷整理</div>
      <h2 class="h-xl" style="font-size:5vw">全科答案</h2>
      <div style="display:grid;grid-template-columns:1fr;gap:1.5vh;margin-top:2vh">
        <section><div class="kicker">歷史</div>{answer_rows(1, history)}</section>
        <section><div class="kicker">公民</div>{answer_rows(17, civics)}</section>
        <section><div class="kicker">地理</div>{answer_rows(34, geography)}</section>
      </div>
      <p class="meta" style="margin-top:2vh">本簡報僅解析歷史 1–16 題；公民、地理只列答案。</p>
    </div>
    {foot("全科答案 · 公民地理不解析", 19)}
  </section>"""
slides.append(answers_html)

html = template.replace("<!-- SLIDES_HERE -->", "\n".join(slides))
if "[必填]" in html or "SLIDES_HERE" in html:
    raise SystemExit("Template placeholder was not replaced.")
if "--ink:#2a1e13;" not in html or "--paper:#eedfc7;" not in html:
    raise SystemExit("The Kraft Paper theme preset was not applied.")
if re.search(r'https?://(?:fonts\.googleapis|unpkg\.com|cdn\.jsdelivr)', html):
    raise SystemExit("External runtime dependency remains in generated HTML.")
out = ROOT / "index.html"
out.write_text(html, encoding="utf-8")
print(f"Wrote {out} with {len(slides)} slides.")
