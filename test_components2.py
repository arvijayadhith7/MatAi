import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mat-ai'))
import html_video

plan = [
    {
        'scene': 1, 'component': 'Tank', 'duration': 4, 'animation': 'fadeIn',
        'props': {'label': '60 L Milk', 'fill': 100}
    },
    {
        'scene': 2, 'component': 'Bucket', 'duration': 4, 'animation': 'fadeIn',
        'props': {'label': '20 L Removed', 'fill': 33}
    },
    {
        'scene': 3, 'component': 'WaterFlow', 'duration': 3, 'animation': 'fadeIn',
        'props': {}
    },
    {
        'scene': 4, 'component': 'Tank', 'duration': 4, 'animation': 'fadeIn',
        'props': {'label': '40 L Milk', 'fill': 66.67}
    },
    {
        'scene': 5, 'component': 'BarChart', 'duration': 5, 'animation': 'fadeIn',
        'props': {'bars': [
            {'label': 'Milk', 'value': 17.78, 'percentage': 29.6},
            {'label': 'Water', 'value': 42.22, 'percentage': 70.4}
        ]}
    }
]

html_path = html_video.render_html_video(plan, 'test', 'test', 'test_components2')
print('HTML Path:', html_path)
