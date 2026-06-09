import requests
import json

url = "http://127.0.0.1:5000/solution"
headers = {"Content-Type": "application/json"}
data = {"question": "Solve x^2 - 4 = 0"}

try:
    print("Sending request to pipeline...")
    response = requests.post(url, headers=headers, json=data, timeout=90)
    print("Status Code:", response.status_code)
    print("Response JSON keys:", response.json().keys() if response.status_code == 200 else response.text)
    if response.status_code == 200:
        res_data = response.json()
        print("\n--- HTML Solution Preview ---")
        print(res_data.get("html_solution", "")[:200])
        print("\n--- Video URL ---")
        print(res_data.get("video_url", ""))
        print("\n--- Infographic HTML Preview ---")
        print(res_data.get("infographic_html", "")[:200])
except Exception as e:
    print("Error connecting to server:", e)
