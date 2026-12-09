from types import SimpleNamespace
import unittest
from unittest.mock import patch

from core import executor


class ExecutorTests(unittest.TestCase):
    def test_selected_model_uses_its_registered_wrapper(self):
        wrapper = SimpleNamespace(ask=lambda prompt: f"answer: {prompt}")
        state = SimpleNamespace(selected_model="fast-response", prompt="hello")

        with patch.object(
            executor,
            "LOCAL_MODELS",
            {"fast-response": SimpleNamespace(wrapper=wrapper)},
        ):
            self.assertEqual(executor.generate_response(state), "answer: hello")

    def test_unknown_selected_model_is_reported(self):
        state = SimpleNamespace(selected_model="missing", prompt="hello")

        with patch.object(executor, "LOCAL_MODELS", {}):
            self.assertEqual(executor.generate_response(state), "Unknown model: missing")


if __name__ == "__main__":
    unittest.main()
