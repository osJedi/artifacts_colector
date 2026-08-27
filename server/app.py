"""Entry point: registers the artifacts-collector MCP tools and serves them over stdio."""
from __future__ import annotations

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from .library import LibraryKind, list_library, read_item
from .models import LibraryItemSummary, ResolvedItem

mcp = MCPServer("artifacts-collector")


def _register_list_tool(kind: LibraryKind, tool_name: str, label: str) -> None:
    description = (
        f"List every {kind} in the shared library: name, description, "
        "latest version and available tags/versions."
    )

    @mcp.tool(name=tool_name, title=f"List {label}", description=description)
    def _list() -> list[LibraryItemSummary]:
        return list_library(kind)


def _register_get_tool(kind: LibraryKind, tool_name: str, label: str) -> None:
    description = (
        f'Fetch the files of one {kind} by name. Defaults to the latest published version; '
        'pass "version" as a tag (e.g. "stable") or an exact version (e.g. "1.0.0") to pin an older release.'
    )

    @mcp.tool(name=tool_name, title=f"Get {label}", description=description)
    def _get(name: str, version: str | None = None) -> ResolvedItem:
        try:
            return read_item(kind, name, version)
        except ValueError as exc:
            # A tool error goes back to the model as readable text, so it can retry with a valid name/version.
            raise ToolError(str(exc)) from exc


_register_list_tool("skill", "list_skills", "skills")
_register_get_tool("skill", "get_skill", "skill")
_register_list_tool("artifact", "list_artifacts", "artifacts")
_register_get_tool("artifact", "get_artifact", "artifact")


if __name__ == "__main__":
    mcp.run()
