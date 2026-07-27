import json
import os

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MAT AI Scene</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.css">
    <script src="https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/katex.min.js"></script>
    <style>
        {css_content}
    </style>
</head>
<body>
    <div id="scene-container"></div>
    <script>
        {js_content}
        
        // Expose a global hook for Playwright to trigger when ready
        window.startAnimation = function(sceneJson) {
            const lib = new ComponentLibrary();
            lib.run(sceneJson.scenes);
            return lib.tl.duration(); // return total duration so playwright knows how long to record
        };
    </script>
</body>
</html>
"""

def build_html(scene_data: dict, output_path: str):
    base_dir = os.path.dirname(__file__)
    
    with open(os.path.join(base_dir, "components.css"), "r") as f:
        css_content = f.read()
        
    with open(os.path.join(base_dir, "components.js"), "r") as f:
        js_content = f.read()
        
    html = HTML_TEMPLATE.replace("{css_content}", css_content).replace("{js_content}", js_content)
    
    with open(output_path, "w") as f:
        f.write(html)
    return output_path
