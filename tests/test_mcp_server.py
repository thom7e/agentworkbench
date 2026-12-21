import importlib.util
from pathlib import Path

import httpx
import pytest

pytest.importorskip("mcp")

spec = importlib.util.spec_from_file_location("awb_mcp", Path(__file__).parent.parent / "examples" / "mcp-server" / "server.py")
awb_mcp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(awb_mcp)


def test_tools_call_the_api(monkeypatch):
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, request.url.path, request.url.query.decode(), request.content.decode(), request.headers["authorization"]))
        return httpx.Response(200, text="ok")

    awb_mcp._client = httpx.Client(base_url="http://wb", headers={"Authorization": "Bearer t"}, transport=httpx.MockTransport(handler))
    assert awb_mcp.briefing("site") == "ok"
    awb_mcp.open_tasks(project="site", prio=1)
    awb_mcp.add_task("site", "Fix login", prio=1, idea=True)
    awb_mcp.complete_task(42)
    awb_mcp.add_note("site", "Decided X", pinned=True)
    awb_mcp.add_log("site", "did it")
    awb_mcp.search("login")

    assert seen[0][:2] == ("GET", "/api/projects/site")
    assert seen[1][1] == "/api/todos" and "project=site" in seen[1][2] and "prio=1" in seen[1][2]
    assert seen[2][:2] == ("POST", "/api/projects/site/todos") and '"kind":"idee"' in seen[2][3].replace(" ", "")
    assert seen[3][:2] == ("POST", "/api/todos/42/done")
    assert '"pinned":true' in seen[4][3].replace(" ", "")
    assert seen[6][2] == "q=login"
    assert all(s[4] == "Bearer t" for s in seen)
    assert {t.name for t in awb_mcp.mcp._tool_manager.list_tools()} == {
        "overview", "briefing", "open_tasks", "add_task", "complete_task", "add_note", "add_log", "search"}
