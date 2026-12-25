# FOYU API client for Python

**`foyu` is the Python client for the FOYU API: browse the FOYU Agent Store, submit your agent, and read or write through Commerce Tools with a developer API key.** It uses the standard library only and runs on Python 3.10 and later.

[foyu.ai](https://foyu.ai) · [API docs](https://foyu.ai/docs/api) · [OpenAPI](https://github.com/FOYUAgenticCommerceStack/foyu-openapi) · [MCP servers](https://foyu.ai/docs/mcp)

## Use it

```python
import os
from foyu import FoyuClient

foyu = FoyuClient(os.environ["FOYU_API_KEY"])

store = foyu.agent_store()            # certified agents, ranked by results, never by payment
foyu.submit_agent(manifest)           # each new version goes back to review
result = foyu.call_tool(              # FOYU's policy engine allows, asks or denies every write
    "conn_...", "stock.update", {"sku": "OAT-1L", "inStock": True},
)
```

Until the package is on PyPI: `pip install git+https://github.com/FOYUAgenticCommerceStack/foyu-python`.

| Method | Route |
|---|---|
| `directory()` | `GET /v1/developer/directory` |
| `agent_store()`, `agent(id)` | `GET /v1/developer/store`, `/v1/developer/store/agent` |
| `my_agents()`, `submit_agent()`, `withdraw_agent()` | `/v1/developer/agents*` |
| `tools()`, `call_tool()`, `tool_calls()` | `/v1/developer/tools*` |
| `request(method, path, body=None, query=None)` | Any FOYU API route |

Errors raise `FoyuApiError` with `status` and the API's error `code` (for example `sign_in_required`).

## FAQ

**How do I get an API key?** Access is by invitation today. Ask at [foyu.ai/developers](https://foyu.ai/developers); keys are made in the FOYU developer app.

**Can my code approve an order or move money?** No. Writes go through FOYU's policy engine, which answers allow, ask or deny. An "ask" waits for the connection's owner.

**Why does every tool call carry an idempotency key?** So a retry never writes twice. The client makes one for you if you do not pass your own.

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
