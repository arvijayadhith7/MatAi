from llm_client import NvidiaNimLLM
import time

print("Starting LLM test...")
start = time.time()
llm = NvidiaNimLLM()
try:
    res = llm.invoke("solve x^2 + 5x + 6 = 0")
    print(f"Time taken: {time.time() - start:.2f}s")
    print(res.content)
except Exception as e:
    print(f"Error: {e}")
