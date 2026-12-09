"""
AIOS Model Manager Test

Tests model registry and manager.
"""

from core.models.manager import ModelManager

manager = ModelManager()

print("Available Models:")

for model in manager.list_models():

    print(model)