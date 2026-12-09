"""
Base interface for AIOS models.
models/base.py

All models inherit from this interface.
"""

from langchain_ollama import ChatOllama
import time


class OllamaModel:

    def __init__(self, model_name: str):

        self.model_name = model_name

        self.model = ChatOllama(
            model=model_name,
            temperature=0.2,
        )

    def ask(self, prompt: str):

        print("\n[MODEL] Connecting...")

        start = time.perf_counter()

        first_chunk = None
        response = ""

        for chunk in self.model.stream(prompt):

            if first_chunk is None:

                first_chunk = time.perf_counter()

                print(
                    f"[MODEL] First chunk received after "
                    f"{first_chunk-start:.4f}s"
                )

            if hasattr(chunk, "content"):

                response += chunk.content

                print(".", end="", flush=True)

        end = time.perf_counter()

        print()

        print(
            f"[MODEL] Generation finished "
            f"({end-start:.4f}s)"
        )

        return response

    # -----------------------------------------
    # Semantic engine compatibility
    # -----------------------------------------

    def generate(self, prompt: str):

        return self.ask(prompt)