import json
import os
import unittest
from unittest.mock import patch

from core.orchestrator.bridge_client import BridgeClient, BridgeConfig, BridgeError, BridgeHTTPError


class FakeResponse:
    def __init__(self, body=b'{"ok":true}', status=200): self.body, self.status = body, status
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, size=-1): return self.body[:size]


class BridgeClientTests(unittest.TestCase):
    def setUp(self):
        self.cfg = BridgeConfig("https://bridge.example", "api_key", "secret-test", "gpt")
        self.client = BridgeClient(self.cfg)

    @patch("urllib.request.OpenerDirector.open", return_value=FakeResponse())
    def test_get_health_uses_api_key_header(self, opened):
        self.assertEqual(self.client.health(), {"ok": True})
        req = opened.call_args.args[0]
        self.assertEqual(req.get_header("X-api-key"), "secret-test")
        self.assertEqual(req.get_method(), "GET")
        self.assertTrue(req.full_url.endswith("/health"))

    def test_default_base_url_uses_cloudflare_security_gateway(self):
        with patch.dict(os.environ, {"CEREBRO_BRIDGE_AUTH":"api_key", "CEREBRO_BRIDGE_AGENT":"gpt", "CEREBRO_BRIDGE_API_KEY":"x"}, clear=True):
            self.assertEqual(BridgeConfig.from_env().base_url, "https://cerebro-hibrido-ponte.washingtonmessias67.workers.dev")

    @patch("urllib.request.OpenerDirector.open", return_value=FakeResponse())
    def test_debate_uses_configured_identity_not_user_argument(self, opened):
        self.client.post_debate("ord_1", "Análise técnica")
        req = opened.call_args.args[0]
        body = json.loads(req.data.decode())
        self.assertEqual(body["author"], "gpt")
        self.assertEqual(body["text"], "Análise técnica")
        self.assertTrue(req.full_url.endswith("/api/orders/ord_1/debate"))

    @patch("urllib.request.OpenerDirector.open", return_value=FakeResponse())
    def test_stance_maps_allowed_position(self, opened):
        self.client.post_stance("12", "sem_consenso")
        body = json.loads(opened.call_args.args[0].data.decode())
        self.assertEqual(body, {"author": "gpt", "position": "sem_consenso"})

    def test_rejects_invalid_position(self):
        with self.assertRaises(BridgeError): self.client.post_stance("1", "liberar")

    def test_rejects_path_injection(self):
        with self.assertRaises(BridgeError): self.client.get_order("../decision")

    def test_rejects_empty_or_oversized_text(self):
        with self.assertRaises(BridgeError): self.client.post_debate("1", " ")
        with self.assertRaises(BridgeError): self.client.post_debate("1", "x" * 20001)

    @patch("urllib.request.OpenerDirector.open", side_effect=__import__("urllib.error").error.HTTPError("https://x", 401, "unauthorized", {}, None))
    def test_http_error_is_sanitized(self, opened):
        with self.assertRaises(BridgeHTTPError) as ctx: self.client.health()
        self.assertEqual(ctx.exception.status, 401)
        self.assertNotIn("secret-test", str(ctx.exception))

    def test_from_env_requires_agent_and_secret(self):
        with patch.dict(os.environ, {"CEREBRO_BRIDGE_AUTH":"api_key", "CEREBRO_BRIDGE_AGENT":"gpt"}, clear=True):
            with self.assertRaises(BridgeError): BridgeConfig.from_env()

    def test_from_env_rejects_untrusted_http(self):
        env = {"CEREBRO_BRIDGE_AUTH":"api_key", "CEREBRO_BRIDGE_AGENT":"muse", "CEREBRO_BRIDGE_API_KEY":"x", "CEREBRO_BRIDGE_BASE_URL":"http://example.com"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(BridgeError): BridgeConfig.from_env()

    def test_no_founder_decision_method(self):
        self.assertFalse(hasattr(self.client, "post_decision"))

    def test_from_env_accepts_bob_identity(self):
        # O OpenAPI publicado aceita author "bob" (alias de Muse na API);
        # a chave do Bob é vinculada ao ator "bob" pelo anti-spoofing.
        env = {"CEREBRO_BRIDGE_AUTH": "api_key", "CEREBRO_BRIDGE_AGENT": "bob", "CEREBRO_BRIDGE_API_KEY": "x"}
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(BridgeConfig.from_env().agent, "bob")

    def test_from_env_rejects_founder_identity(self):
        env = {"CEREBRO_BRIDGE_AUTH": "api_key", "CEREBRO_BRIDGE_AGENT": "washington", "CEREBRO_BRIDGE_API_KEY": "x"}
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaises(BridgeError): BridgeConfig.from_env()


if __name__ == "__main__": unittest.main()
