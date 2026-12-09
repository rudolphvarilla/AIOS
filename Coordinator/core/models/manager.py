"""
AIOS Model Manager
core/models/manager.py

Central manager for all AI models.

Version 1:
- Static registry
- Local models only
"""

from core.models.registry import LOCAL_MODELS
from core.complexity import COMPLEXITY_ORDER

class ModelManager:

    def __init__(self):

        self.models = LOCAL_MODELS

    def register(self, name, config):

        self.models[name] = config

    def get(self, name):

        return self.models.get(name)

    def list_models(self):

        return list(self.models.keys())

    def select(self, capability, complexity):

        print("\nSelecting model...")
        print(f"Requested Capability : {capability}")
        print(f"Requested Complexity : {complexity}")

        candidates = []

        # -----------------------------
        # Find models with capability
        # -----------------------------

        for model in self.models.values():

            print(
                f"Checking -> {model.name} | "
                f"{model.capability} | "
                f"{model.complexity}"
            )

            if (
                model.available
                and model.capability == capability
            ):

                candidates.append(model)

        # AIOS currently needs a bounded, hardware-friendly model for the
        # user-facing response.  Richer Qwen 3 models stay registered for
        # explicit detailed/preparation work, but their default thinking mode
        # can exceed the local regression timeout when used as the final
        # responder.
        if capability == "GENERAL":
            response_models = [
                model for model in self.models.values()
                if model.available and model.final_response
            ]
            if response_models:
                selected = response_models[0]
                print(f"Selected (Final Response) -> {selected.name}")
                return selected

        if not candidates:

            print("No model with requested capability found.")
            return None

        # -----------------------------
        # Exact complexity match
        # -----------------------------

        for model in candidates:

            if model.complexity == complexity:

                print(f"Selected (Exact) -> {model.name}")

                return model

        # -----------------------------
        # Closest complexity match
        # -----------------------------

        requested = COMPLEXITY_ORDER.get(complexity, 1)

        best_model = min(
            candidates,
            key=lambda m: abs(
                COMPLEXITY_ORDER[m.complexity] - requested
            )
        )

        print(f"Selected (Closest) -> {best_model.name}")

        return best_model

    def exists(self,name):

        return name in self.models
