import requests
import os
from dotenv import load_dotenv

load_dotenv()

def test_nvidia():
    key = os.getenv("NVIDIA_NIM_API_KEY")
    # Fetch models
    url = "https://integrate.api.nvidia.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        models = [m['id'] for m in r.json().get('data', [])]
        qwen = [m for m in models if 'qwen' in m.lower()]
        deep = [m for m in models if 'deepseek' in m.lower()]
        print("NVIDIA Qwen models:", qwen)
        print("NVIDIA DeepSeek models:", deep)
    else:
        print("NVIDIA models failed:", r.status_code, r.text)

def test_groq():
    key = os.getenv("GROQ_API_KEY")
    url = "https://api.groq.com/openai/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        models = [m['id'] for m in r.json().get('data', [])]
        print("Groq Llama models:", [m for m in models if 'llama' in m.lower()])
    else:
        print("Groq models failed:", r.status_code, r.text)

def test_openrouter():
    key = os.getenv("OPENROUTER_API_KEY")
    url = "https://openrouter.ai/api/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        models = [m['id'] for m in r.json().get('data', [])]
        print("OpenRouter Gemma models:", [m for m in models if 'gemma' in m.lower() and 'free' in m.lower()])
        print("OpenRouter Mistral models:", [m for m in models if 'mistral' in m.lower() and 'free' in m.lower()])
    else:
        print("OpenRouter models failed:", r.status_code, r.text)

if __name__ == "__main__":
    test_nvidia()
    test_groq()
    test_openrouter()
