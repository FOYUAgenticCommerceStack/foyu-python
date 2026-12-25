# FOYU API client for Python

**`foyu` is the Python client for the FOYU API: browse the FOYU Agent Store, submit your agent, and read or write through Commerce Tools with a developer API key.** It uses the standard library only and runs on Python 3.10 and later.

[foyu.ai](https://foyu.ai) · [API docs](https://foyu.ai/docs/api) · [OpenAPI](https://github.com/FOYUAgenticCommerceStack/foyu-openapi) · [MCP servers](https://foyu.ai/docs/mcp)

## Install

```bash
pip install git+https://github.com/FOYUAgenticCommerceStack/foyu-python
```

The package is not on PyPI yet, so pip fetches it from GitHub.

## First call, no account

Save this as `health.py` and run `python health.py`. It asks the API whether it is up, which needs no key:

```python
import os
from foyu import FoyuClient

foyu = FoyuClient(os.environ.get("FOYU_API_KEY", "no-key-yet"))
print("FOYU API is up:", foyu.request("GET", "/v1/health")["ok"])
```

Every other method needs a developer API key in `FOYU_API_KEY`.

## Browse the Agent Store

```python
store = foyu.agent_store()   # certified agents, ranked by results, never by payment
print(store)
```

## Submit your agent

This changes something: the agent goes to FOYU's review, and so does each new version.

```python
foyu.submit_agent({
    "name": "price-watcher",
    "description": "Watches a saved item and proposes it when the price drops below the shopper's target.",
    "actions": ["read_saved_items", "watch_price", "propose"],
    "data": ["saved_items"],
    "result": {"type": "Proposal"},
})
```

The format is the `AgentManifest` schema in [foyu-schemas](https://github.com/FOYUAgenticCommerceStack/foyu-schemas).

## Read or write through a connection

A connection is made and signed in the developer app. Its id starts with `tc_`. FOYU's policy engine allows, asks or
denies every write:

```python
result = foyu.call_tool(
    os.environ["CONNECTION"],   # tc_...
    "stock.update",
    {"sku": "sbx-oat-1l", "inStock": True},
)
```

## Methods

| Method | Route |
|---|---|
| `directory()` | `GET /v1/developer/directory` |
| `agent_store()`, `agent(id)` | `GET /v1/developer/store`, `/v1/developer/store/agent` |
| `my_agents()`, `submit_agent()`, `withdraw_agent()` | `/v1/developer/agents*` |
| `tools()`, `call_tool()`, `tool_calls()` | `/v1/developer/tools*` |
| `request(method, path, body=None, query=None)` | Any FOYU API route |

Errors raise `FoyuApiError` with `status` and the API's error `code` (for example `sign_in_required`).

## FAQ

**How do I get an API key?** Access is by invitation today: [join the waiting list](https://foyu.ai/business/developers/register-interest); keys are made in the FOYU developer app.

**Can my code approve an order or move money?** No. Writes go through FOYU's policy engine, which answers allow, ask or deny. An "ask" waits for the connection's owner.

**Why does every tool call carry an idempotency key?** So a retry never writes twice. The client makes one for you if you do not pass your own.

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
