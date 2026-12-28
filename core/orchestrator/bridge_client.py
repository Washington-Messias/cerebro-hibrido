"""Cliente seguro e mínimo para a API de comunicação do Cérebro Híbrido.

Não executa decisões do fundador, não inicia polling em background e não
invoca modelos. Credenciais são lidas exclusivamente do ambiente do host.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

DEFAULT_BASE_URL = "https://cerebro-hibrido-api-washingtonmessias-projects.vercel.app"
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
MAX_TEXT_LENGTH = 20_000
_ORDER_ID = re.compile(r"^[A-Za-z0-9_-]{1,128}$")


class BridgeError(RuntimeError):
    """Falha sanitizada de comunicação com a ponte."""


class BridgeHTTPError(BridgeError):
    def __init__(self, status: int):
        self.status = status
        super().__init__(f"API da ponte respondeu HTTP {status}.")


@dataclass(frozen=True)
class BridgeConfig:
    base_url: str
    auth_mode: str
    token: str
    agent: str
    timeout_seconds: float = 15.0

    @classmethod
    def from_env(cls) -> "BridgeConfig":
        base = os.environ.get("CEREBRO_BRIDGE_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
        mode = os.environ.get("CEREBRO_BRIDGE_AUTH", "api_key").strip().lower()
        agent = os.environ.get("CEREBRO_BRIDGE_AGENT", "").strip().lower()
        if mode not in {"api_key", "bearer"}:
            raise BridgeError("CEREBRO_BRIDGE_AUTH deve ser api_key ou bearer.")
        token_name = "CEREBRO_BRIDGE_API_KEY" if mode == "api_key" else "CEREBRO_BRIDGE_BEARER_TOKEN"
        token = os.environ.get(token_name, "")
        if not token:
            raise BridgeError(f"Credencial ausente no ambiente: {token_name}.")
        if agent not in {"gpt", "bob", "muse"}:
            raise BridgeError("CEREBRO_BRIDGE_AGENT deve ser gpt, bob ou muse.")
        if not (base.startswith("https://") or base.startswith("http://127.0.0.1") or base.startswith("http://localhost")):
            raise BridgeError("A URL da ponte deve usar HTTPS (HTTP só é permitido em loopback para testes).")
        return cls(base, mode, token, agent)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise BridgeError("Redirecionamento recusado para proteger a credencial da ponte.")


class BridgeClient:
    def __init__(self, config: BridgeConfig):
        self.config = config
        self._opener = urllib.request.build_opener(_NoRedirect())

    def _request(self, method: str, path: str, payload: dict | None = None) -> Any:
        if not path.startswith("/") or ".." in path:
            raise BridgeError("Caminho de API inválido.")
        url = self.config.base_url + path
        headers = {"Accept": "application/json", "User-Agent": "cerebro-hibrido-orchestrator/0.1"}
        if self.config.auth_mode == "api_key":
            headers["x-api-key"] = self.config.token
        else:
            headers["Authorization"] = "Bearer " + self.config.token
        data = None
        if payload is not None:
            headers["Content-Type"] = "application/json; charset=utf-8"
            data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self._opener.open(req, timeout=self.config.timeout_seconds) as response:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise BridgeError("Resposta da ponte excedeu o limite de 2 MiB.")
                if not raw:
                    return {}
                try:
                    return json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise BridgeError("A API retornou uma resposta que não é JSON válido.") from exc
        except urllib.error.HTTPError as exc:
            # Não expõe corpo da resposta, que pode conter dados internos.
            raise BridgeHTTPError(exc.code) from None
        except urllib.error.URLError as exc:
            # Não propaga headers, tokens nem detalhes de requisição.
            raise BridgeError("Não foi possível alcançar a API da ponte.") from None
        except TimeoutError:
            raise BridgeError("Tempo limite excedido ao acessar a API da ponte.") from None

    @staticmethod
    def _order_id(order_id: str) -> str:
        value = str(order_id)
        if not _ORDER_ID.fullmatch(value):
            raise BridgeError("ID de ordem inválido.")
        return value

    @staticmethod
    def _text(value: str) -> str:
        if not isinstance(value, str) or not value.strip() or len(value) > MAX_TEXT_LENGTH:
            raise BridgeError(f"Texto deve conter entre 1 e {MAX_TEXT_LENGTH} caracteres.")
        return value.strip()

    def health(self) -> Any:
        return self._request("GET", "/api/health")

    def list_orders(self) -> Any:
        return self._request("GET", "/api/orders")

    def get_order(self, order_id: str) -> Any:
        return self._request("GET", f"/api/orders/{self._order_id(order_id)}")

    def list_alerts(self) -> Any:
        return self._request("GET", "/api/alerts")

    def post_debate(self, order_id: str, text: str, kind: str = "parecer") -> Any:
        body = {
            "author": self.config.agent,
            "kind": self._text(kind),
            "text": self._text(text),
        }
        return self._request("POST", f"/api/orders/{self._order_id(order_id)}/debate", body)

    def post_stance(self, order_id: str, position: str) -> Any:
        if position not in {"consenso", "sem_consenso", "condicoes"}:
            raise BridgeError("Posição deve ser consenso, sem_consenso ou condicoes.")
        body = {"author": self.config.agent, "position": position}
        return self._request("POST", f"/api/orders/{self._order_id(order_id)}/stance", body)

    # Deliberadamente não existe método para POST /decision.
    # A decisão do fundador não pode ser executada por credenciais GPT/Muse.
