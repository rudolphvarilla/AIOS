import unittest

from core.models.manager import ModelManager


class ModelManagerTests(unittest.TestCase):
    def test_general_requests_use_the_configured_fast_response_model(self):
        manager = ModelManager()

        for complexity in ("LOW", "MEDIUM", "HIGH"):
            with self.subTest(complexity=complexity):
                selected = manager.select("GENERAL", complexity)
                self.assertIsNotNone(selected)
                self.assertEqual(selected.name, "qwen2.5:1.5b")
                self.assertTrue(selected.final_response)

    def test_coding_requests_keep_the_coding_model(self):
        selected = ModelManager().select("CODING", "LOW")

        self.assertIsNotNone(selected)
        self.assertEqual(selected.name, "qwen2.5-coder:3b")


if __name__ == "__main__":
    unittest.main()
