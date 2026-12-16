"""Build a text+image HTML version of the current PPTX.

Reads the edited .pptx (not the build script) so manual edits survive, and
re-emits every slide as absolutely positioned HTML with real, selectable text
and the original pictures extracted from the package.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from pptx import Presentation
from PIL import Image
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu

ROOT = Path(__file__).parent
PPTX = ROOT.parent / "清末變局_教學簡報" / "清末變局與社會文化的變遷_教學版.pptx"
WEBGEN = ROOT.parent / "assets" / "web_gen"

# Images that carried a textbook figure number are replaced in the web edition
# with original illustrations; they are inserted in shape order per slide.
OVERRIDES = {
    13: ["13_throne.png"],
    16: ["16_twoface.png"],
    20: ["20_dinner.png"],
    21: ["21_cinema.png"],
    22: ["22a_newspaper.png", "22b_journal.png"],
    24: ["24_women.png"],
    26: ["26_soda.png"],
    27: ["27_bund.png"],
}
_OVR_QUEUE = []

RUN_REPLACEMENTS = {
    "聯軍將領坐在皇權象徵的龍椅上（課本圖3-6-4）": "示意圖：聯軍將領坐上紫禁城龍椅",
    "1907 年報刊漫畫：口稱立憲、心懷專制（課本圖3-6-5）": "示意圖：清廷口稱立憲、心懷專制",
    "飛影閣畫報〈別饒風味〉：番菜館吃西餐（圖3-6-6）": "示意圖：清末仕女在西式餐館吃西餐",
    "電影院與咖啡館（哈爾濱，圖3-6-8）": "示意圖：清末城市的電影院與咖啡館",
    "申報（左）、萬國公報（右）　課本圖3-6-9、3-6-10": "示意圖：清末報刊（左：新聞報紙；右：介紹世界局勢的刊物）",
    "1909年〈女界之過去現在將來〉寓意畫（圖3-6-11）": "示意圖：清末婦女角色的轉變",
    "屈臣氏「荷蘭水」廣告（課本圖3-6-12）": "示意圖：通商口岸的「荷蘭水」（汽水）",
    "20世紀初期，受到西方文明影響的上海（課本第133頁）": "示意圖：20世紀初期的上海外灘",
}
ASSETS = ROOT / "assets"
OUT = ROOT / "index.html"

EMU_PER_PX = 9525
DEFAULT_INK = "183B3A"


def px(value) -> float:
    return round(float(value or 0) / EMU_PER_PX, 2)


def color_of(fmt, default=None):
    try:
        if fmt.type is not None and fmt.fore_color.type is not None:
            rgb = fmt.fore_color.rgb
            if rgb is not None:
                return str(rgb)
    except Exception:
        pass
    return default


def fill_of(shape):
    try:
        if shape.fill.type == 1:
            return color_of(shape.fill, None)
    except Exception:
        pass
    return None


def line_of(shape):
    try:
        if shape.line.fill.type == 1:
            return color_of(shape.line.fill, None), max(1.0, px(shape.line.width or 0))
    except Exception:
        pass
    return None, 0


def radius_of(shape) -> float:
    try:
        if shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and "Rounded" in shape.name:
            adj = shape.adjustments[0] if len(shape.adjustments) else 0.1
            return round(max(0.0, min(0.5, adj)) * min(px(shape.width), px(shape.height)), 1)
    except Exception:
        pass
    return 0.0


def run_html(run) -> str:
    raw = RUN_REPLACEMENTS.get(run.text, run.text)
    text = raw.replace("\x0b", "<br>").replace("\n", "<br>")
    if not text:
        return ""
    text = html.escape(text).replace("&lt;br&gt;", "<br>")
    size = run.font.size.pt if run.font.size else None
    weight = "700" if run.font.bold else "400"
    color = None
    try:
        if run.font.color and run.font.color.type is not None:
            color = str(run.font.color.rgb)
    except Exception:
        color = None
    style = [f"font-weight:{weight}"]
    if size:
        style.append(f"font-size:{round(size * 96 / 72, 2)}px")
    if color:
        style.append(f"color:#{color}")
    return f'<span style="{";".join(style)}">{text}</span>'


def para_html(para) -> str:
    from pptx.oxml.ns import qn
    from pptx.text.text import _Run
    parts = []
    for child in para._p:
        if child.tag == qn("a:br"):
            parts.append("<br>")
        elif child.tag == qn("a:r"):
            parts.append(run_html(_Run(child, para)))
    inner = "".join(parts)
    if not inner:
        return ""
    align = {PP_ALIGN.CENTER: "center", PP_ALIGN.RIGHT: "right", PP_ALIGN.JUSTIFY: "justify"}.get(
        para.alignment, "left"
    )
    ls = para.line_spacing if isinstance(para.line_spacing, float) else 1.12
    before = px(para.space_before) if para.space_before else 0
    after = px(para.space_after) if para.space_after else 0
    style = f"text-align:{align};line-height:{ls};margin:{before}px 0 {after}px 0"
    return f"<p style=\"{style}\">{inner}</p>"


def text_block(tf, w: int, h: int) -> str:
    paras = "".join(para_html(p) for p in tf.paragraphs)
    if not paras.strip():
        return ""
    anchor = {MSO_ANCHOR.MIDDLE: "center", MSO_ANCHOR.BOTTOM: "flex-end"}.get(tf.vertical_anchor, "flex-start")
    pad = [
        px(tf.margin_top),
        px(tf.margin_right),
        px(tf.margin_bottom),
        px(tf.margin_left),
    ]
    return (
        f'<div class="txt" style="display:flex;flex-direction:column;justify-content:{anchor};'
        f'padding:{pad[0]}px {pad[1]}px {pad[2]}px {pad[3]}px;width:{w}px;height:{h}px;'
        f'box-sizing:border-box;overflow:visible">{paras}</div>'
    )


def title_of(slide, n):
    """The title sits in the fixed band under the section eyebrow."""
    if n == 1:
        return "清末變局與社會文化變遷"
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        top_in = float(sh.top or 0) / 914400
        if not (0.65 <= top_in <= 1.55):
            continue
        sizes = [r.font.size.pt for p in sh.text_frame.paragraphs for r in p.runs if r.font.size]
        if sizes and max(sizes) >= 24:
            txt = sh.text_frame.text.strip()
            if txt:
                return txt
    return ""


def eyebrow_of(slide):
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        if float(sh.top or 0) / 914400 > 1.0:
            continue
        txt = sh.text_frame.text.strip()
        if txt and not re.fullmatch(r"\d{2}", txt) and "第六章" not in txt:
            return txt
    return ""


def export_picture(shape, slide_no: int, index: int) -> str:
    w, h = px(shape.width), px(shape.height)
    if _OVR_QUEUE:
        src = WEBGEN / _OVR_QUEUE.pop(0)
        name = f"s{slide_no:02d}_web{index}.png"
        Image.open(src).convert("RGB").save(ASSETS / name, "PNG")
        return (
            f'<div class="pic" style="left:{px(shape.left)}px;top:{px(shape.top)}px;'
            f'width:{w}px;height:{h}px;background-image:url(\'assets/{name}\');'
            f'background-size:cover;background-position:center;background-repeat:no-repeat"></div>'
        )
    image = shape.image
    ext = image.ext or "png"
    name = f"s{slide_no:02d}_{index}.{ext}"
    path = ASSETS / name
    path.write_bytes(image.blob)
    l, t, r, b = (shape.crop_left, shape.crop_top, shape.crop_right, shape.crop_bottom)
    if any([l, t, r, b]):
        bw = w / max(0.01, (1 - l - r))
        bh = h / max(0.01, (1 - t - b))
        pos = f"background-size:{bw:.2f}px {bh:.2f}px;background-position:{-l * bw:.2f}px {-t * bh:.2f}px"
    else:
        pos = "background-size:100% 100%"
    return (
        f'<div class="pic" style="left:{px(shape.left)}px;top:{px(shape.top)}px;'
        f'width:{w}px;height:{h}px;background-image:url(\'assets/{name}\');{pos};'
        f'background-repeat:no-repeat"></div>'
    )


def shape_html(shape, slide_no: int, index: int) -> str:
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        return export_picture(shape, slide_no, index)

    if not shape.has_text_frame or not shape.text_frame.text.strip():
        bg = fill_of(shape)
        if not bg:
            return ""
        _, lw = line_of(shape)
        border = f";border:{lw}px solid #{line_of(shape)[0]}" if line_of(shape)[0] else ""
        return (
            f'<div class="box" style="left:{px(shape.left)}px;top:{px(shape.top)}px;'
            f'width:{px(shape.width)}px;height:{px(shape.height)}px;background:#{bg};'
            f'border-radius:{radius_of(shape)}px{border}"></div>'
        )

    bg = fill_of(shape)
    radius = radius_of(shape)
    border = ""
    lc, lw = line_of(shape)
    if lc:
        border = f"border:{lw}px solid #{lc};"
    w, h = px(shape.width), px(shape.height)
    background = f"background:#{bg};" if bg else ""
    return (
        f'<div class="box" style="left:{px(shape.left)}px;top:{px(shape.top)}px;'
        f'width:{w}px;height:{h}px;{background}{border}border-radius:{radius}px">'
        f"{text_block(shape.text_frame, int(w), int(h))}</div>"
    )


def build():
    prs = Presentation(str(PPTX))
    ASSETS.mkdir(exist_ok=True)
    for old in ASSETS.glob("s*.*"):
        old.unlink()

    slides_html = []
    toc = []
    for n, slide in enumerate(prs.slides, 1):
        _OVR_QUEUE[:] = list(OVERRIDES.get(n, []))
        shapes = []
        for i, shape in enumerate(slide.shapes):
            try:
                shapes.append(shape_html(shape, n, i))
            except Exception as exc:  # keep one bad shape from killing the page
                shapes.append(f"<!-- shape {i} skipped: {exc} -->")
        title = title_of(slide, n) or f"第 {n} 頁"
        eyebrow = eyebrow_of(slide)
        toc.append({"n": n, "title": title, "eyebrow": eyebrow})
        bg = None
        try:
            if slide.background.fill.type == 1:
                bg = str(slide.background.fill.fore_color.rgb)
        except Exception:
            bg = None
        bg_style = f' style="background:#{bg}"' if bg else ""
        slides_html.append(
            f'<section class="slide{" on" if n == 1 else ""}" id="s{n}" data-title="{html.escape(title)}"{bg_style}>'
            f'<div class="stage">{"".join(shapes)}</div></section>'
        )

    # group TOC into the deck's three teaching blocks
    def chapter(n):
        if n <= 2:
            return "開場｜全章地圖"
        if n <= 18:
            return "第一節｜甲午戰爭後的變局"
        return "第二節｜城市風貌與社會文化"

    groups = []
    for item in toc:
        key = chapter(item["n"])
        if not groups or groups[-1]["name"] != key:
            groups.append({"name": key, "items": []})
        groups[-1]["items"].append(item)

    toc_html = "".join(
        f'<div class="toc-group"><div class="toc-label">{html.escape(g["name"])}</div>'
        + "".join(
            f'<button class="toc-item" data-go="{it["n"]}"><span class="toc-no">{it["n"]:02d}</span>'
            f'<span class="toc-title">{html.escape(it["title"])}</span></button>'
            for it in g["items"]
        )
        + "</div>"
        for g in groups
    )

    doc = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>清末變局與社會文化的變遷｜網頁版</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23183B3A'/%3E%3Cpath d='M9 22V10h4.2c3 0 4.6 1.3 4.6 3.6 0 1.5-.8 2.6-2.2 3.1l2.6 5.3h-2.9l-2.2-4.8h-1.6V22H9zm2.5-6.8h1.6c1.4 0 2.2-.5 2.2-1.6s-.8-1.5-2.2-1.5h-1.6v3.1z' fill='%23E9C87F'/%3E%3C/svg%3E">
<style>
  :root {{
    --ink:#183B3A; --teal:#287B78; --red:#A83F32; --gold:#A87916;
    --paper:#F7F3E9; --muted:#566763; --line:#DED6C6;
  }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; height:100%; background:var(--paper); color:var(--ink);
    font-family:"Microsoft JhengHei","PingFang TC","Noto Sans TC",Arial,sans-serif; }}
  body {{ display:flex; height:100vh; overflow:hidden; }}

  aside {{
    width:310px; flex:0 0 310px; height:100%; overflow-y:auto;
    background:#FBF7EC; border-right:1px solid var(--line); padding:22px 18px 40px;
  }}
  .brand {{ font-size:12px; letter-spacing:.14em; color:var(--teal); font-weight:700; }}
  .brand-title {{ font-size:21px; font-weight:700; line-height:1.35; margin:6px 0 4px; }}
  .brand-sub {{ font-size:12px; color:var(--muted); margin-bottom:18px; }}
  .toc-group {{ margin-bottom:14px; }}
  .toc-label {{ font-size:11px; color:var(--muted); letter-spacing:.08em; margin:12px 0 6px; }}
  .toc-item {{
    display:flex; gap:8px; width:100%; text-align:left; border:0; background:transparent;
    padding:7px 8px; border-radius:8px; cursor:pointer; color:var(--ink);
    font-family:inherit; font-size:13px; line-height:1.35;
  }}
  .toc-item:hover {{ background:#EFE9DA; }}
  .toc-item.active {{ background:#E4EDE8; }}
  .toc-no {{ color:var(--teal); font-weight:700; flex:0 0 22px; }}
  .toc-title {{ flex:1; }}

  main {{ flex:1; position:relative; display:flex; flex-direction:column; min-width:0; }}
  .topbar {{ display:flex; align-items:center; gap:12px; padding:10px 18px; border-bottom:1px solid var(--line);
    font-size:12px; color:var(--muted); }}
  .topbar b {{ color:var(--ink); font-size:13px; }}
  .spacer {{ flex:1; }}
  .btn {{ border:1px solid var(--line); background:#FFFDF8; color:var(--ink); border-radius:8px;
    padding:6px 12px; font-family:inherit; font-size:13px; cursor:pointer; }}
  .btn:hover {{ border-color:var(--teal); color:var(--teal); }}

  .viewport {{ flex:1; min-height:0; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
  #deck {{ position:relative; width:1280px; height:720px; transform-origin:center center; }}
  .slide {{ position:absolute; inset:0; width:1280px; height:720px; background:var(--paper);
    display:none; overflow:hidden; }}
  .slide.on {{ display:block; }}
  .stage {{ position:absolute; inset:0; width:1280px; height:720px; }}
  .box, .pic {{ position:absolute; }}
  .txt p {{ margin:0; }}
  .txt p + p {{ margin-top:0; }}

  .footerbar {{ display:flex; align-items:center; gap:14px; padding:10px 18px; border-top:1px solid var(--line);
    font-size:12px; color:var(--muted); }}
  .progress {{ flex:1; height:3px; background:#E8E1D2; border-radius:2px; overflow:hidden; }}
  .progress i {{ display:block; height:100%; width:0; background:var(--teal); transition:width .2s; }}

  @media (max-width:900px) {{
    aside {{ display:none; }}
  }}
  @media print {{
    html, body {{ height:auto; overflow:visible; background:#fff; }}
    aside, .topbar, .footerbar {{ display:none; }}
    main, .viewport {{ display:block; overflow:visible; }}
    #deck {{ transform:none !important; zoom:1 !important; width:auto; height:auto; }}
    .slide {{ position:relative; display:block !important; page-break-after:always;
      width:1280px; height:720px; }}
  }}
</style>
</head>
<body>
<aside>
  <div class="brand">第三篇 · 第六章</div>
  <div class="brand-title">清末變局<br>與社會文化變遷</div>
  <div class="brand-sub">28 頁 · 兩節課 · 點目錄跳頁<br>部分圖片為示意圖</div>
  {toc_html}
</aside>
<main>
  <div class="topbar">
    <b id="now-title">—</b>
    <span id="now-sec"></span>    <span class="spacer"></span>
    <button class="btn" id="prev">← 上一頁</button>
    <button class="btn" id="next">下一頁 →</button>
  </div>
  <div class="viewport"><div id="deck">{''.join(slides_html)}</div></div>
  <div class="footerbar">
    <span id="counter">1 / 23</span>
    <div class="progress"><i id="bar"></i></div>
    <span>← → 翻頁 · Home / End</span>
  </div>
</main>
<script>
  const slides = [...document.querySelectorAll('.slide')];
  const items = [...document.querySelectorAll('.toc-item')];
  const deck = document.getElementById('deck');
  let at = 1;
  const total = slides.length;

  function fit() {{
    const box = document.querySelector('.viewport');
    const s = Math.min(box.clientWidth / 1280, box.clientHeight / 720) * 0.94;
    deck.style.zoom = s;
  }}
  function show(n) {{
    at = Math.max(1, Math.min(total, n));
    slides.forEach((el, i) => el.classList.toggle('on', i === at - 1));
    items.forEach(el => el.classList.toggle('active', Number(el.dataset.go) === at));
    document.getElementById('counter').textContent = `${{at}} / ${{total}}`;
    document.getElementById('bar').style.width = `${{(at / total) * 100}}%`;
    document.getElementById('now-title').textContent = slides[at - 1].dataset.title;
    const current = document.querySelector(`.toc-item[data-go="${{at}}"]`);
    document.getElementById('now-sec').textContent =
      '· ' + (current?.closest('.toc-group')?.querySelector('.toc-label')?.textContent || '');
    current?.scrollIntoView({{block:'nearest'}});
    history.replaceState(null, '', `#${{at}}`);
  }}
  items.forEach(el => el.onclick = () => show(Number(el.dataset.go)));
  document.getElementById('prev').onclick = () => show(at - 1);
  document.getElementById('next').onclick = () => show(at + 1);
  addEventListener('keydown', e => {{
    if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{ e.preventDefault(); show(at + 1); }}
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); show(at - 1); }}
    if (e.key === 'Home') show(1);
    if (e.key === 'End') show(total);
  }});
  addEventListener('resize', fit);
  fit();
  show(Number(location.hash.slice(1)) || 1);
</script>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    (ROOT / "slides.json").write_text(
        __import__("json").dumps(toc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"wrote {OUT} ({len(slides_html)} slides)")


if __name__ == "__main__":
    build()
