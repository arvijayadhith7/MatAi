# -*- coding: utf-8 -*-
"""
motion_canvas.py — Local HTML Infographic Slide Generator
Zero API calls. Takes lesson JSON, outputs animated HTML file.
KaTeX renders math. CSS animates slides. ffmpeg (optional) converts to MP4.
"""
import os, json, html, uuid

# ── Slide type renderers ──────────────────────────────────────────────────────

def _slide_title(scene: dict, delay: float) -> str:
    c = scene.get("content", {})
    title    = html.escape(c.get("title", ""))
    subtitle = html.escape(c.get("subtitle", ""))
    bullets  = c.get("bullets", [])
    bullet_html = "".join(
        f'<div class="bullet"><span class="bullet-arrow">▶</span> {html.escape(b)}</div>'
        for b in bullets
    )
    return f"""
<div class="slide slide-title" style="animation-delay:{delay}s">
  <div class="title-content">
    <h1 class="main-title">{title}</h1>
    <p class="subtitle">{subtitle}</p>
    <div class="bullets">{bullet_html}</div>
  </div>
</div>"""


def _slide_split_cards(scene: dict, delay: float) -> str:
    c     = scene.get("content", {})
    title = html.escape(c.get("title", ""))
    left  = c.get("left", {})
    right = c.get("right", {})

    def card(data: dict, color: str, bg: str) -> str:
        icon  = data.get("icon", "")
        label = html.escape(data.get("label", ""))
        value = data.get("value", "")
        return f"""
        <div class="split-card" style="border-color:{color};background:{bg}">
          <div class="card-label" style="color:{color}">{label}</div>
          <div class="card-icon">{icon}</div>
          <div class="card-value katex-render" data-tex="{html.escape(value)}"
               style="color:{color}"></div>
        </div>"""

    left_card  = card(left,  "#1a73e8", "#EBF3FF")
    right_card = card(right, "#1e8e3e", "#E6F4EA")

    return f"""
<div class="slide slide-split" style="animation-delay:{delay}s">
  <h2 class="slide-heading">{title}</h2>
  <div class="split-row">
    {left_card}
    <div class="arrow-sep">→</div>
    {right_card}
  </div>
</div>"""


def _slide_equation_card(scene: dict, delay: float) -> str:
    c      = scene.get("content", {})
    title  = html.escape(c.get("title", ""))
    cards  = c.get("cards", [])
    eq     = c.get("equation", "")
    result = c.get("result", "")
    result_color = c.get("result_color", "#E65C00")

    card_colors = ["#1e8e3e", "#1a73e8", "#9334E6", "#B31412"]
    card_bgs    = ["#E6F4EA", "#EBF3FF", "#F3E8FF", "#FCE8E6"]

    cards_html = "".join(
        f"""<div class="eq-card" style="border-color:{card_colors[i%4]};background:{card_bgs[i%4]}">
              <div class="eq-card-label" style="color:{card_colors[i%4]}">{html.escape(cd.get('label',''))}</div>
              <div class="eq-card-value katex-render" style="color:{card_colors[i%4]}"
                   data-tex="{html.escape(cd.get('value',''))}"></div>
            </div>"""
        for i, cd in enumerate(cards)
    )

    return f"""
<div class="slide slide-equation" style="animation-delay:{delay}s">
  <h2 class="slide-heading">{title}</h2>
  <div class="eq-cards-row">{cards_html}</div>
  <div class="eq-formula-box">
    <div class="katex-render" data-tex="{html.escape(eq)}"></div>
  </div>
  <div class="eq-result-badge" style="color:{result_color};border-color:{result_color};background:{result_color}18">
    <div class="katex-render" data-tex="{html.escape(result)}"></div>
  </div>
</div>"""


def _slide_comparison_chart(scene: dict, delay: float) -> str:
    c      = scene.get("content", {})
    title  = html.escape(c.get("title", ""))
    bars   = c.get("bars", [])
    steps  = c.get("steps", [])
    answer = c.get("answer", "")

    max_val = max((b.get("value", 1) for b in bars), default=1)

    bar_colors = ["#1a73e8", "#E53935", "#FB8C00", "#1e8e3e"]
    bars_html  = "".join(
        f"""<div class="bar-row">
              <div class="bar-label" style="color:{bar_colors[i%4]}">{html.escape(b.get('label',''))}</div>
              <div class="bar-track">
                <div class="bar-fill"
                     style="width:{int(b.get('value',0)/max_val*100)}%;
                            background:{bar_colors[i%4]};
                            animation-delay:{delay + i*0.3}s"></div>
              </div>
              <div class="bar-val" style="color:{bar_colors[i%4]}">{html.escape(str(b.get('value','')))}</div>
            </div>"""
        for i, b in enumerate(bars)
    )

    steps_html = "".join(
        f'<div class="cmp-step katex-render" data-tex="{html.escape(s)}"></div>'
        for s in steps
    )

    return f"""
<div class="slide slide-comparison" style="animation-delay:{delay}s">
  <h2 class="slide-heading">{title}</h2>
  <div class="cmp-body">
    <div class="cmp-left">
      <div class="cmp-visual-label">Visual comparison</div>
      {bars_html}
    </div>
    <div class="cmp-right">
      {steps_html}
      <div class="answer-box">
        <div class="katex-render" data-tex="{html.escape(answer)}"></div>
      </div>
    </div>
  </div>
</div>"""


# ── Dispatcher ────────────────────────────────────────────────────────────────

SLIDE_RENDERERS = {
    "TitleSlide":       _slide_title,
    "SplitCards":       _slide_split_cards,
    "EquationCard":     _slide_equation_card,
    "ComparisonChart":  _slide_comparison_chart,
}


def render_infographic(scenes: list, uid: str = None) -> str:
    """
    Render a list of scene dicts into a self-contained animated HTML file.
    Returns the output file path.
    """
    uid = uid or uuid.uuid4().hex[:10]
    slides_html = []
    cumulative_delay = 0.0

    for scene in scenes:
        slide_type = scene.get("type", "TitleSlide")
        renderer   = SLIDE_RENDERERS.get(slide_type, _slide_title)
        duration   = scene.get("duration", 4)
        slides_html.append(renderer(scene, cumulative_delay))
        cumulative_delay += duration

    total_duration = cumulative_delay

    page = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>MatAI Lesson</title>
<link rel="stylesheet"
      href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
<style>
/* ── Reset & base ── */
*,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
body{{
  width:1280px;height:720px;overflow:hidden;position:relative;
  font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;
  background:#ffffff;
}}

/* ── Slide base ── */
.slide{{
  position:absolute;inset:0;
  padding:56px 72px;
  opacity:0;
  animation:slideIn 0.5s ease-out forwards;
}}
@keyframes slideIn{{
  from{{opacity:0;transform:translateY(18px)}}
  to  {{opacity:1;transform:translateY(0)}}
}}

/* ── Headings ── */
.slide-heading{{
  font-size:36px;font-weight:800;color:#0d1b2a;
  margin-bottom:32px;letter-spacing:-0.5px;
}}

/* ── TITLE SLIDE ── */
.slide-title{{background:#ffffff}}
.title-content{{
  display:flex;flex-direction:column;
  justify-content:center;height:100%;gap:16px;
}}
.main-title{{
  font-size:44px;font-weight:800;color:#0d1b2a;
  max-width:900px;line-height:1.2;
}}
.subtitle{{
  font-size:26px;font-weight:500;color:#E65C00;margin-top:8px;
}}
.bullets{{margin-top:20px;display:flex;flex-direction:column;gap:8px}}
.bullet{{font-size:20px;color:#1a73e8;display:flex;align-items:center;gap:8px}}
.bullet-arrow{{color:#1a73e8;font-size:14px}}

/* ── SPLIT CARDS ── */
.slide-split .split-row{{
  display:flex;align-items:center;gap:40px;
  justify-content:center;margin-top:20px;
}}
.split-card{{
  border:2px solid;border-radius:16px;
  padding:40px 56px;min-width:340px;
  display:flex;flex-direction:column;align-items:center;gap:16px;
  background:#fff;
}}
.card-label{{font-size:22px;font-weight:700}}
.card-icon{{font-size:48px;line-height:1}}
.card-value{{font-size:52px;font-weight:700;line-height:1}}
.arrow-sep{{font-size:36px;color:#9aa0a6;font-weight:300}}

/* ── EQUATION CARD ── */
.slide-equation .eq-cards-row{{
  display:flex;gap:20px;margin-bottom:24px;flex-wrap:wrap;
}}
.eq-card{{
  border:2px solid;border-radius:12px;padding:20px 28px;
  display:flex;flex-direction:column;align-items:center;gap:8px;min-width:160px;
}}
.eq-card-label{{font-size:16px;font-weight:600}}
.eq-card-value{{font-size:32px;font-weight:700}}
.eq-formula-box{{
  background:#f8f9fa;border:1px solid #e8eaed;border-radius:12px;
  padding:20px 32px;margin-bottom:20px;
  font-size:28px;
}}
.eq-result-badge{{
  border:2px solid;border-radius:12px;
  padding:14px 32px;font-size:36px;font-weight:700;
  display:inline-block;
}}

/* ── COMPARISON CHART ── */
.slide-comparison .cmp-body{{
  display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start;
}}
.cmp-visual-label{{
  font-size:18px;font-weight:600;color:#0d1b2a;margin-bottom:20px;
}}
.bar-row{{display:flex;align-items:center;gap:12px;margin-bottom:16px}}
.bar-label{{font-size:16px;font-weight:500;min-width:160px}}
.bar-track{{flex:1;height:18px;background:#f1f3f4;border-radius:9px;overflow:hidden}}
.bar-fill{{
  height:100%;border-radius:9px;width:0;
  animation:barGrow 0.8s ease-out forwards;
}}
@keyframes barGrow{{from{{width:0}}to{{width:var(--w,100%)}}}}
.bar-val{{font-size:16px;font-weight:600;min-width:40px;text-align:right}}
.cmp-step{{font-size:26px;margin-bottom:16px;line-height:1.5}}
.answer-box{{
  background:#E6F4EA;border:2px solid #1e8e3e;border-radius:12px;
  padding:16px 28px;margin-top:8px;
  font-size:36px;font-weight:700;color:#1e8e3e;
  display:inline-block;
}}
.cmp-right{{display:flex;flex-direction:column;gap:12px}}

/* ── KaTeX overrides ── */
.katex{{font-size:1em!important}}
</style>
</head>
<body>
{"".join(slides_html)}
<script>
// Render all KaTeX elements
document.querySelectorAll('.katex-render').forEach(el => {{
  const tex = el.dataset.tex || el.textContent.trim();
  try {{
    katex.render(tex, el, {{
      throwOnError: false,
      displayMode: el.classList.contains('cmp-step') || el.closest('.eq-formula-box') != null,
      trust: false,
    }});
  }} catch(e) {{
    el.textContent = tex;
  }}
}});

// Auto-render inline math ($...$) in arbitrary text elements (e.g. titles, labels)
try {{
  renderMathInElement(document.body, {{
    delimiters: [
      {{left: "$$", right: "$$", display: true}},
      {{left: "\\[", right: "\\]", display: true}},
      {{left: "$", right: "$", display: false}},
      {{left: "\\(", right: "\\)", display: false}}
    ],
    throwOnError: false
  }});
}} catch(e) {{}}

// Fix bar widths using CSS custom properties
document.querySelectorAll('.bar-fill').forEach(el => {{
  const w = el.style.width;
  el.style.setProperty('--w', w);
  el.style.width = '0';
}});

window.MATAI_TOTAL_DURATION = {total_duration};
window.MATAI_SLIDE_COUNT    = {len(scenes)};
</script>
</body>
</html>"""

    out_dir  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "renders")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{uid}_infographic.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return out_path
