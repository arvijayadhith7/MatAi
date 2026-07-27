import requests

url = "https://integrate.api.nvidia.com/v1/chat/completions"
headers = {
    "Authorization": "Bearer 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",
    "Content-Type": "application/json"
}
payload = {
    "model": "qwen/qwen3.5-122b-a10b",
    "messages": [{"role": "user", "content": "solve x^2 - 5x + 6 = 0"}],
    "max_tokens": 16384,
    "temperature": 0.6,
    "top_p": 0.95
}

resp = requests.post(url, headers=headers, json=payload)
print(resp.status_code)
print(resp.json())
