import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mat-ai'))
import html_video

plan = [
    {
        'scene': 1, 'component': 'TextStep', 'duration': 2, 'animation': 'fadeIn',
        'props': {'text': 'Mixture Problem'}
    },
    {
        'scene': 2, 'component': 'Tank', 'duration': 4, 'animation': 'fadeIn',
        'props': {'label': '60 L Milk', 'fill': 100}
    },
    {
        'scene': 3, 'component': 'Bucket', 'duration': 4, 'animation': 'fadeIn',
        'props': {'label': '20 L Removed', 'fill': 33}
    },
    {
        'scene': 4, 'component': 'WaterFlow', 'duration': 3, 'animation': 'fadeIn',
        'props': {}
    },
    {
        'scene': 5, 'component': 'BarChart', 'duration': 5, 'animation': 'fadeIn',
        'props': {'bars': [
            {'label': 'Milk', 'value': 17.78, 'percentage': 29.6},
            {'label': 'Water', 'value': 42.22, 'percentage': 70.4}
        ]}
    },
    {
        'scene': 6, 'component': 'AnswerCard', 'duration': 4, 'animation': 'fadeIn',
        'props': {'text': '17.78 \\text{ Litres}'}
    }
]

html_path = html_video.render_html_video(plan, 'test', 'test', 'test_components')
print('HTML Path:', html_path)
