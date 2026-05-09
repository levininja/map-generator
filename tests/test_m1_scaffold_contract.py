from pathlib import Path
import json
import re
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]


class M1ScaffoldContractTests(unittest.TestCase):
    def test_backend_structure_exists(self) -> None:
        expected = [
            ROOT / "backend" / "core",
            ROOT / "backend" / "models",
            ROOT / "backend" / "api",
            ROOT / "backend" / "generation",
            ROOT / "backend" / "db",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing path: {path}")

    def test_frontend_structure_exists(self) -> None:
        expected = [
            ROOT / "frontend" / "src" / "pages",
            ROOT / "frontend" / "src" / "components",
            ROOT / "frontend" / "src" / "types",
            ROOT / "frontend" / "src" / "api",
            ROOT / "frontend" / "src" / "hooks",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing path: {path}")

    def test_required_root_files_exist(self) -> None:
        expected = [
            ROOT / ".env.example",
            ROOT / "Makefile",
            ROOT / "backend" / "pyproject.toml",
            ROOT / "frontend" / "package.json",
            ROOT / "backend" / "db" / "schema.sql",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing file: {path}")

    def test_backend_dependency_contract(self) -> None:
        with (ROOT / "backend" / "pyproject.toml").open("rb") as file:
            parsed = tomllib.load(file)
        dependencies = parsed["project"]["dependencies"]
        required = [
            "fastapi",
            "uvicorn[standard]",
            "sqlalchemy[asyncio]",
            "asyncpg",
            "pydantic",
            "numpy",
            "scipy",
            "opensimplex",
            "pytest",
            "httpx",
        ]
        for requirement in required:
            self.assertTrue(
                any(dep.startswith(requirement) for dep in dependencies),
                f"Missing backend dependency: {requirement}",
            )

    def test_frontend_dependency_contract(self) -> None:
        with (ROOT / "frontend" / "package.json").open("r", encoding="utf-8") as file:
            parsed = json.load(file)
        runtime = parsed["dependencies"]
        dev = parsed["devDependencies"]

        for package_name in ["deck.gl", "@deck.gl/react", "react-router-dom", "tailwindcss"]:
            self.assertIn(package_name, runtime, f"Missing frontend runtime dependency: {package_name}")

        for package_name in ["vitest", "@testing-library/react", "@testing-library/user-event", "@types/react"]:
            self.assertIn(package_name, dev, f"Missing frontend dev dependency: {package_name}")

    def test_makefile_contract(self) -> None:
        content = (ROOT / "Makefile").read_text(encoding="utf-8")
        self.assertIn("dev:", content)
        self.assertIn("uvicorn backend.main:app", content)
        self.assertIn("npm --prefix frontend run dev", content)
        self.assertIn("build:", content)
        self.assertIn("test:", content)

    def test_schema_contract(self) -> None:
        content = (ROOT / "backend" / "db" / "schema.sql").read_text(encoding="utf-8")
        self.assertRegex(content, re.compile(r"CREATE\s+TABLE\s+worlds", re.IGNORECASE))
        self.assertRegex(content, re.compile(r"CREATE\s+TABLE\s+world_regions", re.IGNORECASE))

    def test_dockerization_files_exist(self) -> None:
        expected = [
            ROOT / "docker-compose.yml",
            ROOT / "backend" / "Dockerfile",
            ROOT / "frontend" / "Dockerfile",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing Dockerization file: {path}")


if __name__ == "__main__":
    unittest.main()
