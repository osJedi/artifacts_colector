"""Scans content/ on disk and resolves skill/artifact versions and tags.

Path-safety rule: a `name`/`version` coming from a tool call is only ever used to
build a filesystem path after it has been checked for exact membership in a list
produced by scanning a trusted directory (`Path.iterdir()`). That rules out path
traversal via values like "../../etc": such a name simply never matches and is
rejected before any path is built with it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from packaging.version import InvalidVersion, Version
from pydantic import BaseModel, Field

from .models import LibraryItemSummary, ResolvedItem

LibraryKind = Literal["skill", "artifact"]

# content/ lives next to this package (server/library.py -> ../content).
CONTENT_ROOT = Path(__file__).resolve().parent.parent / "content"


class _Manifest(BaseModel):
    description: str
    # Named aliases (e.g. "stable") pointing at a specific published version.
    tags: dict[str, str] = Field(default_factory=dict)


def _kind_dir(kind: LibraryKind) -> Path:
    return CONTENT_ROOT / ("skills" if kind == "skill" else "artifacts")


def _list_dir_names(directory: Path) -> list[str]:
    if not directory.is_dir():
        return []
    return sorted(p.name for p in directory.iterdir() if p.is_dir())


def _read_manifest(item_dir: Path) -> _Manifest:
    raw = (item_dir / "manifest.json").read_text(encoding="utf-8")
    return _Manifest.model_validate(json.loads(raw))


def _list_versions(item_dir: Path) -> list[str]:
    parsed: list[tuple[Version, str]] = []
    for name in _list_dir_names(item_dir / "versions"):
        try:
            parsed.append((Version(name), name))
        except InvalidVersion:
            continue
    parsed.sort(key=lambda pair: pair[0])
    return [name for _, name in parsed]


def _item_dir_for(kind: LibraryKind, name: str) -> Path:
    """Resolve `name` to a content directory, or raise if it isn't a real entry."""
    directory = _kind_dir(kind)
    available = _list_dir_names(directory)
    if name not in available:
        raise ValueError(f'unknown {kind} "{name}". Available: {", ".join(available) or "(none)"}')
    return directory / name


def _resolve_version(versions: list[str], tags: dict[str, str], requested: str | None) -> str:
    """Same safety rule as `_item_dir_for`: the result is always a member of `versions`."""
    if not versions:
        raise ValueError("no versions have been published yet")
    target = versions[-1] if not requested or requested == "latest" else tags.get(requested, requested)
    if target not in versions:
        known = ", ".join([*versions, *tags.keys(), "latest"])
        raise ValueError(f'unknown version or tag "{requested}". Known values: {known}')
    return target


def _read_files_recursive(directory: Path, base_dir: Path) -> dict[str, str]:
    files: dict[str, str] = {}
    for entry in sorted(directory.iterdir()):
        if entry.is_dir():
            files.update(_read_files_recursive(entry, base_dir))
        else:
            files[str(entry.relative_to(base_dir))] = entry.read_text(encoding="utf-8")
    return files


def list_library(kind: LibraryKind) -> list[LibraryItemSummary]:
    """List every skill or artifact in the library, with description, versions and tags."""
    directory = _kind_dir(kind)
    summaries: list[LibraryItemSummary] = []
    for name in _list_dir_names(directory):
        item_dir = directory / name
        manifest = _read_manifest(item_dir)
        versions = _list_versions(item_dir)
        summaries.append(
            LibraryItemSummary(
                name=name,
                description=manifest.description,
                versions=versions,
                latest=versions[-1] if versions else "",
                tags=manifest.tags,
            )
        )
    return summaries


def read_item(kind: LibraryKind, name: str, requested: str | None = None) -> ResolvedItem:
    """Read one resolved version of a skill/artifact.

    Defaults to the latest published version; pass a tag (e.g. "stable") or an
    exact version (e.g. "1.0.0") to pin an older release.
    """
    item_dir = _item_dir_for(kind, name)
    manifest = _read_manifest(item_dir)
    versions = _list_versions(item_dir)
    version = _resolve_version(versions, manifest.tags, requested)
    version_dir = item_dir / "versions" / version
    files = _read_files_recursive(version_dir, version_dir)
    return ResolvedItem(
        name=name,
        description=manifest.description,
        version=version,
        requested=requested or "latest",
        files=files,
    )
