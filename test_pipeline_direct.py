import os, sys
from dotenv import load_dotenv

# Force UTF-8 encoding for standard output/error to prevent crash on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

load_dotenv()

print("Importing AgentManager...")
from Agents import AgentManager

question = "There are 48 students going on a picnic. Each bus can hold 12 students. How many buses are needed? Each bus costs ₹1500."
print(f"Running pipeline for question: '{question}'...")
try:
    result = AgentManager(question, user_id="test_user")
    print("\n--- Pipeline Completed Successfully! ---")
    print("Keys in result:", result.keys())
    print("\nHTML Solution Preview:")
    print(result.get("html_solution", "")[:300])
    print("\nVideo URL:")
    print(result.get("video_url", ""))
    print("\nInfographic HTML Preview:")
    print(result.get("infographic_html", "")[:300])
except Exception as e:
    print("\nPipeline failed with exception:")
    import traceback
    traceback.print_exc()
