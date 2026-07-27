import requests
import os

key = "jNu3O5asjsaYFOyMwk3205uBFF5mPxdU3fdHGIFv"
url = "https://api.moorcheh.ai/v1/chat/completions"
headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
try:
    resp = requests.post(url, headers=headers, json={"model": "meta-llama/Llama-3-70b-chat-hf", "messages": [{"role": "user", "content": "hi"}]})
    print(resp.status_code, resp.text)
except Exception as e:
    print(e)
