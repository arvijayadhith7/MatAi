# -*- coding: utf-8 -*-
"""
llm_client.py v3 — Provider-aware Multi-LLM Router
Adds: exponential backoff, Retry-After header respect, provider health rotation.
Used by pipeline.py for the 2-call architecture.
"""
import os, re, json, time, logging, requests
from typing import Optional
from dotenv import load_dotenv
from provider_health import is_available, mark_success, mark_rate_limited, mark_down, get_ordered_providers
import traceback

env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

logger = logging.getLogger("LLMClient")


class LLMClient:
    def __init__(self):
        self.groq_key       = os.getenv("GROQ_API_KEY", "")
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY", "")
        self.nvidia_key     = os.getenv("NVIDIA_NIM_API_KEY", "")
        self.nvidia_deepseek_key = os.getenv("NVIDIA_NIM_API_KEY_DEEPSEEK", "")

    MATH_MODEL_GROQ       = "llama-3.3-70b-versatile"
    MATH_MODEL_OPENROUTER = "meta-llama/llama-3.3-70b-instruct:free"
    MATH_MODEL_NVIDIA     = "meta/llama-3.3-70b-instruct"

    CODE_MODEL_GROQ       = "llama-3.3-70b-versatile"
    CODE_MODEL_OPENROUTER = "meta-llama/llama-3.3-70b-instruct:free"
    CODE_MODEL_NVIDIA     = "meta/llama-3.1-70b-instruct"

    FAST_MODEL_GROQ = "llama-3.1-8b-instant"

    # ══════════════════════════════════════════════════════════════════════════
    # JSON generation with provider rotation + backoff
    # ══════════════════════════════════════════════════════════════════════════

    def generate_json(self, prompt: str, system: str, task: str = "math") -> dict:
        providers = get_ordered_providers()  # health-aware order

        import provider_health
        available = [p for p in providers if is_available(p)]
        if not available and providers:
            best = providers[0]
            wait_time = max(0, provider_health._PROVIDER_STATE[best]["retry_after"] - time.time())
            if wait_time > 0:
                logger.warning(f"[LLM] All providers in backoff. Sleeping {wait_time:.1f}s for {best}")
                time.sleep(wait_time)

        last_error = None
        for provider in providers:
            if not is_available(provider):
                logger.info(f"[LLM] Skipping {provider} (in backoff)")
                continue

            try:
                if provider == "groq":
                    model = self.FAST_MODEL_GROQ if task == "classify" else self.MATH_MODEL_GROQ
                    result = self._groq_json(prompt, system, model)
                elif provider == "openrouter":
                    result = self._openrouter_json(prompt, system, self.MATH_MODEL_OPENROUTER)
                elif provider == "nvidia":
                    result = self._nvidia_json(prompt, system, self.MATH_MODEL_NVIDIA)
                else:
                    continue

                if result:
                    mark_success(provider)
                    return result

            except _RateLimitError as e:
                mark_rate_limited(provider, e.retry_after)
                last_error = e
                continue
            except _ProviderDownError as e:
                mark_down(provider)
                last_error = e
                continue
            except Exception as e:
                logger.error(f"[LLM] {provider} unexpected error in JSON gen: {e}")
                logger.error(traceback.format_exc())
                last_error = e
                continue

        raise Exception(f"All LLM providers failed for JSON generation. Last error: {last_error}")

    def generate_text(self, prompt: str, system: str, task: str = "text") -> str:
        providers = get_ordered_providers()
        
        import provider_health
        available = [p for p in providers if is_available(p)]
        if not available and providers:
            best = providers[0]
            wait_time = max(0, provider_health._PROVIDER_STATE[best]["retry_after"] - time.time())
            if wait_time > 0:
                logger.warning(f"[LLM] All providers in backoff. Sleeping {wait_time:.1f}s for {best}")
                time.sleep(wait_time)
                
        last_error = None

        for provider in providers:
            if not is_available(provider):
                continue
            try:
                if provider == "groq":
                    model = self.CODE_MODEL_GROQ if task == "code" else self.MATH_MODEL_GROQ
                    result = self._groq_text(prompt, system, model)
                elif provider == "openrouter":
                    model = self.CODE_MODEL_OPENROUTER if task == "code" else self.MATH_MODEL_OPENROUTER
                    result = self._openrouter_text(prompt, system, model)
                elif provider == "nvidia":
                    model = self.CODE_MODEL_NVIDIA if task == "code" else self.MATH_MODEL_NVIDIA
                    result = self._nvidia_text(prompt, system, model)
                else:
                    continue

                if result:
                    mark_success(provider)
                    return result

            except _RateLimitError as e:
                mark_rate_limited(provider, e.retry_after)
                last_error = e
                continue
            except _ProviderDownError as e:
                mark_down(provider)
                last_error = e
                continue
            except Exception as e:
                logger.error(f"[LLM] {provider} unexpected error in text gen: {e}")
                last_error = e
                continue

        raise Exception(f"All LLM providers failed for text generation. Last error: {last_error}")

    # ══════════════════════════════════════════════════════════════════════════
    # Provider implementations — all raise typed errors for 429 / 5xx
    # ══════════════════════════════════════════════════════════════════════════

    def _groq_json(self, prompt, system, model) -> Optional[dict]:
        resp = self._post_with_backoff(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [{"role":"system","content":system},{"role":"user","content":prompt}],
                "temperature": 0.1, "max_tokens": 3000
            }
        )
        content = self._clean_json(resp.json()["choices"][0]["message"]["content"])
        return self._parse_json(content)

    def _groq_text(self, prompt, system, model) -> Optional[str]:
        resp = self._post_with_backoff(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.groq_key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [{"role":"system","content":system},{"role":"user","content":prompt}],
                "temperature": 0.15, "max_tokens": 8000
            }
        )
        return resp.json()["choices"][0]["message"]["content"]

    def _openrouter_json(self, prompt, system, model) -> Optional[dict]:
        resp = self._post_with_backoff(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.openrouter_key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [
                    {"role":"system","content": system + "\n\nReturn ONLY valid JSON format. No markdown."},
                    {"role":"user","content":prompt}
                ],
                "temperature": 0.1, "max_tokens": 3000
            }
        )
        content = self._clean_json(resp.json()["choices"][0]["message"]["content"])
        return self._parse_json(content)

    def _openrouter_text(self, prompt, system, model) -> Optional[str]:
        resp = self._post_with_backoff(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {self.openrouter_key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [{"role":"system","content":system},{"role":"user","content":prompt}],
                "temperature": 0.15, "max_tokens": 8000
            }
        )
        return self._strip_think(resp.json()["choices"][0]["message"]["content"])

    def _nvidia_json(self, prompt, system, model) -> Optional[dict]:
        key = self.nvidia_deepseek_key if "deepseek" in model.lower() else self.nvidia_key
        resp = self._post_with_backoff(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [
                    {"role":"system","content": system + "\n\nOutput ONLY valid JSON format. No thinking tags."},
                    {"role":"user","content":prompt}
                ],
                "temperature": 0.1, "max_tokens": 4096
            },
            timeout=120
        )
        content = self._clean_json(resp.json()["choices"][0]["message"].get("content",""))
        return self._parse_json(content) if content else None

    def _nvidia_text(self, prompt, system, model) -> Optional[str]:
        key = self.nvidia_deepseek_key if "deepseek" in model.lower() else self.nvidia_key
        resp = self._post_with_backoff(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            payload={
                "model": model,
                "messages": [{"role":"system","content":system},{"role":"user","content":prompt}],
                "temperature": 0.15, "max_tokens": 8192
            },
            timeout=120
        )
        return self._strip_think(resp.json()["choices"][0]["message"].get("content",""))

    # ══════════════════════════════════════════════════════════════════════════
    # HTTP layer with exponential backoff + Retry-After respect
    # ══════════════════════════════════════════════════════════════════════════

    def _post_with_backoff(self, url, headers, payload, timeout=30, max_retries=3):
        """
        POST with automatic retry on 429.
        Respects Retry-After header if present, else exponential backoff.
        Raises _RateLimitError if all retries exhausted (caller marks provider down).
        Raises _ProviderDownError on 5xx after retries.
        """
        last_resp = None
        for attempt in range(max_retries):
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
                last_resp = resp

                if resp.status_code == 429:
                    retry_after = resp.headers.get("Retry-After")
                    wait = float(retry_after) if retry_after else (2 ** attempt) + 0.5
                    logger.warning(f"[HTTP] 429 from {url}, waiting {wait}s (attempt {attempt+1}/{max_retries})")
                    
                    # If the wait time is unreasonably long, fail over immediately to the next provider
                    if wait > 35.0:
                        logger.warning(f"[HTTP] Wait time {wait}s is too long. Failing over immediately.")
                        raise _RateLimitError(f"Rate limited with {wait}s wait (too long)", retry_after=wait)
                        
                    if attempt < max_retries - 1:
                        time.sleep(wait)
                        continue
                    else:
                        raise _RateLimitError(f"Rate limited after {max_retries} attempts", retry_after=wait)

                if resp.status_code >= 500:
                    wait = (2 ** attempt) + 0.5
                    logger.warning(f"[HTTP] {resp.status_code} from {url}, waiting {wait}s")
                    if attempt < max_retries - 1:
                        time.sleep(wait)
                        continue
                    else:
                        raise _ProviderDownError(f"Server error {resp.status_code} after {max_retries} attempts")

                resp.raise_for_status()
                return resp

            except (requests.ConnectionError, requests.Timeout) as e:
                wait = (2 ** attempt) + 0.5
                logger.warning(f"[HTTP] Connection issue: {e}, waiting {wait}s")
                if attempt < max_retries - 1:
                    time.sleep(wait)
                    continue
                raise _ProviderDownError(f"Connection failed after {max_retries} attempts: {e}")

        # Should not reach here, but just in case
        if last_resp is not None:
            last_resp.raise_for_status()
        raise Exception("Request failed with no response")

    # ══════════════════════════════════════════════════════════════════════════
    # Utilities
    # ══════════════════════════════════════════════════════════════════════════

    @staticmethod
    def _parse_json(text: str) -> dict:
        if not text: return {}
        try:
            parsed = json.loads(text)
            if not isinstance(parsed, dict):
                raise Exception(f"JSON Parse Error: Expected dict, got {type(parsed).__name__}.")
            return parsed
        except json.JSONDecodeError as e:
            raise Exception(f"JSON Decode Error: {e}\nRaw output: {text[:200]}")

    @staticmethod
    def _clean_json(text: str) -> str:
        if not text: return ""
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        text = re.sub(r"<think>.*", "", text, flags=re.DOTALL)
        
        # If the output contains a fenced block, extract only the content inside it
        match = re.search(r"```(?:json)?\s*\n(.*?)\n```", text, flags=re.DOTALL | re.IGNORECASE)
        if match:
            text = match.group(1)
        else:
            # Fallback if no full fence: strip from ends if possible
            text = re.sub(r"^```(?:json)?\s*", "", text.strip(), flags=re.IGNORECASE)
            text = re.sub(r"^```\s*", "", text)
            text = re.sub(r"\s*```$", "", text).strip()
            
        # Fix specific known LaTeX macros that happen to start with valid JSON escape chars
        latex_macros = [
            r'\frac', r'\right', r'\text', r'\nabla', r'\nu', r'\beta',
            r'\times', r'\boxed', r'\begin', r'\theta', r'\tan', r'\rightarrow',
            r'\neq', r'\mathbf', r'\mathbb'
        ]
        for macro in latex_macros:
            text = re.sub(r'(?<!\\)' + re.escape(macro), r'\\\\' + macro[1:], text)

        # Fix all other unescaped backslashes that are invalid in JSON (e.g. \c in \cdot, \m, \s)
        text = re.sub(r'(?<!\\)\\([^"\\/bfnrtu])', r'\\\\\1', text)
            
        return text.strip()

    @staticmethod
    def _strip_think(text: str) -> str:
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        text = re.sub(r"<think>.*", "", text, flags=re.DOTALL)
        return text.strip()

    # Legacy compatibility
    def _call_groq(self, p, s): return self._groq_json(p, s, self.MATH_MODEL_GROQ)
    def _call_openrouter(self, p, s): return self._openrouter_json(p, s, self.MATH_MODEL_OPENROUTER)
    def _call_nvidia(self, p, s): return self._nvidia_json(p, s, self.MATH_MODEL_NVIDIA)
    def _call_groq_raw(self, p, s): return self._groq_text(p, s, self.MATH_MODEL_GROQ)
    def _call_openrouter_raw(self, p, s): return self._openrouter_text(p, s, self.MATH_MODEL_OPENROUTER)
    def _call_nvidia_raw(self, p, s): return self._nvidia_text(p, s, self.MATH_MODEL_NVIDIA)
    def _clean_json_response(self, t): return self._clean_json(t)
    def _strip_thinking_tags(self, t): return self._strip_think(t)


class _RateLimitError(Exception):
    def __init__(self, message, retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after


class _ProviderDownError(Exception):
    pass
