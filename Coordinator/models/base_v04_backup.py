"""
Base interface for AIOS models.

All models inherit from this interface.
"""

from langchain_ollama import ChatOllama


class OllamaModel:

    def __init__(self, model_name: str):
        self.model = ChatOllama(
            model=model_name,
            temperature=0.2,
        )

    def ask(self, prompt: str):

        response = self.model.invoke(prompt)

        return response.content