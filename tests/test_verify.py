"""Exercise the Bash template offline. Only the JSON reader uses real Node.js."""
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "templates/verify.sh"
STUBS = """
mock() { echo "CALL $*"; [[ "$*" != "$fail_on" ]]; }
npm() { mock npm "$@"; }
pnpm() { mock pnpm "$@"; }
yarn() { mock yarn "$@"; }
bun() { mock bun "$@"; }
bash() { mock bash "$@"; }
flutter() { mock flutter "$@"; }
cargo() { mock cargo "$@"; }
go() { mock go "$@"; }
ruff() { mock ruff "$@"; }
pytest() { mock pytest "$@"; }
fail_on=$1
"""


class VerifyTests(unittest.TestCase):
    def verify(self, manifest, expected, *, fail_on="", files=(), status=0, python=False, required="", profile=""):
        with tempfile.TemporaryDirectory() as work:
            if manifest is not None:
                data = manifest if isinstance(manifest, str) else json.dumps(manifest)
                Path(work, "package.json").write_text(data, encoding="utf-8")
            for name in files:
                Path(work, name).touch()
            if python:
                Path(work, "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
                Path(work, "tests").mkdir()
            result = subprocess.run(
                [os.environ.get("VERIFY_BASH", "bash"), "-s", "--", fail_on], cwd=work,
                input=STUBS + SCRIPT.read_text(encoding="utf-8"),
                env={**os.environ, "VERIFY_NODE_REQUIRED": required, "VERIFY_PROFILE": profile},
                capture_output=True, encoding="utf-8", timeout=15,
            )
        calls = [line[5:] for line in result.stdout.splitlines() if line.startswith("CALL ")]
        self.assertEqual(calls, expected, result.stderr)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result

    def test_no_checks(self):
        self.verify(None, [], status=1)

    def test_optional_and_required_checks(self):
        manifest = {"scripts": {"test": "ok"}}
        self.verify(manifest, ["npm run test"], required="test")
        result = self.verify(manifest, [], required="typecheck test", status=1)
        self.assertIn("Missing required check: typecheck", result.stderr)
        self.verify(manifest, [], required="typo", status=1)
        self.verify(None, ["cargo test -q"], files=["Cargo.toml"], required="test", status=1)
        manifest["scripts"]["type-check"] = "ok"
        self.verify(manifest, ["npm run type-check", "npm run test"], required="typecheck test")

    def test_ignores_non_script_names(self):
        self.verify({"description": "test", "dependencies": {"lint": "1"}}, [], status=1)

    def test_typecheck_failure_survives_later_success(self):
        manifest = {"scripts": {"test": "ok", "lint": "ok", "typecheck": "fail"}}
        calls = ["npm run lint", "npm run typecheck", "npm run test"]
        self.verify(manifest, calls)
        self.verify(manifest, calls, fail_on="npm run typecheck", status=1)

    def test_type_check_alias_and_missing_scripts(self):
        result = self.verify({"scripts": {"type-check": "ok"}}, ["npm run type-check"])
        self.assertIn("SKIP lint", result.stderr)
        self.assertIn("SKIP test", result.stderr)
        self.assertNotIn("SKIP typecheck", result.stderr)

    def test_mixed_project_keeps_first_failure(self):
        calls = ["ruff check .", "pytest -q -x", "go vet ./...", "go test ./...", "cargo test -q"]
        self.verify(None, calls, python=True, files=["go.mod", "Cargo.toml"],
                    fail_on="ruff check .", status=1)

    def test_invalid_manifest_cannot_pass_with_another_check(self):
        for manifest in ("{", {"scripts": {"test": 42}}, {"scripts": {"test": " "}}):
            with self.subTest(manifest=manifest):
                self.verify(manifest, ["cargo test -q"], files=["Cargo.toml"], status=1)

    def test_package_manager(self):
        for lock, manager in [("pnpm-lock.yaml", "pnpm"), ("yarn.lock", "yarn"),
                              ("bun.lock", "bun"), ("bun.lockb", "bun")]:
            with self.subTest(lock=lock):
                self.verify({"scripts": {"test": "ok"}}, [manager + " run test"], files=[lock])

    def test_declared_manager_and_ruff_config(self):
        pkg = {"packageManager": "pnpm@9.0.0", "scripts": {"test": "ok"}}
        self.verify(pkg, ["pnpm run test"], files=["yarn.lock"])
        self.verify(dict(pkg, packageManager="unknown@1"), [], status=1)
        for config in ("ruff.toml", ".ruff.toml"):
            self.verify(None, ["ruff check ."], files=[config])

    def test_opt_in_profiles(self):
        self.verify(None, ["bash ./gradlew test"], files=["gradlew"], profile="java")
        self.verify(None, ["bash ./mvnw test"], files=["mvnw"], profile="java")
        self.verify(None, ["bash ./gradlew lintDebug testDebugUnitTest"], profile="android")
        self.verify(None, ["flutter analyze", "flutter test"], profile="flutter",
                    fail_on="flutter analyze", status=1)
        for profile in ("java", "unknown"):
            self.verify(None, ["cargo test -q"], files=["Cargo.toml"], profile=profile, status=1)
