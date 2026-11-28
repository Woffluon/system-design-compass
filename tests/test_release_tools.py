"""Unit tests for Conventional Commit versioning, discovery, and release packaging."""

from __future__ import annotations

import hashlib
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools import release_tools
from tools.validate_repo import fix_workspace_mirror


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return proc.stdout.strip()


def _init_sample_repo(root: Path, version: str = "1.2.0") -> None:
    _git(root, "init")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test User")
    skill_dir = root / "skills" / "system-design-compass"
    (skill_dir / "references").mkdir(parents=True)
    (skill_dir / "agents").mkdir(parents=True)
    (skill_dir / "scripts").mkdir(parents=True)
    (root / "tools").mkdir(parents=True)

    (skill_dir / "SKILL.md").write_text(
        f"---\nname: system-design-compass\ndescription: Arch skill.\nlicense: MIT\nmetadata:\n  version: \"{version}\"\n---\n\n# Compass\n",
        encoding="utf-8",
        newline="\n",
    )
    (skill_dir / "references" / "design.md").write_text("# Design\n\n## Guide\n\nBody.\n", encoding="utf-8", newline="\n")
    (skill_dir / "agents" / "openai.yaml").write_text('interface:\n  default_prompt: "$system-design-compass"\n', encoding="utf-8", newline="\n")
    (skill_dir / "scripts" / "capacity_check.py").write_text("print(1)\n", encoding="utf-8", newline="\n")
    (root / "CHANGELOG.md").write_text(f"# Changelog\n\n## [{version}]\n\n- Initial\n", encoding="utf-8", newline="\n")
    (root / "README.md").write_text(f"![v](https://img.shields.io/badge/version-{version}-0f172a)\n", encoding="utf-8", newline="\n")
    (root / "MARKETPLACE_LISTING.md").write_text(f"- **Version:** `{version}`\n", encoding="utf-8", newline="\n")
    (root / "tools" / "release_tools.py").write_text("# contract marker\n", encoding="utf-8", newline="\n")
    fix_workspace_mirror(skill_dir, root / ".agents" / "skills" / "system-design-compass")
    _git(root, "add", ".")
    _git(root, "commit", "-m", "chore: initialize release contract")


class ReleaseToolsTests(unittest.TestCase):
    def test_conventional_commit_bumps_and_next_version(self) -> None:
        self.assertEqual(release_tools.get_version_bump("feat(skill): add mode"), "minor")
        self.assertEqual(release_tools.get_version_bump("fix: guard timeout"), "patch")
        self.assertEqual(release_tools.get_version_bump("feat!: drop legacy format"), "major")
        self.assertEqual(release_tools.get_version_bump("feat: change\n\nBREAKING CHANGE: API"), "major")
        self.assertEqual(release_tools.get_version_bump("docs(readme): clean wording"), "none")
        self.assertEqual(release_tools.get_version_bump("chore(deps): bump pin"), "none")

        self.assertEqual(release_tools.next_version("1.2.0", "major"), "2.0.0")
        self.assertEqual(release_tools.next_version("1.2.0", "minor"), "1.3.0")
        self.assertEqual(release_tools.next_version("1.2.0", "patch"), "1.2.1")
        self.assertEqual(release_tools.next_version("1.2.0", "none"), "1.2.0")

        with self.assertRaises(ValueError):
            release_tools.get_version_bump("bad commit message")

    def test_prepare_version_syncs_skill_mirror_readme_and_listing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _init_sample_repo(root, "1.2.0")
            new_ver = release_tools.prepare_version(root, "feat(skill): add chaos rubric")
            self.assertEqual(new_ver, "1.3.0")
            (root / "CHANGELOG.md").write_text("# Changelog\n\n## [1.3.0]\n\n- Added\n", encoding="utf-8", newline="\n")
            self.assertEqual(
                release_tools.validate_version(root, commit_sha="HEAD", message="feat(skill): add chaos rubric"),
                "1.3.0",
            )
            self.assertIn("1.3.0", (root / ".agents/skills/system-design-compass/SKILL.md").read_text(encoding="utf-8"))
            self.assertIn("badge/version-1.3.0-", (root / "README.md").read_text(encoding="utf-8"))
            self.assertIn("`1.3.0`", (root / "MARKETPLACE_LISTING.md").read_text(encoding="utf-8"))

    def test_stage_and_verify_release_detects_tampering(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _init_sample_repo(root, "1.2.0")
            out_dir = root / "artifacts"
            zip_path, sums_path, digest = release_tools.stage_release(root, out_dir=out_dir)
            self.assertEqual(zip_path.name, "system-design-compass-v1.2.0.zip")
            self.assertEqual(hashlib.sha256(zip_path.read_bytes()).hexdigest(), digest)
            _, verified_digest = release_tools.verify_release(root, out_dir=out_dir)
            self.assertEqual(verified_digest, digest)

            with zipfile.ZipFile(zip_path, "r") as zf:
                self.assertIn("SKILL.md", zf.namelist())
                self.assertNotIn("scripts/__pycache__/capacity_check.cpython-312.pyc", zf.namelist())

            sums_path.write_text(f"{'0' * 64}  {zip_path.name}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                release_tools.verify_release(root, out_dir=out_dir)

    def test_discover_and_history_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _init_sample_repo(root, "1.2.0")
            self.assertEqual(release_tools.discover_releases(root, "HEAD"), [])
            self.assertEqual(
                release_tools.discover_releases(root, "HEAD", bootstrap_current=True),
                [{"sha": _git(root, "rev-parse", "HEAD"), "version": "1.2.0", "tag": "v1.2.0"}],
            )

            release_tools.prepare_version(root, "fix: patch edge case")
            (root / "CHANGELOG.md").write_text("# Changelog\n\n## [1.2.1]\n\n- Fixed\n", encoding="utf-8", newline="\n")
            _git(root, "add", ".")
            _git(root, "commit", "-m", "fix: patch edge case")

            discovered = release_tools.discover_releases(root, "HEAD")
            self.assertEqual(len(discovered), 1)
            self.assertEqual(discovered[0]["tag"], "v1.2.1")
            self.assertEqual(release_tools.validate_version(root, commit_sha="HEAD"), "1.2.1")

            # Non-conventional doc-only commits (e.g. GitHub Web UI edits) do not break history.
            (root / "README.md").write_text(
                "![v](https://img.shields.io/badge/version-1.2.1-0f172a)\n\nUpdated.\n",
                encoding="utf-8",
                newline="\n",
            )
            _git(root, "add", "README.md")
            _git(root, "commit", "-m", "Update README.md")
            self.assertEqual(release_tools.validate_version(root, commit_sha="HEAD"), "1.2.1")

            # Non-conventional commits touching skills/ are still rejected.
            (root / "skills" / "system-design-compass" / "references" / "design.md").write_text(
                "# Design\n\n## Guide\n\nChanged.\n",
                encoding="utf-8",
                newline="\n",
            )
            _git(root, "add", "skills/system-design-compass/references/design.md")
            _git(root, "commit", "-m", "Edit skill directly")
            with self.assertRaises(ValueError):
                release_tools.validate_version(root, commit_sha="HEAD")


if __name__ == "__main__":
    unittest.main()
