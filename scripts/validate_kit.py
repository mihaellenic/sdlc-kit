#!/usr/bin/env python3
"""Read-only structural validator for the portable SDLC kit.

Usage: python3 scripts/validate_kit.py [root]

Exits 0 when the kit is valid and 1 when diagnostics are reported. When root is
omitted it is the repository containing this script, never the caller's cwd.
Only distributed content (README.md, the six sdlc-* folders under skills/,
contracts/, adapters/) is checked; unrelated sibling skills are ignored; archived sources, plans, docs, tests, and scripts are out of scope.
Diagnostics are "<relative posix path>: <message>", sorted and de-duplicated.
Symlinks that resolve outside the root, and dangling or cyclic symlinks, are
reported and never read.

Known limits: a small frontmatter grammar (simple 'key: value' lines; plain
scalars with ': ' or a risky first character are rejected, quoted ones pass),
fragment anchors ('#heading') are not checked, link paths containing ')' are
not parsed, the prohibited-term list is narrower than a manual scan (for
example no 'constitution' or '.specify'), and no parser is expanded to fix
these. Symlink tests are skipped on platforms without POSIX symlinks.
"""

import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

SKILLS = (
    "sdlc-define",
    "sdlc-assess",
    "sdlc-strategize",
    "sdlc-execute",
    "sdlc-verify",
    "sdlc-status",
)
CONTRACTS = ("lifecycle", "artifacts", "safety", "model-selection")
ADAPTERS = ("generic", "opencode", "claude-code", "codex")

DISTRIBUTED_DIRS = ("skills", "contracts", "adapters")
DISTRIBUTED_FILES = ("README.md",)

# Distributed content must stay project-neutral and framework-independent.
PROHIBITED = (
    (
        "prohibited project identifier",
        re.compile(r"mcpaas", re.IGNORECASE),
    ),
    (
        "prohibited specialist name",
        re.compile(
            r"\b(?:system-architect|frontend-engineer|backend-engineer|"
            r"mcp-engineer|crawler-engineer|library-engineer|"
            r"package-specialist)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "prohibited framework reference",
        re.compile(
            r"speckit|spec-kit|openspec|\bbmad\b|superpowers|taskmaster",
            re.IGNORECASE,
        ),
    ),
)

_FENCE = re.compile(r"^\s*(```|~~~).*?^\s*\1[^\n]*$", re.MULTILINE | re.DOTALL)
_INLINE_CODE = re.compile(r"`[^`\n]*`")
_INLINE_LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]*>|[^)\s]+)(?:\s+[^)]*)?\)")
_REF_DEF = re.compile(r"^ {0,3}\[[^\]\n]+\]:\s*(<[^>\n]*>|\S+)", re.MULTILINE)
_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_PLAIN_BAD_START = "|>[{&*!%@`"


def _inside(path: Path, real_root: Path) -> bool:
    return path == real_root or real_root in path.parents


def _resolve(path: Path):
    """Resolve without following into an exception; None when unresolvable.

    Older Python versions raise RuntimeError on symlink loops and OSError on
    other filesystem problems; newer ones return a path. Both are handled.
    """
    try:
        return path.resolve()
    except (RuntimeError, OSError):
        return None


def _broken_link(path: Path, resolved) -> bool:
    """True for a symlink whose target is missing or part of a loop."""
    if not path.is_symlink():
        return False
    if resolved is None:
        return True
    try:
        os.stat(path)
    except OSError:
        return True
    return False


def _exists(path: Path) -> bool:
    try:
        return path.exists()
    except (RuntimeError, OSError):
        return False


def _read(path: Path, rel: str, errors: set):
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        errors.add(f"{rel}: not valid UTF-8")
    except OSError:
        errors.add(f"{rel}: unreadable")
    return None


def _parse_frontmatter(text: str):
    """Return (fields, problems) or (None, None) when no frontmatter exists."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, None
    fields, problems = {}, []
    flagged = False
    for line in lines[1:]:
        if line.strip() == "---":
            return fields, problems
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if not flagged:
                problems.append("frontmatter must use simple 'key: value' lines")
                flagged = True
            continue
        key, sep, value = line.partition(":")
        if not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", key.strip()):
            problems.append("frontmatter must use simple 'key: value' lines")
            flagged = True
            continue
        key, value = key.strip(), value.strip()
        flagged = False
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        elif value and (value[0] in _PLAIN_BAD_START or ": " in value):
            fields[key] = None
            flagged = True
            continue
        fields[key] = value if value else None
        if not value:
            flagged = True
    return None, None  # unterminated frontmatter


def _check_skill(root: Path, name: str, errors: set) -> None:
    rel = f"skills/{name}/SKILL.md"
    path = root / rel
    if not path.is_file():
        errors.add(f"{rel}: missing required file")
        return
    resolved = _resolve(path)
    if resolved is None or not _inside(resolved, root.resolve()):
        return  # any symlinked ancestor escaping the root; reported by the walk, never read
    text = _read(path, rel, errors)
    if text is None:
        return
    fields, problems = _parse_frontmatter(text)
    if fields is None:
        errors.add(f"{rel}: missing frontmatter")
        return
    for problem in problems:
        errors.add(f"{rel}: {problem}")
    for key in ("name", "description"):
        if key not in fields:
            errors.add(f"{rel}: missing frontmatter field '{key}'")
        elif fields[key] is None:
            errors.add(f"{rel}: frontmatter field '{key}' must be a simple scalar")
    name_value = fields.get("name")
    if name_value is not None and name_value != name:
        errors.add(f"{rel}: name '{name_value}' does not match directory '{name}'")
    desc = fields.get("description")
    if desc is not None and not desc.startswith("Use when"):
        errors.add(f"{rel}: description must start with 'Use when'")


def _link_targets(text: str):
    text = _FENCE.sub("", text)
    text = _INLINE_CODE.sub("", text)
    for match in _INLINE_LINK.finditer(text):
        yield match.group(1)
    for match in _REF_DEF.finditer(text):
        yield match.group(1)


def _check_references(root: Path, real_root: Path, path: Path, rel: str,
                      text: str, errors: set) -> None:
    for raw in _link_targets(text):
        target = raw[1:-1] if raw.startswith("<") else raw
        if not target or target.startswith("#") or _SCHEME.match(target):
            continue
        local = unquote(re.split(r"[#?]", target, maxsplit=1)[0])
        if not local:
            continue
        if local.startswith("/") or "\\" in local:
            errors.add(f"{rel}: reference escapes kit '{target}'")
            continue
        joined = os.path.normpath(os.path.join(os.path.dirname(rel), local))
        if joined == ".." or joined.startswith("../"):
            errors.add(f"{rel}: reference escapes kit '{target}'")
            continue
        resolved = _resolve(root / joined)
        if resolved is not None and not _inside(resolved, real_root):
            errors.add(f"{rel}: reference escapes kit '{target}'")
        elif resolved is None or not _exists(resolved):
            errors.add(f"{rel}: unresolved local reference '{target}'")


def _scan_bases(root: Path):
    """Yield (label, directory) pairs the distributed scan owns.

    Inside skills/ only the six owned sdlc-* folders are scanned, so unrelated
    sibling skills (local, or symlinked elsewhere) are neither read nor
    reported. A symlinked skills/ root and symlinked owned folders are still
    detected by the walk's symlink checks.
    """
    for top in DISTRIBUTED_DIRS:
        if top != "skills":
            yield top, root / top
            continue
        base = root / top
        if base.is_symlink() or not base.is_dir():
            yield top, base
            continue
        for name in SKILLS:
            yield f"{top}/{name}", base / name


def _check_distributed(root: Path, errors: set) -> None:
    real_root = root.resolve()
    files = []
    for name in DISTRIBUTED_FILES:
        files.append(root / name)
    for top, base in _scan_bases(root):
        if base.is_symlink():
            base_real = _resolve(base)
            if base_real is not None and not _inside(base_real, real_root):
                errors.add(f"{top}: symlink escapes kit")
                continue
            if _broken_link(base, base_real):
                errors.add(f"{top}: dangling or cyclic symlink")
                continue
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
            dirnames.sort()
            for d in list(dirnames):
                dpath = Path(dirpath) / d
                if dpath.is_symlink():
                    dirnames.remove(d)
                    d_real = _resolve(dpath)
                    d_rel = dpath.relative_to(root).as_posix()
                    if d_real is not None and not _inside(d_real, real_root):
                        errors.add(f"{d_rel}: symlink escapes kit")
                    elif _broken_link(dpath, d_real):
                        errors.add(f"{d_rel}: dangling or cyclic symlink")
            for f in sorted(filenames):
                files.append(Path(dirpath) / f)
    for path in files:
        if not (path.is_file() or path.is_symlink()):
            continue
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            real = _resolve(path)
            if real is not None and not _inside(real, real_root):
                errors.add(f"{rel}: symlink escapes kit")
                continue
            if _broken_link(path, real):
                errors.add(f"{rel}: dangling or cyclic symlink")
                continue
        if not path.is_file():
            continue
        text = _read(path, rel, errors)
        if text is None:
            continue
        for message, pattern in PROHIBITED:
            if pattern.search(text):
                errors.add(f"{rel}: {message}")
        if path.suffix.lower() == ".md":
            _check_references(root, real_root, path, rel, text, errors)


def validate(root: Path) -> list:
    """Return sorted, de-duplicated diagnostics for the kit rooted at root."""
    root = Path(root)
    errors: set = set()
    if not root.is_dir():
        return [".: root is not a directory"]
    for name in SKILLS:
        _check_skill(root, name, errors)
    for name in CONTRACTS:
        if not (root / "contracts" / f"{name}.md").is_file():
            errors.add(f"contracts/{name}.md: missing required file")
    for name in ADAPTERS:
        if not (root / "adapters" / f"{name}.md").is_file():
            errors.add(f"adapters/{name}.md: missing required file")
    _check_distributed(root, errors)
    return sorted(errors)


def main(argv: list) -> int:
    if len(argv) > 2:
        print("usage: validate_kit.py [root]", file=sys.stderr)
        return 2
    root = Path(argv[1]) if len(argv) == 2 else Path(__file__).resolve().parent.parent
    errors = validate(root)
    for line in errors:
        print(line)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
