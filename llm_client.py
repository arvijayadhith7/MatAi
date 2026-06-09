import os
import time
import requests
from dotenv import load_dotenv
load_dotenv()

from langchain_core.runnables import Runnable


class LLMResponse:
    """Simple wrapper to hold LLM response content."""
    def __init__(self, content):
        self.content = content


class NvidiaNimLLM(Runnable):
    """
    LLM client with NVIDIA NIM as primary and Groq as fallback.
    Automatically retries on transient failures and falls back to Groq
    if NVIDIA NIM is exhausted.
    """
    _nim_healthy = True  # Class-level circuit breaker
    _nim_last_fail_time = 0  # Timestamp of last failure

    def __init__(self, temperature=0.2, model="meta/llama-3.1-70b-instruct"):
        self.nim_api_key = os.getenv("NVIDIA_NIM_API_KEY")
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.nim_base_url = "https://integrate.api.nvidia.com/v1/chat/completions"
        self.groq_base_url = "https://api.groq.com/openai/v1/chat/completions"
        self.temperature = temperature
        self.nim_model = model
        self.groq_model = "llama-3.3-70b-versatile"  # Groq equivalent/fallback

    def _extract_prompt(self, input_data) -> str:
        """Extract prompt text from various LangChain input types."""
        if hasattr(input_data, "to_string"):
            return input_data.to_string()
        elif hasattr(input_data, "content"):
            return input_data.content
        elif hasattr(input_data, "text"):
            return input_data.text
        elif isinstance(input_data, list):
            # Handle list of messages
            parts = []
            for msg in input_data:
                if hasattr(msg, "content"):
                    parts.append(msg.content)
                else:
                    parts.append(str(msg))
            return "\n".join(parts)
        else:
            return str(input_data)

    def _call_nvidia_nim(self, prompt_text: str) -> str:
        """Try NVIDIA NIM API with retries."""
        if not self.nim_api_key:
            raise ValueError("NVIDIA_NIM_API_KEY not set")

        headers = {
            "Authorization": f"Bearer {self.nim_api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.nim_model,
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": self.temperature,
            "max_tokens": 4096
        }

        max_retries = 3
        backoff_factor = 2.0

        for attempt in range(1, max_retries + 1):
            try:
                response = requests.post(
                    self.nim_base_url, headers=headers, json=payload, timeout=25
                )
                if response.status_code == 429 or (500 <= response.status_code < 600):
                    raise requests.exceptions.HTTPError(response=response)
                response.raise_for_status()
                res_json = response.json()
                return res_json["choices"][0]["message"]["content"]
            except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as e:
                status_code = getattr(getattr(e, 'response', None), 'status_code', None)
                if attempt == max_retries:
                    raise e
                sleep_time = backoff_factor ** attempt
                print(f"[NvidiaNIM] Attempt {attempt} failed (Status: {status_code}). Retrying in {sleep_time:.1f}s...")
                time.sleep(sleep_time)

    def _call_groq(self, prompt_text: str) -> str:
        """Fallback to Groq API."""
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY not set — no fallback available")

        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.groq_model,
            "messages": [{"role": "user", "content": prompt_text}],
            "temperature": self.temperature
        }

        max_retries = 3
        backoff_factor = 2.0

        for attempt in range(1, max_retries + 1):
            try:
                response = requests.post(
                    self.groq_base_url, headers=headers, json=payload, timeout=35
                )
                if response.status_code == 429 or (500 <= response.status_code < 600):
                    raise requests.exceptions.HTTPError(response=response)
                if not response.ok:
                    print(f"[Groq Error Body] {response.text}")
                response.raise_for_status()
                res_json = response.json()
                return res_json["choices"][0]["message"]["content"]
            except (requests.exceptions.RequestException, requests.exceptions.HTTPError) as e:
                status_code = getattr(getattr(e, 'response', None), 'status_code', None)
                if attempt == max_retries:
                    raise e
                sleep_time = backoff_factor ** attempt
                print(f"[Groq] Attempt {attempt} failed (Status: {status_code}). Retrying in {sleep_time:.1f}s...")
                time.sleep(sleep_time)

    def invoke(self, input_data, config=None, **kwargs):
        """Invoke LLM: try NVIDIA NIM first, fall back to Groq on failure."""
        prompt_text = self._extract_prompt(input_data)
        nim_err = None
        groq_err = None

        # Try NVIDIA NIM first (if circuit breaker hasn't tripped, or 60 seconds have elapsed)
        now = time.time()
        if NvidiaNimLLM._nim_healthy or (now - NvidiaNimLLM._nim_last_fail_time > 300):
            try:
                content = self._call_nvidia_nim(prompt_text)
                print("[LLM] SUCCESS NVIDIA NIM responded")
                NvidiaNimLLM._nim_healthy = True
                return LLMResponse(content)
            except Exception as e:
                nim_err = e
                # Trip the circuit breaker on timeout or connection failures
                NvidiaNimLLM._nim_healthy = False
                NvidiaNimLLM._nim_last_fail_time = now
                print(f"[LLM] ERROR NVIDIA NIM failed (Tripping circuit breaker): {nim_err}")
        else:
            print(f"[LLM] Bypassing NVIDIA NIM (Circuit breaker tripped, cooling down for {300 - int(now - NvidiaNimLLM._nim_last_fail_time)}s)")

        # Fallback to Groq
        try:
            content = self._call_groq(prompt_text)
            print("[LLM] SUCCESS Groq fallback responded")
            return LLMResponse(content)
        except Exception as e:
            groq_err = e
            print(f"[LLM] ERROR Groq fallback also failed: {groq_err}")
            raise RuntimeError(
                f"All LLM providers failed. NIM: {nim_err}, Groq: {groq_err}"
            )
