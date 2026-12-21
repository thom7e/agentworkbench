"""MCP server for AgentWorkbench: exposes the HTTP API as tools.

Optional and separate from the app. Configure with AWB_URL and AWB_TOKEN.
"""
import os

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("agentworkbench")
_client = None


def client() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(
            base_url=os.environ["AWB_URL"].rstrip("/"),
            headers={"Authorization": f"Bearer {os.environ['AWB_TOKEN']}"},
            timeout=20,
        )
    return _client


def call(method: str, path: str, **kw) -> str:
    r = client().request(method, path, **kw)
    r.raise_for_status()
    return r.text


@mcp.tool()
def overview() -> str:
    """List all projects: slug, status, open tasks, name, hosting (tab separated)."""
    return call("GET", "/api/overview")


@mcp.tool()
def briefing(project: str) -> str:
    """Short Markdown briefing for one project: pinned notes, open tasks, log. Read it before you start."""
    return call("GET", f"/api/projects/{project}")


@mcp.tool()
def open_tasks(project: str = "", prio: int = 3, status: str = "open") -> str:
    """Tasks across projects, most urgent first. prio is the lowest priority to include (1 urgent, 2 normal, 3 all). status: open, done or all."""
    params = {"prio": prio, "status": status}
    if project:
        params["project"] = project
    return call("GET", "/api/todos", params=params)


@mcp.tool()
def add_task(project: str, text: str, prio: int = 2, short: str = "", idea: bool = False) -> str:
    """Add a task (or an idea) to a project. prio: 1 urgent, 2 normal, 3 someday. Returns the new id."""
    body = {"text": text, "prio": prio, "kind": "idee" if idea else "todo"}
    if short:
        body["short"] = short
    return call("POST", f"/api/projects/{project}/todos", json=body)


@mcp.tool()
def complete_task(task_id: int) -> str:
    """Tick off a task by its id (the number in the briefing, e.g. #42)."""
    return call("POST", f"/api/todos/{task_id}/done")


@mcp.tool()
def add_note(project: str, text: str, pinned: bool = False) -> str:
    """Save a note for the next session, such as a decision and its reason. Pinned notes appear in every briefing."""
    return call("POST", f"/api/projects/{project}/notes", json={"text": text, "pinned": pinned})


@mcp.tool()
def add_log(project: str, text: str) -> str:
    """Write one line to the project's activity log, e.g. what was done and the commit."""
    return call("POST", f"/api/projects/{project}/log", json={"text": text})


@mcp.tool()
def search(query: str) -> str:
    """Case-insensitive search across notes, documents, tasks and projects."""
    return call("GET", "/api/search", params={"q": query})


if __name__ == "__main__":
    mcp.run()
