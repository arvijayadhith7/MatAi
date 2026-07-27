import os
import requests

key = os.getenv("OPENROUTER_API_KEY", "")
url = "https://openrouter.ai/api/v1/chat/completions"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
payload = {"model": "openrouter/auto", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 10}
print(requests.post(url, headers=headers, json=payload).text)
