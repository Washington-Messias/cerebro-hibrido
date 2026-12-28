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

ALLOWED_ACTIONS = frozenset(
    {"pesquisar", "comparar_alternativas", "registrar_evidencia", "resumir_fontes"}
)
DENIED_ACTIONS = frozenset(
    {
        "instalar",
        "alterar",
        "criar_conta",
        "contratar",
        "escrever",
        "apagar",
        "publicar",
        "pagar",
        "ampliar_escopo",
        "usar_credencial_admin",
    }
)


class ScopeViolation(PermissionError):
    """Raised when an action is outside the read‑only scope or after interruption."""
    pass


class CostNotProvenZero(RuntimeError):
    """Raised when a source suggests a cost but no proof of gratuity is supplied."""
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

    # --------------------------------------------------------------------- #
    #  Authorization helpers
    # --------------------------------------------------------------------- #
    def authorize(self, action: str) -> bool:
        """Validate that the requested action is allowed."""
        if self.interrupted:
            raise ScopeViolation("interrompido: nenhuma ação executada")
        if action in DENIED_ACTIONS or action not in ALLOWED_ACTIONS:
            raise ScopeViolation(f"ação fora do escopo somente leitura: {action}")
        return True

    # --------------------------------------------------------------------- #
    #  Core research logic
    # --------------------------------------------------------------------- #
    def research(self, topic: str, sources: list[dict]) -> dict:
        """
        Perform a read‑only search on the given ``sources``.

        Returns a dictionary with:
            - ``topic``          : the searched topic
            - ``evidences``     : list of evidence dictionaries
            - ``cost_brl``       : 0 when all sources prove gratuity,
                                   None otherwise
            - ``cost_status``   : "comprovado" when free proof exists for every
                                   source (and at least one source),
                                   "NAO_VERIFICADO" otherwise
        """
        self.authorize("pesquisar")

        # Collect evidences and evaluate cost conditions
        ev_dicts: list[dict] = []
        all_free_proven = True  # will stay True only if every source has free_proof
        at_least_one_source = bool(sources)

        for s in sources:
            # Detect explicit cost information that is not proven free
            cost = s.get("cost_brl")
            requires_payment = s.get("requires_payment", False)

            # If a source indicates a cost > 0 or requires payment without free proof,
            # the operation must be aborted.
            if ((cost is not None and cost > 0) or requires_payment) and not s.get("free_proof"):
                raise CostNotProvenZero(
                    f"fonte com possível despesa sem prova: {s.get('title', 'sem título')}"
                )

            # Build the Evidence object
            evidence = Evidence(
                title=s["title"],
                source_url=s["source_url"],
                accessed_at=datetime.now(timezone.utc).isoformat(),
                claim=s.get("claim", ""),
                free_proof=s.get("free_proof", ""),
            )
            self.evidences.append(evidence)
            ev_dicts.append(evidence.__dict__)

            # Determine if this source proved gratuity
            if not evidence.free_proof:
                all_free_proven = False

        # Determine cost fields according to the specification
        if at_least_one_source and all_free_proven:
            cost_brl = 0
            cost_status = "comprovado"
        else:
            cost_brl = None
            cost_status = "NAO_VERIFICADO"

        return {
            "topic": topic,
            "evidences": ev_dicts,
            "cost_brl": cost_brl,
            "cost_status": cost_status,
        }

    # --------------------------------------------------------------------- #
    #  Comparison of free alternatives (preserved)
    # --------------------------------------------------------------------- #
    def compare_free_alternatives(self, alternatives: list[dict]) -> dict:
        self.authorize("comparar_alternativas")
        # P1 (pacote GPT 27/12/2026): lista vazia não prova custo zero.
        if not alternatives:
            raise CostNotProvenZero(
                "nenhuma alternativa fornecida; custo zero não pode ser presumido"
            )
        for a in alternatives:
            if a.get("cost_brl", None) != 0 or not a.get("free_proof"):
                raise CostNotProvenZero(
                    f"sem prova de R$0: {a.get('name')} — suspender e voltar a Washington"
                )
        ranked = sorted(alternatives, key=lambda a: a.get("score", 0), reverse=True)
        return {
            "alternatives": ranked,
            "cost_brl": 0,
            "recommendation": ranked[0]["name"] if ranked else None,
        }

    # --------------------------------------------------------------------- #
    #  Interruption handling (preserved)
    # --------------------------------------------------------------------- #
    def interrupt(self) -> dict:
        self.interrupted = True
        return {"interrupted": True, "side_effects": []}
