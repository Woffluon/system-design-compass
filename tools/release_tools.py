"""Conventional Commit versioning, release discovery, and artifact staging for System Design Compass."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

if __package__:
    from .validate_repo import _iter_allowed_skill_files, _parse_yaml_mapping, fix_workspace_mirror
else:
    from validate_repo import _iter_allowed_skill_files, _parse_yaml_mapping, fix_workspace_mirror

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_REL = Path("skills/system-design-compass/SKILL.md")
MIRROR_REL = Path(".agents/skills/system-design-compass/SKILL.md")
CHANGELOG_REL = Path("CHANGELOG.md")
README_REL = Path("README.md")
LISTING_REL = Path("MARKETPLACE_LISTING.md")
CONTRACT_REL = Path("tools/release_tools.py")

SEMVER_RE = re.compile(r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)$")
TAG_RE = re.compile(r"^v\d+\.\d+\.\d+$")
CONVENTIONAL_HEADER_RE = re.compile(
    r"^(?P<type>feat|fix|perf|refactor|build|security|docs|ci|test|chore)"
    r"(?:\((?P<scope>[a-z0-9][a-z0-9._/-]*)\))?(?P<breaking>!)?:\s(?P<description>\S.*)$"
)
BREAKING_BODY_RE = re.compile(r"^BREAKING CHANGE:\s+\S", re.MULTILINE)
README_VERSION_BADGE_RE = re.compile(r"(badge/version-)\d+\.\d+\.\d+(-)")
LISTING_VERSION_RE = re.compile(r"(\*\*Version:\*\*\s*`)\d+\.\d+\.\d+(`)")
CHANGELOG_HEADING_RE = re.compile(r"^##\s+\[?(\d+\.\d+\.\d+)\]?(?:\s|$)", re.MULTILINE)
DETERMINISTIC_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def parse_skill_version(skill_text: str) -> str:
    """Extract and validate metadata.version from SKILL.md YAML frontmatter."""
    if not skill_text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = skill_text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("SKILL.md YAML frontmatter is not closed")
    meta = _parse_yaml_mapping(skill_text[4:end]).get("metadata")
    if not isinstance(meta, dict):
        raise ValueError("SKILL.md frontmatter must define a metadata mapping")
    version = str(meta.get("version", "")).strip()
    if not SEMVER_RE.fullmatch(version):
        raise ValueError(f"unsupported SKILL.md metadata.version: {version!r}")
    return version


def set_skill_version(skill_text: str, new_version: str) -> str:
    """Replace metadata.version inside SKILL.md YAML frontmatter."""
    if not SEMVER_RE.fullmatch(new_version):
        raise ValueError(f"invalid semantic version: {new_version!r}")
    updated, count = re.subn(
        r"(?m)^(\s*version:\s*[\"']?)\d+\.\d+\.\d+([\"']?\s*)$",
        rf"\g<1>{new_version}\g<2>",
        skill_text,
        count=1,
    )
    if count != 1 or parse_skill_version(updated) != new_version:
        raise ValueError("failed to update metadata.version in SKILL.md")
    return updated


def get_version_bump(message: str) -> str:
    """Determine SemVer bump ('major'|'minor'|'patch'|'none') from a Conventional Commit message."""
    header = message.splitlines()[0] if message else ""
    match = CONVENTIONAL_HEADER_RE.fullmatch(header)
    if not match:
        raise ValueError(f"invalid Conventional Commit header: {header!r}")
    if match.group("breaking") or BREAKING_BODY_RE.search(message):
        return "major"
    commit_type = match.group("type")
    scope = match.group("scope") or ""
    if scope in {"deps", "deps-dev"} and commit_type in {"build", "chore"}:
        return "none"
    if commit_type == "feat":
        return "minor"
    if commit_type in {"fix", "perf", "refactor", "build", "security"}:
        return "patch"
    return "none"


def next_version(version: str, bump: str) -> str:
    """Compute the next X.Y.Z version for a given bump type."""
    match = SEMVER_RE.fullmatch(version)
    if not match:
        raise ValueError(f"unsupported product version: {version!r}")
    major, minor, patch = int(match.group("major")), int(match.group("minor")), int(match.group("patch"))
    if bump == "major":
        return f"{major + 1}.0.0"
    if bump == "minor":
        return f"{major}.{minor + 1}.0"
    if bump == "patch":
        return f"{major}.{minor}.{patch + 1}"
    if bump == "none":
        return version
    raise ValueError(f"unknown bump type: {bump!r}")


def _git(repo_root: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proc.returncode != 0:
        raise ValueError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def _git_ok(repo_root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    return proc.returncode, proc.stdout


def check_version_sync(repo_root: Path) -> str:
    """Verify SKILL.md version matches mirror, CHANGELOG.md, README.md, and MARKETPLACE_LISTING.md."""
    skill_path = repo_root / SKILL_REL
    version = parse_skill_version(skill_path.read_text(encoding="utf-8"))

    mirror_path = repo_root / MIRROR_REL
    if mirror_path.is_file():
        mirror_ver = parse_skill_version(mirror_path.read_text(encoding="utf-8"))
        if mirror_ver != version:
            raise ValueError(f"workspace mirror version {mirror_ver} differs from SKILL.md {version}")

    changelog_path = repo_root / CHANGELOG_REL
    if changelog_path.is_file():
        versions = CHANGELOG_HEADING_RE.findall(changelog_path.read_text(encoding="utf-8"))
        if version not in versions:
            raise ValueError(f"CHANGELOG.md has no section for version {version}")

    readme_path = repo_root / README_REL
    if readme_path.is_file():
        badge = re.search(r"badge/version-(\d+\.\d+\.\d+)-", readme_path.read_text(encoding="utf-8"))
        if badge and badge.group(1) != version:
            raise ValueError(f"README.md version badge {badge.group(1)} differs from SKILL.md {version}")

    listing_path = repo_root / LISTING_REL
    if listing_path.is_file():
        listing_match = re.search(r"\*\*Version:\*\*\s*`(\d+\.\d+\.\d+)`", listing_path.read_text(encoding="utf-8"))
        if listing_match and listing_match.group(1) != version:
            raise ValueError(f"MARKETPLACE_LISTING.md version {listing_match.group(1)} differs from SKILL.md {version}")

    return version


def validated_version_history(repo_root: Path, target_sha: str) -> list[dict[str, str]]:
    """Validate Conventional Commit version progression from the first contract commit through target_sha."""
    target = _git(repo_root, "rev-parse", f"{target_sha}^{{commit}}").strip()
    commits = [line.strip() for line in _git(repo_root, "rev-list", "--reverse", "--first-parent", target).splitlines() if line.strip()]
    contract_start = None
    for sha in commits:
        rc, tree_out = _git_ok(repo_root, "ls-tree", "-r", "--name-only", sha, "--", CONTRACT_REL.as_posix())
        if rc == 0 and CONTRACT_REL.as_posix() in tree_out.splitlines():
            contract_start = sha
            break
    if not contract_start:
        return []

    history: list[dict[str, str]] = []
    seen_versions: set[str] = set()
    parent_tokens = _git(repo_root, "rev-list", "--parents", "-n", "1", contract_start).strip().split()
    has_parent = len(parent_tokens) > 1
    if has_parent:
        range_spec = f"{contract_start}^..{target}"
        contract_commits = [line.strip() for line in _git(repo_root, "rev-list", "--reverse", "--first-parent", range_spec).splitlines() if line.strip()]
    else:
        root_ver = parse_skill_version(_git(repo_root, "show", f"{contract_start}:{SKILL_REL.as_posix()}"))
        root_msg = _git(repo_root, "show", "-s", "--format=%B", contract_start)
        root_bump = get_version_bump(root_msg)
        if root_bump != "none":
            seen_versions.add(root_ver)
        history.append({"sha": contract_start, "version": root_ver, "tag": f"v{root_ver}", "bump": root_bump})
        contract_commits = [line.strip() for line in _git(repo_root, "rev-list", "--reverse", "--first-parent", f"{contract_start}..{target}").splitlines() if line.strip()]

    for sha in contract_commits:
        parent = _git(repo_root, "rev-parse", f"{sha}^").strip()
        cur_ver = parse_skill_version(_git(repo_root, "show", f"{sha}:{SKILL_REL.as_posix()}"))
        par_ver = parse_skill_version(_git(repo_root, "show", f"{parent}:{SKILL_REL.as_posix()}"))
        msg = _git(repo_root, "show", "-s", "--format=%B", sha)
        try:
            bump = get_version_bump(msg)
        except ValueError:
            changed = [
                line.strip()
                for line in _git(repo_root, "diff-tree", "--no-commit-id", "--name-only", "-r", sha).splitlines()
                if line.strip()
            ]
            touches_skill = any(
                path.startswith("skills/system-design-compass/") or path.startswith(".agents/skills/system-design-compass/")
                for path in changed
            )
            if cur_ver != par_ver or touches_skill:
                raise
            bump = "none"
        expected = next_version(par_ver, bump)
        if cur_ver != expected:
            raise ValueError(f"commit {sha} requires version {expected} ({bump}), found {cur_ver}")
        if bump != "none":
            if cur_ver in seen_versions:
                raise ValueError(f"version reused in contract history: {cur_ver}")
            seen_versions.add(cur_ver)
        history.append({"sha": sha, "version": cur_ver, "tag": f"v{cur_ver}", "bump": bump})
    return history


def validate_version(repo_root: Path, commit_sha: str = "HEAD", message: str | None = None) -> str:
    """Validate synchronized repository versions and Conventional Commit progression."""
    working_ver = check_version_sync(repo_root)
    resolved = _git(repo_root, "rev-parse", f"{commit_sha}^{{commit}}").strip()
    commit_ver = parse_skill_version(_git(repo_root, "show", f"{resolved}:{SKILL_REL.as_posix()}"))

    if message:
        bump = get_version_bump(message)
        expected = next_version(commit_ver, bump)
        if working_ver != expected:
            raise ValueError(f"working tree needs version {expected} ({bump}), found {working_ver}")
    else:
        if working_ver != commit_ver:
            raise ValueError(f"working tree version {working_ver} differs from {commit_sha} version {commit_ver}")
        validated_version_history(repo_root, resolved)

    if os.environ.get("GITHUB_REF_TYPE") == "tag":
        expected_tag = f"v{working_ver}"
        ref_name = os.environ.get("GITHUB_REF_NAME", "")
        if ref_name != expected_tag:
            raise ValueError(f"git tag {ref_name!r} must match product version {expected_tag!r}")
    return working_ver


def prepare_version(repo_root: Path, message: str, sync_mirror: bool = True) -> str:
    """Compute the next version from HEAD + Conventional Commit message and update versioned files."""
    head_ver = parse_skill_version(_git(repo_root, "show", f"HEAD:{SKILL_REL.as_posix()}"))
    bump = get_version_bump(message)
    target_ver = next_version(head_ver, bump)

    skill_path = repo_root / SKILL_REL
    skill_text = skill_path.read_text(encoding="utf-8")
    if parse_skill_version(skill_text) != target_ver:
        skill_path.write_bytes(set_skill_version(skill_text, target_ver).replace("\r\n", "\n").encode("utf-8"))

    readme_path = repo_root / README_REL
    if readme_path.is_file():
        readme_text = readme_path.read_text(encoding="utf-8")
        updated_readme = README_VERSION_BADGE_RE.sub(rf"\g<1>{target_ver}\g<2>", readme_text, count=1)
        if updated_readme != readme_text:
            readme_path.write_bytes(updated_readme.replace("\r\n", "\n").encode("utf-8"))

    listing_path = repo_root / LISTING_REL
    if listing_path.is_file():
        listing_text = listing_path.read_text(encoding="utf-8")
        updated_listing = LISTING_VERSION_RE.sub(rf"\g<1>{target_ver}\g<2>", listing_text, count=1)
        if updated_listing != listing_text:
            listing_path.write_bytes(updated_listing.replace("\r\n", "\n").encode("utf-8"))

    if sync_mirror and (repo_root / MIRROR_REL).parent.exists():
        fix_workspace_mirror(
            skill_root=repo_root / "skills" / "system-design-compass",
            workspace_skill_root=repo_root / ".agents" / "skills" / "system-design-compass",
        )
    return target_ver


def _github_get_json(url: str, token: str | None = None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "system-design-compass-release",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def discover_releases(
    repo_root: Path,
    target_sha: str,
    repository: str | None = None,
    token: str | None = None,
    bootstrap_current: bool = False,
) -> list[dict[str, str]]:
    """Discover unreleased version-bumping commits since the highest reachable semantic tag."""
    target = _git(repo_root, "rev-parse", f"{target_sha}^{{commit}}").strip()
    history = validated_version_history(repo_root, target)
    raw_tags = _git(repo_root, "tag", "--merged", target, "--list", "v*", "--sort=-version:refname").splitlines()
    tags = [t.strip() for t in raw_tags if TAG_RE.fullmatch(t.strip())]

    base_commit: str | None = None
    if tags:
        base_tag = tags[0]
        base_version = base_tag[1:]
        base_commit = _git(repo_root, "rev-list", "-n", "1", base_tag).strip()
        rc, tree_out = _git_ok(repo_root, "ls-tree", "-r", "--name-only", base_commit, "--", CONTRACT_REL.as_posix())
        has_contract = rc == 0 and CONTRACT_REL.as_posix() in tree_out.splitlines()
        if has_contract:
            tag_ver = parse_skill_version(_git(repo_root, "show", f"{base_commit}:{SKILL_REL.as_posix()}"))
            if tag_ver != base_version:
                raise ValueError(f"release base tag {base_tag} does not match SKILL.md version {tag_ver}")
        if repository:
            try:
                release = _github_get_json(f"https://api.github.com/repos/{repository}/releases/tags/{base_tag}", token)
            except urllib.error.URLError as exc:
                raise ValueError(f"base tag {base_tag} has no readable GitHub Release: {exc}") from exc
            if release.get("tag_name") != base_tag or release.get("draft") or release.get("prerelease"):
                raise ValueError(f"base release {base_tag} must be a published stable GitHub Release")

    candidates: list[dict[str, str]] = []
    for item in history:
        if item["bump"] == "none":
            continue
        if base_commit is not None:
            rc, _ = _git_ok(repo_root, "merge-base", "--is-ancestor", base_commit, item["sha"])
            if rc > 1:
                raise ValueError(f"cannot compare release base {base_commit} with {item['sha']}")
            if rc != 0 or item["sha"] == base_commit:
                continue
        candidates.append({"sha": target, "version": item["version"], "tag": item["tag"]})

    if not candidates and bootstrap_current and not tags:
        current_ver = parse_skill_version(_git(repo_root, "show", f"{target}:{SKILL_REL.as_posix()}"))
        candidates.append({"sha": target, "version": current_ver, "tag": f"v{current_ver}"})

    return [candidates[-1]] if candidates else []


def stage_release(repo_root: Path, out_dir: Path | None = None) -> tuple[Path, Path, str]:
    """Package skills/system-design-compass/ into a deterministic ZIP and SHA256SUMS manifest."""
    version = check_version_sync(repo_root)
    skill_root = repo_root / "skills" / "system-design-compass"
    target_dir = (out_dir or (repo_root / "artifacts")).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    for pattern in ("system-design-compass-*.zip", "system-design-compass-*-SHA256SUMS.txt"):
        for old_file in target_dir.glob(pattern):
            old_file.unlink()

    zip_name = f"system-design-compass-v{version}.zip"
    zip_path = target_dir / zip_name
    allowed_files = sorted(_iter_allowed_skill_files(skill_root), key=lambda p: p.relative_to(skill_root).as_posix())
    if not allowed_files:
        raise ValueError("no distributable skill files found under skills/system-design-compass")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for file_path in allowed_files:
            rel = file_path.relative_to(skill_root).as_posix()
            info = zipfile.ZipInfo(rel, date_time=DETERMINISTIC_ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            payload = file_path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            zf.writestr(info, payload)

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sums_path = target_dir / f"system-design-compass-v{version}-SHA256SUMS.txt"
    sums_path.write_bytes(f"{digest}  {zip_name}\n".encode("utf-8"))
    return zip_path, sums_path, digest


def verify_release(repo_root: Path, out_dir: Path | None = None) -> tuple[Path, str]:
    """Verify staged ZIP checksum and byte-for-byte parity with skills/system-design-compass/."""
    version = check_version_sync(repo_root)
    target_dir = (out_dir or (repo_root / "artifacts")).resolve()
    zip_name = f"system-design-compass-v{version}.zip"
    zip_path = target_dir / zip_name
    sums_path = target_dir / f"system-design-compass-v{version}-SHA256SUMS.txt"

    if not zip_path.is_file():
        raise ValueError(f"missing staged archive: {zip_path}")
    if not sums_path.is_file():
        raise ValueError(f"missing checksum manifest: {sums_path}")

    sums_line = sums_path.read_text(encoding="utf-8").strip()
    parts = sums_line.split()
    if len(parts) != 2 or parts[1] != zip_name:
        raise ValueError(f"unexpected checksum manifest entry: {sums_line!r}")
    actual_digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    if actual_digest != parts[0]:
        raise ValueError(f"checksum mismatch for {zip_name}: expected {parts[0]}, got {actual_digest}")

    skill_root = repo_root / "skills" / "system-design-compass"
    expected_bytes = {
        file_path.relative_to(skill_root).as_posix(): file_path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        for file_path in _iter_allowed_skill_files(skill_root)
    }
    with zipfile.ZipFile(zip_path, "r") as zf:
        archive_names = zf.namelist()
        if sorted(archive_names) != sorted(expected_bytes):
            raise ValueError("staged archive contents do not match skills/system-design-compass/")
        for name, expected in expected_bytes.items():
            if zf.read(name) != expected:
                raise ValueError(f"archive byte mismatch for {name}")
    return zip_path, actual_digest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ver = sub.add_parser("version", help="Validate synchronized version metadata and commit bump.")
    p_ver.add_argument("--commit-sha", default="HEAD")
    p_ver.add_argument("--message")

    p_prep = sub.add_parser("prepare-version", help="Bump SKILL.md and synced docs from a Conventional Commit message.")
    p_prep.add_argument("--message", required=True)
    p_prep.add_argument("--no-sync-mirror", action="store_true")

    p_disc = sub.add_parser("discover", help="Discover unreleased release candidate(s) for CI/Release workflows.")
    p_disc.add_argument("--target-sha", default="HEAD")
    p_disc.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY", ""))
    p_disc.add_argument("--token", default=os.environ.get("GH_TOKEN", ""))
    p_disc.add_argument("--bootstrap-current", action="store_true")

    p_stage = sub.add_parser("stage", help="Build deterministic ZIP archive and SHA256SUMS manifest.")
    p_stage.add_argument("--out-dir", type=Path)

    p_check = sub.add_parser("verify-release", help="Verify staged release archive and SHA256SUMS manifest.")
    p_check.add_argument("--out-dir", type=Path)

    args = parser.parse_args(argv)
    if args.cmd == "version":
        ver = validate_version(REPO_ROOT, commit_sha=args.commit_sha, message=args.message)
        print(f"Version validation passed: {ver}")
        return 0
    if args.cmd == "prepare-version":
        ver = prepare_version(REPO_ROOT, message=args.message, sync_mirror=not args.no_sync_mirror)
        print(f"Prepared version: {ver}")
        return 0
    if args.cmd == "discover":
        items = discover_releases(
            REPO_ROOT,
            target_sha=args.target_sha,
            repository=args.repository or None,
            token=args.token or None,
            bootstrap_current=args.bootstrap_current,
        )
        encoded = json.dumps(items, separators=(",", ":"))
        gh_out = os.environ.get("GITHUB_OUTPUT")
        if gh_out:
            with Path(gh_out).open("a", encoding="utf-8") as handle:
                handle.write(f"releases={encoded}\n")
                handle.write(f"count={len(items)}\n")
        gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if gh_summary:
            with Path(gh_summary).open("a", encoding="utf-8") as handle:
                handle.write(f"### Release discovery\nSelected {len(items)} release candidate(s) at {args.target_sha}.\n")
        if not gh_out:
            print(encoded)
        return 0
    if args.cmd == "stage":
        zip_path, _, digest = stage_release(REPO_ROOT, out_dir=args.out_dir)
        print(f"Staged {zip_path.name} ({digest})")
        return 0
    if args.cmd == "verify-release":
        zip_path, digest = verify_release(REPO_ROOT, out_dir=args.out_dir)
        print(f"Verified {zip_path.name} ({digest})")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
