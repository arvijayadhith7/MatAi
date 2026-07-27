from llm_client import NvidiaNimLLM
llm = NvidiaNimLLM()
try:
    print(llm.invoke("Hello").content)
except Exception as e:
    import traceback
    traceback.print_exc()
