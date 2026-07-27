# -*- coding: utf-8 -*-
"""
html_video.py — Local HTML/CSS animated video generation
NO LLM calls. NO subprocess. Pure Python string templating + CSS animations.
Takes animation_plan (from local_logic.plan_animation) and renders an HTML page
with CSS keyframe animations timed to match scene durations.

Can optionally be converted to MP4 via a headless browser capture (Playwright)
entirely locally — no API calls.
"""
import os, json, html


def render_html_video(animation_plan: list, problem: str, final_answer: str, uid: str) -> str:
    cumulative_delay = 0
    total_duration = sum(s.get("duration", 4) for s in animation_plan)
    
    tank_keyframes = []
    tank_label_keyframes = []
    bucket_animations = ""
    water_animations = ""
    universal_animations = ""
    bar_html = ""
    bar_keyframes = []
    
    current_tank_fill = 0
    current_tank_label = ""
    
    # We will build the component divs here
    bucket_html = ""
    water_flow_html = ""
    universal_html = ""
    answer_card_html = ""
    
    for i, scene in enumerate(animation_plan):
        dur = scene.get("duration", 4)
        comp = scene.get("component")
        content = scene.get("props", scene.get("content", {}))
        
        start_pct = (cumulative_delay / total_duration) * 100
        end_pct = ((cumulative_delay + dur) / total_duration) * 100
        
        if comp == "Tank":
            new_fill = content.get("fill", 100)
            new_label = str(content.get("label", ""))
            
            # Hold previous state until start
            if tank_keyframes:
                tank_keyframes.append(f"{start_pct:.2f}% {{ height: {current_tank_fill}%; }}")
            else:
                tank_keyframes.append(f"0% {{ height: 0%; }}")
                
            if tank_label_keyframes:
                tank_label_keyframes.append(f"{start_pct:.2f}% {{ content: '{current_tank_label}'; }}")
            else:
                tank_label_keyframes.append(f"0% {{ content: ''; }}")
                
            # Transition to new state at end
            tank_keyframes.append(f"{end_pct:.2f}% {{ height: {new_fill}%; }}")
            tank_label_keyframes.append(f"{(start_pct + 0.1):.2f}% {{ content: '{new_label}'; }}")
            tank_label_keyframes.append(f"{end_pct:.2f}% {{ content: '{new_label}'; }}")
            
            current_tank_fill = new_fill
            current_tank_label = new_label

        elif comp == "Bucket":
            # Bucket appears, slides, and disappears
            bucket_id = f"bucket_{i}"
            b_fill = content.get("fill", 100)
            b_label = str(content.get("label", ""))
            bucket_html += f'''
            <div id="{bucket_id}" class="bucket-container" style="animation: slideBucket_{i} {total_duration}s linear forwards;">
                <div class="bucket-fill" style="height: {b_fill}%;"></div>
                <div class="bucket-label">{html.escape(b_label)}</div>
            </div>
            '''
            bucket_animations += f'''
            @keyframes slideBucket_{i} {{
                0% {{ transform: translate(0, 0); opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ transform: translate(0, 0); opacity: 0; }}
                {start_pct:.2f}% {{ transform: translate(0, 0); opacity: 1; }}
                {end_pct:.2f}% {{ transform: translate(300px, 0); opacity: 0; }}
                100% {{ transform: translate(300px, 0); opacity: 0; }}
            }}
            '''
            
        elif comp == "WaterFlow":
            flow_id = f"flow_{i}"
            water_flow_html += f'''<div id="{flow_id}" class="water-flow" style="animation: dropWater_{i} {total_duration}s linear forwards;"></div>'''
            water_animations += f'''
            @keyframes dropWater_{i} {{
                0% {{ opacity: 0; transform: translateY(0); }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; transform: translateY(0); }}
                {start_pct:.2f}% {{ opacity: 1; transform: translateY(0); }}
                {end_pct:.2f}% {{ opacity: 0; transform: translateY(400px); }}
                100% {{ opacity: 0; transform: translateY(400px); }}
            }}
            '''
            
        elif comp == "BarChart":
            bars = content.get("bars", [])
            b_html = ""
            for b_idx, b in enumerate(bars):
                lbl = html.escape(str(b.get("label", "")))
                val = b.get("value", 0)
                pct = b.get("percentage", val)
                b_html += f'''
                <div class="bar-row">
                    <div class="bar-label">{lbl}</div>
                    <div class="bar-track"><div class="bar-fill" style="animation: barFill_{i}_{b_idx} {total_duration}s linear forwards;"></div></div>
                    <div class="bar-value" style="animation: barVal_{i}_{b_idx} {total_duration}s linear forwards;"></div>
                </div>
                '''
                bar_keyframes.append(f'''
                @keyframes barFill_{i}_{b_idx} {{
                    0% {{ width: 0%; }}
                    {start_pct - 0.1:.2f}% {{ width: 0%; }}
                    {end_pct:.2f}% {{ width: {pct}%; }}
                    100% {{ width: {pct}%; }}
                }}
                @keyframes barVal_{i}_{b_idx} {{
                    0% {{ content: ''; }}
                    {start_pct - 0.1:.2f}% {{ content: ''; }}
                    {end_pct:.2f}% {{ content: '{val}'; }}
                    100% {{ content: '{val}'; }}
                }}
                ''')
            bar_html = f'<div class="barchart-container">{b_html}</div>'

        elif comp == "IconMover":
            comp_id = f"iconmover_{i}"
            icon = html.escape(str(content.get("icon", "🚗")))
            label = html.escape(str(content.get("label", "")))
            universal_html += f'''
            <div id="{comp_id}" class="icon-mover-container" style="animation: fade_{comp_id} {total_duration}s linear forwards;">
                <div class="icon-mover-track"></div>
                <div class="icon-mover-car" style="animation: move_{comp_id} {total_duration}s linear forwards;">
                    <span style="font-size: 80px;">{icon}</span>
                    <div style="font-size: 24px; color: #A89BFF; font-weight: bold; margin-top: 10px;">{label}</div>
                </div>
            </div>
            '''
            universal_animations += f'''
            @keyframes fade_{comp_id} {{
                0% {{ opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; }}
                {start_pct:.2f}% {{ opacity: 1; }}
                {end_pct - 0.1:.2f}% {{ opacity: 1; }}
                {end_pct:.2f}% {{ opacity: 0; }}
                100% {{ opacity: 0; }}
            }}
            @keyframes move_{comp_id} {{
                0% {{ transform: translateX(-400px); }}
                {start_pct - 0.1:.2f}% {{ transform: translateX(-400px); }}
                {end_pct:.2f}% {{ transform: translateX(600px); }}
                100% {{ transform: translateX(600px); }}
            }}
            '''
            
        elif comp == "IconGroup":
            comp_id = f"icongroup_{i}"
            icon = html.escape(str(content.get("icon", "🍎")))
            count = int(content.get("count", 5))
            label = html.escape(str(content.get("label", "")))
            
            grid_items = "".join([f'<div class="icon-grid-item" style="animation: popIn 0.3s ease-out forwards; animation-delay: {j*0.1}s; opacity: 0;">{icon}</div>' for j in range(count)])
            
            universal_html += f'''
            <div id="{comp_id}" class="icon-group-container" style="animation: fade_{comp_id} {total_duration}s linear forwards;">
                <div class="scene-title" style="margin-bottom: 20px;">{label}</div>
                <div class="icon-grid">{grid_items}</div>
            </div>
            '''
            universal_animations += f'''
            @keyframes fade_{comp_id} {{
                0% {{ opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; }}
                {start_pct:.2f}% {{ opacity: 1; }}
                {end_pct - 0.1:.2f}% {{ opacity: 1; }}
                {end_pct:.2f}% {{ opacity: 0; }}
                100% {{ opacity: 0; }}
            }}
            '''
            
        elif comp == "NumberLine":
            comp_id = f"numberline_{i}"
            vmin = float(content.get("min", 0))
            vmax = float(content.get("max", 10))
            val = float(content.get("value", 5))
            
            pct_val = max(0, min(100, ((val - vmin) / (vmax - vmin)) * 100)) if vmax > vmin else 50
            
            universal_html += f'''
            <div id="{comp_id}" class="numberline-container" style="animation: fade_{comp_id} {total_duration}s linear forwards;">
                <div class="nl-line"></div>
                <div class="nl-tick" style="left: 0%;"><div class="nl-label">{vmin}</div></div>
                <div class="nl-tick" style="left: 100%;"><div class="nl-label">{vmax}</div></div>
                <div class="nl-marker" style="left: {pct_val}%;">
                    <div class="nl-marker-value">{val}</div>
                </div>
            </div>
            '''
            universal_animations += f'''
            @keyframes fade_{comp_id} {{
                0% {{ opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; }}
                {start_pct:.2f}% {{ opacity: 1; }}
                {end_pct - 0.1:.2f}% {{ opacity: 1; }}
                {end_pct:.2f}% {{ opacity: 0; }}
                100% {{ opacity: 0; }}
            }}
            '''

        elif comp == "FractionBar":
            comp_id = f"fractionbar_{i}"
            num = int(content.get("numerator", 3))
            den = int(content.get("denominator", 4))
            
            blocks = ""
            for j in range(den):
                bg = "#43D98F" if j < num else "rgba(255,255,255,0.1)"
                blocks += f'<div class="fb-block" style="background: {bg};"></div>'
                
            universal_html += f'''
            <div id="{comp_id}" class="fractionbar-container" style="animation: fade_{comp_id} {total_duration}s linear forwards;">
                <div class="fb-wrapper">{blocks}</div>
                <div class="scene-title" style="margin-top: 20px;">{num} / {den}</div>
            </div>
            '''
            universal_animations += f'''
            @keyframes fade_{comp_id} {{
                0% {{ opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; }}
                {start_pct:.2f}% {{ opacity: 1; }}
                {end_pct - 0.1:.2f}% {{ opacity: 1; }}
                {end_pct:.2f}% {{ opacity: 0; }}
                100% {{ opacity: 0; }}
            }}
            '''
            
        elif comp == "TextStep":
            comp_id = f"textstep_{i}"
            text = str(content.get("text", content.get("explanation", content.get("label", ""))))
            math_text = _clean_math(str(content.get("math", content.get("equation", ""))))
            
            if not text and not math_text:
                text = " ".join(str(v) for v in content.values())
                
            text = html.escape(text)
            math_text = html.escape(math_text)
            
            math_html = f'<div class="scene-math katex-render" data-tex="{math_text}"></div>' if math_text else ''
            
            universal_html += f'''
            <div id="{comp_id}" class="textstep-container" style="animation: fade_{comp_id} {total_duration}s linear forwards;">
                <div class="scene-title" style="margin-bottom: 20px; font-size: 32px; color: #FFF;">{text}</div>
                {math_html}
            </div>
            '''
            universal_animations += f'''
            @keyframes fade_{comp_id} {{
                0% {{ opacity: 0; }}
                {start_pct - 0.1:.2f}% {{ opacity: 0; }}
                {start_pct:.2f}% {{ opacity: 1; }}
                {end_pct - 0.1:.2f}% {{ opacity: 1; }}
                {end_pct:.2f}% {{ opacity: 0; }}
                100% {{ opacity: 0; }}
            }}
            '''
            
        elif comp == "AnswerCard":
            answer_val = final_answer if final_answer else content.get('answer', '')
            answer_val = _clean_math(str(answer_val))
            answer_card_html += f'''
            <div class="final-box answer-card" style="animation: popIn 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards; animation-delay: {cumulative_delay}s;">
                <div style="font-size: 18px; color: #8B92B3; margin-bottom: 10px;">Final Answer</div>
                <div style="display: flex; align-items: center; gap: 20px; flex-wrap: wrap; justify-content: center;">
                    <div class="checkmark">✓</div>
                    <div class="scene-math katex-render" data-tex="{html.escape(answer_val)}" style="font-size: 48px; font-weight: bold; color: #FFF; text-align: center;"></div>
                </div>
            </div>
            '''
            
        cumulative_delay += dur

    # Finalize Tank keyframes
    if tank_keyframes:
        master_tank_css = f'''
        @keyframes masterTank {{
            {' '.join(tank_keyframes)}
        }}
        @keyframes masterTankLabel {{
            {' '.join(tank_label_keyframes)}
        }}
        '''
        tank_dom = '''
        <div class="tank-container">
            <div class="tank-fill"></div>
            <div class="tank-label"></div>
        </div>
        '''
    else:
        master_tank_css = ""
        tank_dom = ""

    html_doc = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>MatAI Lesson</title>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/contrib/auto-render.min.js"></script>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    width: 1280px; height: 720px; background: #0B0D14; color: #E8EAF6;
    font-family: -apple-system, sans-serif; overflow: hidden; position: relative;
  }}
  .stage {{
    position: absolute; inset: 0;
  }}
  .scene-title {{ font-size: 28px; font-weight: 600; color: #A89BFF; }}
  .scene-math {{ font-size: 36px; }}
  .final-box {{
    border: 3px solid #43D98F; border-radius: 16px; padding: 32px 48px;
    background: rgba(67,217,143,0.08);
  }}
  .checkmark {{ font-size: 64px; color: #43D98F; }}
  
  .tank-container {{ position: absolute; left: 100px; top: 150px; width: 300px; height: 400px; border: 8px solid #8B92B3; border-top: none; border-radius: 0 0 20px 20px; overflow: hidden; }}
  .tank-fill {{ position: absolute; bottom: 0; left: 0; right: 0; background: #FFF; animation: masterTank {total_duration}s linear forwards; }}
  .tank-label {{ position: absolute; width: 100%; text-align: center; top: 50%; transform: translateY(-50%); color: #0B0D14; font-weight: bold; font-size: 24px; z-index: 2; }}
  .tank-label::after {{ animation: masterTankLabel {total_duration}s linear forwards; }}
  
  .bucket-container {{ position: absolute; left: 450px; top: 400px; width: 150px; height: 150px; border: 6px solid #8B92B3; border-top: none; opacity: 0; }}
  .bucket-fill {{ position: absolute; bottom: 0; left: 0; right: 0; background: #FFF; }}
  .bucket-label {{ position: absolute; width: 100%; text-align: center; top: 50%; transform: translateY(-50%); color: #0B0D14; font-weight: bold; }}
  
  .water-flow {{ position: absolute; left: 230px; top: -200px; width: 40px; height: 200px; background: #43D98F; border-radius: 20px; opacity: 0; }}
  
  .barchart-container {{ position: absolute; left: 450px; top: 150px; display: flex; flex-direction: column; gap: 20px; width: 700px; }}
  .bar-row {{ display: flex; align-items: center; gap: 20px; }}
  .bar-label {{ width: 150px; font-size: 24px; text-align: right; }}
  .bar-track {{ flex: 1; height: 40px; background: rgba(255,255,255,0.1); border-radius: 20px; overflow: hidden; }}
  .bar-fill {{ height: 100%; background: #43D98F; }}
  .bar-value {{ width: 100px; font-size: 24px; font-weight: bold; }}
  .bar-value::after {{ content: ''; }}

  .icon-mover-container {{ position: absolute; left: 140px; top: 200px; width: 1000px; height: 300px; opacity: 0; }}
  .icon-mover-track {{ position: absolute; bottom: 50px; width: 100%; height: 8px; background: #8B92B3; border-radius: 4px; }}
  .icon-mover-car {{ position: absolute; bottom: 58px; left: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
  
  .icon-group-container {{ position: absolute; left: 450px; top: 150px; width: 700px; opacity: 0; display: flex; flex-direction: column; align-items: center; }}
  .icon-grid {{ display: flex; flex-wrap: wrap; gap: 20px; justify-content: center; }}
  .icon-grid-item {{ font-size: 80px; }}

  .numberline-container {{ position: absolute; left: 240px; top: 300px; width: 800px; height: 100px; opacity: 0; }}
  .nl-line {{ position: absolute; top: 50px; left: 0; right: 0; height: 6px; background: #8B92B3; border-radius: 3px; }}
  .nl-tick {{ position: absolute; top: 35px; width: 4px; height: 36px; background: #8B92B3; margin-left: -2px; }}
  .nl-label {{ position: absolute; top: 45px; left: -20px; width: 40px; text-align: center; font-size: 24px; font-weight: bold; color: #8B92B3; }}
  .nl-marker {{ position: absolute; top: 20px; width: 6px; height: 66px; background: #43D98F; margin-left: -3px; z-index: 2; box-shadow: 0 0 10px #43D98F; }}
  .nl-marker-value {{ position: absolute; top: -35px; left: -30px; width: 60px; text-align: center; font-size: 28px; font-weight: bold; color: #43D98F; }}

  .fractionbar-container {{ position: absolute; left: 340px; top: 300px; width: 600px; opacity: 0; display: flex; flex-direction: column; align-items: center; }}
  .fb-wrapper {{ display: flex; width: 100%; height: 80px; border: 6px solid #8B92B3; border-radius: 12px; overflow: hidden; }}
  .fb-block {{ flex: 1; border-right: 4px solid #8B92B3; }}
  .fb-block:last-child {{ border-right: none; }}

  .textstep-container {{ position: absolute; left: 140px; top: 250px; width: 1000px; opacity: 0; display: flex; flex-direction: column; align-items: center; text-align: center; }}

  @keyframes popIn {{ from {{ opacity: 0; transform: scale(0.5); }} to {{ opacity: 1; transform: scale(1); }} }}

  .answer-card {{ position: absolute; left: 0; right: 0; margin: 0 auto; top: 320px; opacity: 0; width: max-content; max-width: 1100px; display: flex; flex-direction: column; align-items: center; text-align: center; }}

  {master_tank_css}
  {bucket_animations}
  {water_animations}
  {universal_animations}
  {' '.join(bar_keyframes)}
  
</style>
</head>
<body>
<div class="stage">
  {tank_dom}
  {bucket_html}
  {water_flow_html}
  {universal_html}
  {bar_html}
  {answer_card_html}
</div>
<script>
  document.querySelectorAll('.katex-render').forEach(el => {{
    try {{ katex.render(el.dataset.tex, el, {{throwOnError:false, displayMode: true}}); }} catch(e) {{}}
  }});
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
  // Signal total duration for capture tooling
  window.MATAI_TOTAL_DURATION = {total_duration};
</script>
</body>
</html>"""

    out_dir = os.path.join("static", "renders")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{uid}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)

    return out_path

def _clean_math(s: str) -> str:
    s = s.strip()
    # Remove surrounding quotes that the LLM might accidentally add
    if s.startswith("'") and s.endswith("'"):
        s = s[1:-1].strip()
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1].strip()
    if s.startswith("\\[") and s.endswith("\\]"):
        s = s[2:-2].strip()
    if s.startswith("$") and s.endswith("$"):
        s = s.strip("$").strip()
        
    # Heuristic for plain text answers to render with spaces in KaTeX
    if '\\' not in s and '^' not in s and '_' not in s and ' ' in s:
        lines = s.split('\n')
        s = ' \\\\ '.join([f"\\text{{{line}}}" for line in lines])
    else:
        s = s.replace('\n', ' \\\\ ')
        
    return s



def html_to_mp4_local(html_path: str, uid: str, fps: int = 30) -> str:
    """
    OPTIONAL: Convert HTML to MP4 using Playwright (local, no API calls).
    Captures frames via headless Chromium and stitches with ffmpeg.
    Requires: pip install playwright && playwright install chromium
    """
    import subprocess, sys

    out_dir = os.path.join("static", "renders")
    os.makedirs(out_dir, exist_ok=True)
    mp4_path = os.path.join(out_dir, f"{uid}.mp4")

    # Run the playwright renderer worker as a separate subprocess
    worker_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "playwright_render_worker.py")
    cmd = [
        sys.executable,
        worker_script,
        "--mode", "html_to_mp4",
        "--html-path", html_path,
        "--mp4-path", mp4_path,
        "--fps", str(fps)
    ]
    try:
        print(f"[html_video] Launching worker: {' '.join(cmd)}")
        # On Windows, SelectorEventLoop policy blocks create_subprocess but subprocess.run uses standard API which is safe
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"[html_video] Worker finished successfully.")
        return mp4_path
    except Exception as e:
        print(f"[html_video] Worker execution failed: {e}")
        if hasattr(e, 'stderr') and e.stderr:
            print(f"[html_video] Worker stderr:\n{e.stderr}")
        return ""
