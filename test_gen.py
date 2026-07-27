import sys
import os
sys.path.insert(0, 'mat-ai')
from agent_pipeline import generate_html_storyboard
print(generate_html_storyboard('2+2', 'math', [{'label': 'Add', 'math': '2+2', 'explanation': 'add'}], '4'))
