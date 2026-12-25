import json
import unittest

from foyu import FoyuApiError, FoyuClient


class Fake:
    def __init__(self, status=200, body=None):
        self.status, self.body, self.requests = status, body if body is not None else {}, []

    def __call__(self, req):
        self.requests.append(req)
        return self.status, json.dumps(self.body).encode()


class ClientTest(unittest.TestCase):
    def test_bearer_key_and_default_address(self):
        t = Fake(body={"agents": []})
        FoyuClient("fyk_example", transport=t).directory()
        self.assertEqual(t.requests[0].full_url, "https://foyu.ai/api/v1/developer/directory")
        self.assertEqual(t.requests[0].get_header("Authorization"), "Bearer fyk_example")

    def test_tool_call_gets_an_idempotency_key(self):
        t = Fake()
        FoyuClient("k", transport=t).call_tool("c1", "stock.update", {"sku": "A", "inStock": True})
        sent = json.loads(t.requests[0].data)
        self.assertTrue(sent["idempotencyKey"].startswith("idem_"))
        self.assertEqual(sent["action"], "stock.update")

    def test_own_idempotency_key_is_kept(self):
        t = Fake()
        FoyuClient("k", transport=t).call_tool("c1", "a", idempotency_key="mine-1")
        self.assertEqual(json.loads(t.requests[0].data)["idempotencyKey"], "mine-1")

    def test_query_values(self):
        t = Fake()
        FoyuClient("k", base_url="https://example.test/api/", transport=t).agent("agt 1")
        self.assertEqual(t.requests[0].full_url, "https://example.test/api/v1/developer/store/agent?id=agt+1")

    def test_errors_carry_the_api_code(self):
        with self.assertRaises(FoyuApiError) as ctx:
            FoyuClient("k", transport=Fake(401, {"error": "sign_in_required"})).my_agents()
        self.assertEqual((ctx.exception.status, ctx.exception.code), (401, "sign_in_required"))

    def test_needs_a_key(self):
        with self.assertRaises(ValueError):
            FoyuClient("")


if __name__ == "__main__":
    unittest.main()
