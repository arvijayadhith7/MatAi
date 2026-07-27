import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), 'mat-ai'))
import html_video

plan = [
    {
        'scene': 1, 'component': 'TextStep', 'duration': 4, 'animation': 'fadeIn',
        'props': {'text': 'A train traveling at 60 km/h...'}
    },
    {
        'scene': 2, 'component': 'Train', 'duration': 5, 'animation': 'move',
        'props': {'label': '150 m'}
    },
    {
        'scene': 3, 'component': 'AnswerCard', 'duration': 3, 'animation': 'fadeIn',
        'props': {'text': '150.0'}
    }
]

html_path = html_video.render_html_video(plan, 'test', 'test', 'test_train')
print('HTML Path:', html_path)
