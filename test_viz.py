import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mat-ai'))
import html_video

plan = [
    {'scene': 1, 'name': 'Topic', 'duration': 2, 'animation': 'fade_in', 'content': {'title': 'Test'}},
    {'scene': 2, 'name': 'Visualization', 'duration': 4, 'animation': 'fade_in', 'content': {'mermaid': 'pie title Pets\n"Dogs" : 386\n"Cats" : 85'}},
]

html_path = html_video.render_html_video(plan, 'test', 'test', 'test_viz')
print('HTML Path:', html_path)
import traceback
try:
    mp4_path = html_video.html_to_mp4_local(html_path, 'test_viz')
    print('MP4 Path:', mp4_path)
except Exception as e:
    traceback.print_exc()
