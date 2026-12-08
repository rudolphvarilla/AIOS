"""
AIOS Model Registry
core/models/registry.py

Defines all available AI models.

Version 1:
- Static registry
- Local models only
"""

from dataclasses import dataclass
from models.base import OllamaModel

@dataclass
class ModelConfig:

    name: str

    provider: str

    capability: str

    complexity: str

    speed: str

    available: bool

    # A model intended for ordinary user-facing replies.  Keeping this
    # selection policy in the registry makes the model replaceable without
    # coupling the execution pipeline to a particular local model name.
    final_response: bool = False

    wrapper: OllamaModel | None = None

LOCAL_MODELS = {

    "qwen3:4b": ModelConfig(
        name="qwen3:4b",
        provider="ollama",
        capability="GENERAL",
        complexity="MEDIUM",
        speed="FAST",
        available=True,
        wrapper=OllamaModel("qwen3:4b"),
    ),

    "qwen3:8b": ModelConfig(
        name="qwen3:8b",
        provider="ollama",
        capability="GENERAL",
        complexity="HIGH",
        speed="SLOW",
        available=True,
        wrapper=OllamaModel("qwen3:8b"),
    ),

    "qwen2.5-coder:3b": ModelConfig(
        name="qwen2.5-coder:3b",
        provider="ollama",
        capability="CODING",
        complexity="LOW",
        speed="FAST",
        available=True,
        wrapper=OllamaModel("qwen2.5-coder:3b"),
    ),

    "qwen2.5:1.5b": ModelConfig(
        name="qwen2.5:1.5b",
        provider="ollama",
        capability="INTENT",
        complexity="LOW",
        speed="VERY_FAST",
        available=True,
        final_response=True,
        wrapper=OllamaModel("qwen2.5:1.5b"),
    ),
}
