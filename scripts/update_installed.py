#!/usr/bin/env python3
"""Refresh a manually installed SDLC kit for OpenCode, Claude Code, or Codex.

Usage:
  python3 scripts/update_installed.py [TARGET ...] [options]

TARGET is one of: opencode, claude-code, codex, all. With no target, every
installed harness found on this machine is updated.

The script never edits harness configuration. It only copies the bundle into an
existing install location, refuses to overwrite files it did not install or that
changed since the last run, keeps a backup, and validates the result.

Install locations:
  opencode     $XDG_CONFIG_HOME/opencode/skills/sdlc-kit (default ~/.config/...)
  claude-code  $CLAUDE_CONFIG_DIR (default ~/.claude)
  codex        ~/.agents

Options:
  --dry-run           report what would change, write nothing
  --force             overwrite files changed since install or not in the manifest
  -h, --help          show this help
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

SKILL_NAMES = (
    "sdlc-define",
    "sdlc-assess",
    "sdlc-strategize",
    "sdlc-execute",
    "sdlc-verify",
    "sdlc-status",
)
BUNDLE_DIRS = ("skills", "contracts", "adapters")
MANIFEST_SCHEMA = 2
MANIFEST_NAME = "INSTALLATION.json"
SHARED_MANIFEST_NAME = ".sdlc-kit-install.json"


@dataclass
class Target:
    name: str
    root: Path
    manifest_name: str
    include_readme: bool = False
    include_scripts: bool = False
    detected: bool = False

    @property
    def manifest_path(self) -> Path:
        return self.root / self.manifest_name


@dataclass
class Result:
    target: str
    root: Path
    action: str  # updated | up-to-date | installed | refused | failed | skipped
    added: int = 0
    changed: int = 0
    unchanged: int = 0
    removed: int = 0
    backup: Path | None = None
    conflicts: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def _home() -> Path:
    return Path(os.environ.get("HOME", str(Path.home()))).expanduser()


def _xdg(env: str, default: str) -> Path:
    value = os.environ.get(env)
    return Path(value).expanduser() if value else _home() / default


def discover_targets() -> dict:
    home = _home()
    opencode_root = _xdg("XDG_CONFIG_HOME", ".config") / "opencode" / "skills" / "sdlc-kit"
    claude_root = Path(os.environ.get("CLAUDE_CONFIG_DIR", home / ".claude")).expanduser()
    codex_root = home / ".agents"

    targets = {
        "opencode": Target(
            name="opencode",
            root=opencode_root,
            manifest_name=MANIFEST_NAME,
            include_readme=True,
            include_scripts=True,
            detected=(_xdg("XDG_CONFIG_HOME", ".config") / "opencode").is_dir(),
        ),
        "claude-code": Target(
            name="claude-code",
            root=claude_root,
            manifest_name=SHARED_MANIFEST_NAME,
            detected=claude_root.is_dir() or shutil.which("claude") is not None,
        ),
        "codex": Target(
            name="codex",
            root=codex_root,
            manifest_name=SHARED_MANIFEST_NAME,
            detected=codex_root.is_dir() or (home / ".codex").is_dir()
            or shutil.which("codex") is not None,
        ),
    }
    return targets


def bundle_files(source: Path, target: Target) -> dict:
    """Map destination-relative paths to source paths for one target."""
    if not source.is_dir():
        raise SystemExit(f"error: source bundle not found: {source}")

    files = {}
    for directory in ("contracts", "adapters"):
        for path in sorted((source / directory).glob("*.md")):
            files[path.relative_to(source).as_posix()] = path
    for name in SKILL_NAMES:
        base = source / "skills" / name
        if not base.is_dir():
            raise SystemExit(f"error: source bundle lacks skills/{name}")
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            if "__pycache__" in path.parts or path.name in (".DS_Store",):
                continue
            files[path.relative_to(source).as_posix()] = path
    if target.include_readme:
        files["README.md"] = source / "README.md"
    if target.include_scripts:
        validator = source / "scripts" / "validate_kit.py"
        if validator.is_file():
            files["scripts/validate_kit.py"] = validator
    return files


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _source_revision(source: Path) -> str:
    try:
        head = subprocess.run(
            ["git", "-C", str(source), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", str(source), "status", "--porcelain"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return f"{head}{'-dirty' if dirty else ''}"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _looks_like_kit(root: Path, files: dict) -> bool:
    """True when root already holds this kit layout, so it can be adopted.

    Adoption only covers the bundle paths themselves; unrelated files beside
    them are never read or written.
    """
    required = [rel for rel in files if rel.startswith(("skills/", "contracts/", "adapters/"))]
    return all((root / rel).is_file() for rel in required)


def _preflight(target: Target, files: dict, owned: dict, force: bool):
    """Return (conflicts, stale) before any write."""
    conflicts = []
    stale = [rel for rel in owned if rel not in files]

    for rel in sorted(files):
        dest = target.root / rel
        parent = dest.parent
        while parent != target.root and parent != parent.parent:
            if parent.is_symlink():
                conflicts.append((rel, f"parent is a symlink: {parent}"))
                break
            if parent.exists() and not parent.is_dir():
                conflicts.append((rel, f"parent is not a directory: {parent}"))
                break
            parent = parent.parent
        if dest.is_symlink():
            conflicts.append((rel, "destination is a symlink"))
        elif dest.is_dir():
            conflicts.append((rel, "destination is a directory"))
        elif dest.exists():
            if rel not in owned and not force:
                conflicts.append((rel, "exists and is not managed by this script"))
            elif rel in owned and sha256(dest) != owned[rel] and not force:
                conflicts.append((rel, "changed since the last update"))

    for rel in stale:
        dest = target.root / rel
        if dest.is_symlink():
            conflicts.append((rel, "stale entry is a symlink"))
        elif dest.exists() and sha256(dest) != owned.get(rel) and not force:
            conflicts.append((rel, "stale entry changed since the last update"))

    if target.name == "opencode" and target.root.parent.is_dir():
        for sibling in sorted(target.root.parent.glob("sdlc-*")):
            if sibling != target.root:
                conflicts.append(
                    (sibling.name, "duplicate skill source alongside the installed bundle")
                )
    return conflicts, stale


def _backup(target: Target, owned: dict, stale: list) -> Path | None:
    existing = [rel for rel in list(owned) + stale if (target.root / rel).is_file()]
    if not existing:
        return None
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = _xdg("XDG_STATE_HOME", ".local/state") / "sdlc-kit" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    archive = backup_dir / f"{target.name}-{stamp}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        for rel in sorted(set(existing)):
            tar.add(target.root / rel, arcname=rel)
    return archive


def _write_atomic(dest: Path, data: bytes) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp = tempfile.mkstemp(dir=dest.parent, prefix=".sdlc-kit-")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, dest)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _prune_empty(target: Target, stale: list) -> None:
    tops = set()
    for rel in stale:
        path = target.root / rel
        top = target.root / Path(rel).parts[0]
        tops.add(top)
        if path.exists():
            try:
                path.unlink()
            except OSError:
                pass
    for top in sorted(tops, key=lambda p: len(p.parts), reverse=True):
        if not top.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(top, topdown=False):
            current = Path(dirpath)
            if current != top and not any(current.iterdir()):
                try:
                    current.rmdir()
                except OSError:
                    pass


def _restore(archive: Path, target: Target) -> None:
    with tarfile.open(archive, "r:gz") as tar:
        if hasattr(tarfile, "data_filter"):
            tar.extractall(target.root, filter="data")
        else:  # Python < 3.12
            tar.extractall(target.root)


def _validate(source: Path, root: Path) -> tuple:
    validator = source / "scripts" / "validate_kit.py"
    if not validator.is_file():
        return True, "validator not found; skipped"
    proc = subprocess.run(
        [sys.executable, str(validator), str(root)],
        capture_output=True, text=True,
    )
    if proc.returncode == 0:
        return True, "valid"
    details = (proc.stdout + proc.stderr).strip().splitlines()
    return False, "; ".join(details[:5]) or f"exit {proc.returncode}"


def update_target(
    target: Target,
    source: Path,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> Result:
    result = Result(target=target.name, root=target.root, action="skipped")

    files = bundle_files(source, target)
    source_hashes = {rel: sha256(path) for rel, path in files.items()}
    manifest = load_manifest(target.manifest_path)
    previous_hashes = manifest.get("files_sha256") or {}
    if not isinstance(previous_hashes, dict):
        previous_hashes = {}
    adopted = False
    if not previous_hashes and _looks_like_kit(target.root, files):
        previous_hashes = {
            rel: sha256(target.root / rel)
            for rel in files
            if (target.root / rel).is_file()
        }
        adopted = True
    already = bool(manifest.get("files_sha256"))
    conflicts, stale = _preflight(target, files, previous_hashes, force)
    if conflicts:
        result.conflicts = conflicts
        result.action = "refused"
        return result

    added = [rel for rel in files if not (target.root / rel).exists()]
    changed = [
        rel for rel in files
        if (target.root / rel).exists() and sha256(target.root / rel) != source_hashes[rel]
    ]
    unchanged = len(files) - len(added) - len(changed)
    no_op = not added and not changed and not stale and already

    result.added = len(added)
    result.changed = len(changed)
    result.unchanged = unchanged
    result.removed = len(stale)
    result.action = (
        "up-to-date" if no_op
        else "adopted" if adopted and not already
        else "updated" if already
        else "installed"
    )

    if dry_run:
        return result
    if no_op:
        return result

    archive = _backup(target, previous_hashes, stale)
    result.backup = archive

    failures = []
    for rel in sorted(files):
        dest = target.root / rel
        try:
            if dest.is_file() and not dest.is_symlink() and sha256(dest) == source_hashes[rel]:
                continue
            _write_atomic(dest, files[rel].read_bytes())
        except OSError as exc:
            failures.append(f"{rel}: {exc}")
    _prune_empty(target, stale)

    if failures:
        result.errors = failures
        result.action = "failed"
        if archive is not None:
            _restore(archive, target)
        return result

    manifest_data = {
        "schema_version": MANIFEST_SCHEMA,
        "target": target.name,
        "installed_at": manifest.get("installed_at") or _now(),
        "updated_at": _now(),
        "source": str(source),
        "source_revision": _source_revision(source),
        "files_sha256": source_hashes,
    }
    try:
        _write_atomic(
            target.manifest_path,
            (json.dumps(manifest_data, indent=2) + "\n").encode("utf-8"),
        )
    except OSError as exc:
        result.errors.append(f"manifest: {exc}")
        result.action = "failed"
        if archive is not None:
            _restore(archive, target)
        return result

    ok, message = _validate(source, target.root)
    if not ok:
        result.errors.append(f"validation failed: {message}")
        result.action = "failed"
        if archive is not None:
            for rel in files:
                path = target.root / rel
                if path.is_file():
                    path.unlink()
            _restore(archive, target)
        return result
    return result


def _print_result(result: Result, verbose: bool) -> None:
    label = result.action
    detail = (
        f"{result.added} added, {result.changed} changed, "
        f"{result.removed} removed, {result.unchanged} unchanged"
    )
    print(f"{result.target:<12} {label:<11} {result.root}")
    if verbose and result.action not in ("skipped", "refused"):
        print(f"{'':<12} {detail}")
    if result.backup is not None:
        print(f"{'':<12} backup: {result.backup}")
    for rel, why in result.conflicts[:10]:
        print(f"{'':<12} conflict: {rel}: {why}")
    if len(result.conflicts) > 10:
        print(f"{'':<12} ... {len(result.conflicts) - 10} more conflicts")
    for error in result.errors:
        print(f"{'':<12} error: {error}")


def _has_install(target: Target) -> bool:
    manifest = load_manifest(target.manifest_path)
    if manifest.get("files_sha256"):
        return True
    return all(
        (target.root / "skills" / name / "SKILL.md").is_file() for name in SKILL_NAMES
    )


def main(argv: list) -> int:
    parser = argparse.ArgumentParser(
        description="Refresh a manually installed SDLC kit.",
        usage="update_installed.py [opencode|claude-code|codex|all ...] [options]",
    )
    parser.add_argument("targets", nargs="*", help="targets to update; default is auto-detect")
    parser.add_argument("--dry-run", action="store_true", help="write nothing")
    parser.add_argument("--force", action="store_true", help="overwrite changed or unmanaged files")
    args = parser.parse_args(argv[1:])

    source = Path(__file__).resolve().parent.parent
    targets = discover_targets()

    requested = args.targets
    if requested:
        if "all" in requested:
            selected = list(targets.values())
        else:
            unknown = [name for name in requested if name not in targets]
            if unknown:
                parser.error(f"unknown target(s): {', '.join(unknown)}")
            selected = [targets[name] for name in dict.fromkeys(requested)]
    else:
        selected = [
            target for target in targets.values()
            if target.detected and _has_install(target)
        ]
        if not selected:
            parser.error(
                "no installed harness found; name a target to install "
                f"({', '.join(targets)})"
            )

    failures = 0
    for target in selected:
        result = update_target(
            target,
            source,
            dry_run=args.dry_run,
            force=args.force,
        )
        _print_result(result, verbose=True)
        if result.action in ("refused", "failed"):
            failures += 1

    if args.dry_run:
        print("dry run: no files written")

    if not requested:
        for target in targets.values():
            if target.detected and target not in selected:
                print(
                    f"{target.name:<12} not installed  {target.root}\n"
                    f"{'':<12} run with target name to install"
                )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
