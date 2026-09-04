#!/usr/bin/env python3
"""Validate agent instruction files without printing matched secret values."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path


NAMES = {
    "AGENTS.md",
    "AGENTS.override.md",
    "CLAUDE.md",
    "CLAUDE.local.md",
    "SKILL.md",
}
SKIP_DIRS = {
    ".git",
    ".idea",
    ".venv",
    ".vscode",
    "dist",
    "node_modules",
    "vendor",
}
SECRET_PATTERNS = {
    "private key": re.compile(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    "Slack webhook": re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/_-]+"),
    "GitHub token": re.compile(r"\b(?:gh[opsu]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    "assigned secret": re.compile(
        r"(?i)\b(?:api[_-]?key|password|passwd|secret|token)\b\s*[:=]\s*[\"']?(?!\$\{|<|example|redacted|replace|your[-_ ])[A-Za-z0-9+/=_-]{12,}"
    ),
}
ABSOLUTE_HOME = re.compile(r"(?:/Users/[^/\s]+|/home/[^/\s]+)(?:/[^\s)`'\"]*)?")
MARKDOWN_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
IMPORT_LINE = re.compile(r"^\s*@([^\s]+)\s*$", re.MULTILINE)


def instruction_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        relative = path.relative_to(root)
        if path.name in NAMES:
            files.append(path)
        elif path.suffix == ".md" and any(
            marker in relative.parts
            for marker in ("rules", "commands", "workflows")
        ):
            files.append(path)
    return sorted(files)


def local_target(path: Path, raw: str) -> Path | None:
    value = raw.strip().split("#", 1)[0]
    if not value or value.startswith(("#", "http://", "https://", "mailto:")):
        return None
    if value.startswith("<") and value.endswith(">"):
        value = value[1:-1]
    return (path.parent / value).resolve()


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        return None
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip().strip('"\'')
    return values


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="*", default=["."])
    parser.add_argument("--strict", action="store_true", help="fail on warnings")
    args = parser.parse_args()

    files: list[Path] = []
    for raw in args.paths:
        root = Path(raw).expanduser().resolve()
        if not root.exists():
            print(f"ERROR {root}: path does not exist")
            return 2
        files.extend(instruction_files(root))
    files = sorted(set(files))

    errors: list[str] = []
    warnings: list[str] = []
    digests: dict[str, list[Path]] = defaultdict(list)

    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            warnings.append(f"{path}: not UTF-8 text")
            continue

        lines = text.count("\n") + bool(text)
        limit = 500 if path.name == "SKILL.md" else 200
        if lines > limit:
            warnings.append(f"{path}: {lines} lines exceeds the {limit}-line review threshold")

        for label, pattern in SECRET_PATTERNS.items():
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"{path}:{line}: possible {label}; value suppressed")

        for match in ABSOLUTE_HOME.finditer(text):
            line = text.count("\n", 0, match.start()) + 1
            warnings.append(f"{path}:{line}: user-specific absolute path")

        if path.name == "SKILL.md":
            frontmatter = parse_frontmatter(text)
            if frontmatter is None:
                errors.append(f"{path}: missing or malformed YAML frontmatter")
            else:
                for key in ("name", "description"):
                    if not frontmatter.get(key):
                        errors.append(f"{path}: frontmatter requires {key}")
                if frontmatter.get("name") and path.parent.name != frontmatter["name"]:
                    warnings.append(f"{path}: skill name does not match its directory")

        if path.name == "CLAUDE.md" and (path.parent / "AGENTS.md").exists():
            if text.strip() != "@AGENTS.md":
                warnings.append(f"{path}: duplicate scope; prefer a single @AGENTS.md import")

        for raw_target in IMPORT_LINE.findall(text):
            target = local_target(path, raw_target)
            if target is not None and not target.exists():
                errors.append(f"{path}: broken import @{raw_target}")
        for raw_target in MARKDOWN_LINK.findall(text):
            target = local_target(path, raw_target)
            if target is not None and not target.exists():
                errors.append(f"{path}: broken local link {raw_target}")

        normalized = "\n".join(line.rstrip() for line in text.strip().splitlines())
        if normalized:
            digests[hashlib.sha256(normalized.encode()).hexdigest()].append(path)

    for paths in digests.values():
        if len(paths) > 1:
            warnings.append("duplicate content: " + ", ".join(str(path) for path in paths))

    for message in errors:
        print(f"ERROR {message}")
    for message in warnings:
        print(f"WARN  {message}")
    print(f"checked {len(files)} instruction files: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
