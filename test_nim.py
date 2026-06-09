import requests
import os
from dotenv import load_dotenv
load_dotenv()

key = os.getenv("NVIDIA_NIM_API_KEY")
url = "https://integrate.api.nvidia.com/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "meta/llama-3.1-70b-instruct",
    "messages": [{"role": "user", "content": "You are a math problem pre-processor. Split the user's question into three parts and return valid JSON only:\n{ \"problem_description\": \"...\", \"solution_steps\": \"...\", \"visual_hints\": \"...\" }\n\nQuestion: Solve x^2 - 4 = 0"}],
    "temperature": 0.2,
    "max_tokens": 1024
}

try:
    print("Sending request to NVIDIA NIM...")
    r = requests.post(url, headers=headers, json=payload, timeout=30)
    print("Status:", r.status_code)
    print("Response:", r.json())
except Exception as e:
    print("Error:", e)
