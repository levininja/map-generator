import importlib
import unittest


class BackendHealthTests(unittest.TestCase):
    def test_health_payload(self) -> None:
        module = importlib.import_module("backend.main")
        self.assertTrue(hasattr(module, "health"))
        payload = module.health()
        self.assertEqual(payload, {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
