from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

load_dotenv()

class llm_picker:

    def __init__(self):
        pass

    def agentic_llm(self):
        api_key = os.getenv("DATABRICKS_TOKEN")
        base_url = os.getenv("DATABRICKS_BASE_URL")

        if not api_key:
            raise ValueError("DATABRICKS_TOKEN must be set to use the Databricks model.")
        if not base_url:
            raise ValueError("DATABRICKS_BASE_URL must be set to use the Databricks model.")

        llm = ChatOpenAI(
            model="system.ai.gpt-oss-120b",
            base_url=base_url,
            api_key=api_key

        )
        return llm

# testing 
if __name__ == "__main__":
    obj = llm_picker()
    llm_instance = obj.agentic_llm()
    print(llm_instance.invoke("Hello, how are you?"))