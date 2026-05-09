from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
DETAILS = ROOT / "KEY_TECHNICAL_DECISIONS.md"


class ReadmeStructureTests(unittest.TestCase):
    def test_decisions_doc_exists(self) -> None:
        self.assertTrue(DETAILS.exists(), "Missing KEY_TECHNICAL_DECISIONS.md")

    def test_readme_has_quickstart_before_architecture(self) -> None:
        readme = README.read_text(encoding="utf-8")
        quickstart_index = readme.find("## Quickstart")
        architecture_index = readme.find("## Architecture")
        self.assertNotEqual(quickstart_index, -1, "README missing Quickstart section")
        self.assertNotEqual(architecture_index, -1, "README missing Architecture section")
        self.assertLess(quickstart_index, architecture_index, "Quickstart must appear before Architecture")

    def test_readme_links_to_decisions_doc(self) -> None:
        readme = README.read_text(encoding="utf-8")
        self.assertIn("[KEY_TECHNICAL_DECISIONS.md](KEY_TECHNICAL_DECISIONS.md)", readme)
        self.assertNotIn("### Hex coordinate system", readme)

    def test_decisions_doc_contains_detailed_sections(self) -> None:
        content = DETAILS.read_text(encoding="utf-8")
        self.assertIn("## Key Technical Decisions", content)
        self.assertIn("### Hex coordinate system", content)
        self.assertIn("### Planet projection", content)
        self.assertIn("### Generation pipeline", content)


if __name__ == "__main__":
    unittest.main()
