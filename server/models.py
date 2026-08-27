"""Typed shapes returned by the artifacts-collector tools."""
from __future__ import annotations

from pydantic import BaseModel, Field


class LibraryItemSummary(BaseModel):
    """One skill/artifact entry, as returned by list_skills / list_artifacts."""

    name: str
    description: str
    versions: list[str] = Field(description="All published versions, ascending semver order.")
    latest: str = Field(description="Highest version; what an omitted/'latest' request resolves to.")
    tags: dict[str, str] = Field(description="Named aliases (e.g. 'stable') pointing at a specific version.")


class ResolvedItem(BaseModel):
    """Fully resolved content for one version, as returned by get_skill / get_artifact."""

    name: str
    description: str
    version: str = Field(description="The exact version that was resolved and returned.")
    requested: str = Field(description="What the caller asked for: 'latest' (default), a tag, or an explicit version.")
    files: dict[str, str] = Field(description="Relative file path -> file content, for every file in that version.")
