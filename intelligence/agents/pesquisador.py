"""Bot Pesquisador do Cérebro Híbrido — somente leitura.

Aprovado por Washington em 26/12/2026 após consenso explícito Bob×GPT.
Funções: pesquisar, comparar alternativas gratuitas, registrar fontes/evidências.
Proibido: instalar, alterar, criar contas, contratar, escrever em sistemas,
usar credencial administrativa ou ampliar o próprio escopo.
Custo: R$ 0 — qualquer alternativa sem prova de gratuidade é suspensa e
devolvida a Washington. Bob designa, revisa e aprova; o bot não se aprova.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone

ALLOWED_ACTIONS = frozenset({"pesquisar", "comparar_alternativas", "registrar_evidencia", "resumir_fontes"})
DENIED_ACTIONS = frozenset({"instalar", "alterar", "criar_conta", "contratar", "escrever", "apagar", "publicar", "pagar", "ampliar_escopo", "usar_credencial_admin"})

class ScopeViolation(PermissionError):
    pass

class CostNotProvenZero(RuntimeError):
    pass

@dataclass
class Evidence:
    title: str
    source_url: str
    accessed_at: str
    claim: str
    free_proof: str = ""

@dataclass
class Researcher:
    name: str = "pesquisador"
    read_only: bool = True
    admin_credential: None = None
    evidences: list = field(default_factory=list)
    interrupted: bool = False

    def authorize(self, action: str) -> bool:
        if self.interrupted:
            raise ScopeViolation("interrompido: nenhuma ação executada")
        if action in DENIED_ACTIONS or action not in ALLOWED_ACTIONS:
            raise ScopeViolation(f"ação fora do escopo somente leitura: {action}")
        return True

    def research(self, topic: str, sources: list[dict]) -> dict:
        self.authorize("pesquisar")
        ev = []
        for s in sources:
            e = Evidence(s["title"], s["source_url"], datetime.now(timezone.utc).isoformat(), s.get("claim", ""), s.get("free_proof", ""))
            self.evidences.append(e); ev.append(e.__dict__)
        return {"topic": topic, "evidences": ev, "cost_brl": 0}

    def compare_free_alternatives(self, alternatives: list[dict]) -> dict:
        self.authorize("comparar_alternativas")
        for a in alternatives:
            if a.get("cost_brl", None) != 0 or not a.get("free_proof"):
                raise CostNotProvenZero(f"sem prova de R$0: {a.get('name')} — suspender e voltar a Washington")
        ranked = sorted(alternatives, key=lambda a: a.get("score", 0), reverse=True)
        return {"alternatives": ranked, "cost_brl": 0, "recommendation": ranked[0]["name"] if ranked else None}

    def interrupt(self) -> dict:
        self.interrupted = True
        return {"interrupted": True, "side_effects": []}
