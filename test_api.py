import requests
payload = {"question": "solve x^2 + 5x + 6 = 0", "aspect_ratio": "16:9"}
try:
    resp = requests.post("http://127.0.0.1:5000/solution", json=payload)
    print(resp.status_code, resp.text)
except Exception as e:
    print(e)
