import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mat-ai'))
import html_video

plan = [
    {
        'scene': 1, 'component': 'IconMover', 'duration': 4, 'animation': 'fadeIn',
        'props': {'icon': '🚗', 'label': 'Car moving'}
    },
    {
        'scene': 2, 'component': 'IconGroup', 'duration': 4, 'animation': 'fadeIn',
        'props': {'icon': '🍎', 'count': 5, 'label': '5 Apples'}
    },
    {
        'scene': 3, 'component': 'NumberLine', 'duration': 4, 'animation': 'fadeIn',
        'props': {'min': -10, 'max': 10, 'value': 2.5}
    },
    {
        'scene': 4, 'component': 'FractionBar', 'duration': 4, 'animation': 'fadeIn',
        'props': {'numerator': 2, 'denominator': 5}
    }
]

html_path = html_video.render_html_video(plan, 'test', 'test', 'test_universal')
print('HTML Path:', html_path)
