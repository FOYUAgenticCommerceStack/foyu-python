"""FOYU API client for Python.

Typed helpers cover the routes a developer API key can call; ``request()`` reaches any other FOYU API route.
Standard library only.
"""

from __future__ import annotations

import json
import uuid
from typing import Any, Callable, Mapping, Optional
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

__all__ = ["FoyuClient", "FoyuApiError"]
__version__ = "0.1.0"


class FoyuApiError(Exception):
    """The FOYU API answered with an error. ``code`` is the API's own error code, such as ``sign_in_required``."""

    def __init__(self, status: int, code: Optional[str], body: Any):
        super().__init__(f"FOYU API {status}{' ' + code if code else ''}")
        self.status = status
        self.code = code
        self.body = body


Transport = Callable[[Request], "tuple[int, bytes]"]


def _urllib_transport(req: Request) -> "tuple[int, bytes]":
    try:
        with urlopen(req, timeout=30) as res:
            return res.status, res.read()
    except HTTPError as err:
        return err.code, err.read()


class FoyuClient:
    """Client for the FOYU API.

    ``api_key`` is a developer API key (made in the FOYU developer app) or a signed-in session token.
    """

    def __init__(self, api_key: str, base_url: str = "https://foyu.ai/api", transport: Optional[Transport] = None):
        if not api_key:
            raise ValueError("FoyuClient needs an api_key")
        self._key = api_key
        self._base = base_url.rstrip("/")
        self._send = transport or _urllib_transport

    def request(self, method: str, path: str, body: Any = None, query: Optional[Mapping[str, str]] = None) -> Any:
        """Calls any FOYU API route, for example ``request("GET", "/v1/developer/directory")``."""
        url = self._base + path + ("?" + urlencode(query) if query else "")
        headers = {"Authorization": f"Bearer {self._key}", "Accept": "application/json", "User-Agent": f"foyu-python/{__version__}"}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        status, raw = self._send(Request(url, data=data, headers=headers, method=method))
        try:
            parsed = json.loads(raw) if raw else None
        except ValueError:
            parsed = raw.decode("utf-8", "replace")
        if status >= 400:
            code = parsed.get("error") if isinstance(parsed, dict) else None
            raise FoyuApiError(status, code, parsed)
        return parsed

    def directory(self) -> Any:
        """Agents FOYU has reviewed and listed."""
        return self.request("GET", "/v1/developer/directory")

    def agent_store(self) -> Any:
        """The FOYU Agent Store: certified agents ranked by results only, never by payment."""
        return self.request("GET", "/v1/developer/store")

    def agent(self, agent_id: str) -> Any:
        """One listed agent with its signed safety report."""
        return self.request("GET", "/v1/developer/store/agent", query={"id": agent_id})

    def my_agents(self) -> Any:
        """Your submitted agents, their versions and review status."""
        return self.request("GET", "/v1/developer/agents")

    def submit_agent(self, manifest: Mapping[str, Any]) -> Any:
        """Submit an agent manifest; each new version goes back to review."""
        return self.request("POST", "/v1/developer/agents/submit", {"manifest": dict(manifest)})

    def withdraw_agent(self, agent_id: str) -> Any:
        """Withdraw one of your agents from review or from the directory."""
        return self.request("POST", "/v1/developer/agents/withdraw", {"id": agent_id})

    def tools(self) -> Any:
        """Commerce Tools: the tools, your signed connections and whether the policy engine is connected."""
        return self.request("GET", "/v1/developer/tools")

    def call_tool(self, connection: str, action: str, input: Optional[Mapping[str, Any]] = None, idempotency_key: Optional[str] = None) -> Any:
        """Read or write through a connection. FOYU's policy engine decides every write: allow, ask or deny.

        The same idempotency key never writes twice; one is made for you when left out.
        """
        body = {"connection": connection, "action": action, "input": dict(input or {}), "idempotencyKey": idempotency_key or f"idem_{uuid.uuid4()}"}
        return self.request("POST", "/v1/developer/tools/call", body)

    def tool_calls(self, connection: Optional[str] = None, since: Optional[str] = None) -> Any:
        """Your recent Commerce Tools calls, newest first; optionally for one connection or since a time."""
        if connection is None and since is None:
            return self.request("GET", "/v1/developer/tools/calls")
        return self.request("POST", "/v1/developer/tools/calls", {k: v for k, v in {"connection": connection, "since": since}.items() if v is not None})
