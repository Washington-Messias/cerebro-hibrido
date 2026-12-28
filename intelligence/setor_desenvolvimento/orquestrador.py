"""Setor de Desenvolvimento do Cérebro Híbrido — orquestrador determinístico.

Consenso Bob×GPT em 26/12/2026; Washington mandou iniciar sem perguntar.
Pipeline por bloco: criador (Groq/Gemini gratuito) gera, revisor de modelo
diferente corrige/aponta, executor isolado corrige o restante e reapresenta
com evidência. Até 3 ciclos automáticos; após 3ª reprovação escala a Bob.
Cotas esgotadas = AGUARDANDO_COTA com estado preservado; fallback não quebra
a independência da revisão. Custo R$0; API paga só com autorização expressa
de Washington. Bob designa/revisa/aprova e não executa código.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum

class Estado(str, Enum):
    PLANEJADO="planejado"; CRIANDO="criando"; REVISANDO="revisando"; CORRIGINDO="corrigindo"
    QUALIDADE="qualidade"; APROVADO="aprovado"; REPROVADO="reprovado"
    AGUARDANDO_COTA="aguardando_cota"; ESCALADO_BOB="escalado_bob"

MAX_CICLOS=3
class ScopeViolation(PermissionError): pass

@dataclass
class Bloco:
    titulo: str; criterio_aceite: str; criador: str="groq"; revisor: str="gemini"
    estado: Estado=Estado.PLANEJADO; ciclo: int=0; evidencias: list=field(default_factory=list)
    def __post_init__(self):
        if self.criador==self.revisor: raise ScopeViolation("quem cria não revisa o próprio trabalho")
        if not self.criterio_aceite: raise ScopeViolation("bloco exige critério de aceite prévio")

@dataclass
class SetorDesenvolvimento:
    cotas: dict=field(default_factory=lambda: {"groq": True, "gemini": True})
    def _exige_cota(self, bloco, modelo):
        if not self.cotas.get(modelo, False):
            bloco.estado=Estado.AGUARDANDO_COTA
            raise ScopeViolation(f"cota gratuita esgotada: {modelo} — estado preservado, sem migrar para pago")
    def criar(self, bloco, gerador):
        self._exige_cota(bloco, bloco.criador); bloco.estado=Estado.CRIANDO
        artefato=gerador(bloco); bloco.evidencias.append({"etapa":"criacao","modelo":bloco.criador})
        bloco.estado=Estado.REVISANDO; return artefato
    def revisar(self, bloco, artefato, revisor_fn):
        self._exige_cota(bloco, bloco.revisor)
        defeitos=revisor_fn(bloco, artefato)
        bloco.evidencias.append({"etapa":"revisao","modelo":bloco.revisor,"defeitos":defeitos})
        bloco.estado=Estado.CORRIGINDO if defeitos else Estado.QUALIDADE
        return defeitos
    def corrigir_e_qualidade(self, bloco, artefato, executor_fn, qualidade_fn):
        corrigido=executor_fn(bloco, artefato)
        bloco.estado=Estado.QUALIDADE; ok=qualidade_fn(bloco, corrigido)
        bloco.evidencias.append({"etapa":"qualidade","ciclo":bloco.ciclo+1,"aprovado":bool(ok)})
        if ok: bloco.estado=Estado.APROVADO; return corrigido
        bloco.ciclo+=1
        bloco.estado=Estado.ESCALADO_BOB if bloco.ciclo>=MAX_CICLOS else Estado.REPROVADO
        return corrigido

# --------------------------------------------------------------------------- #
# Integração orquestrador <-> adaptadores (pacote GPT 27/12/2026)
# --------------------------------------------------------------------------- #
def _cota_esgotada_exc():
    """Classe de exceção de cota dos adaptadores, se importável."""
    try:
        from adaptadores import CotaEsgotada
        return CotaEsgotada
    except Exception:
        try:
            from .adaptadores import CotaEsgotada
            return CotaEsgotada
        except Exception:
            return None


def _eh_cota_esgotada(exc: Exception) -> bool:
    cls = _cota_esgotada_exc()
    if cls is not None and isinstance(exc, cls):
        return True
    # 429 de qualquer adaptador injetado também vira AGUARDANDO_COTA.
    return "429" in str(exc) or "CotaEsgotada" in type(exc).__name__


# Métodos adicionais da classe (anexados para manter o núcleo determinístico).
def _executar_pipeline(self, bloco, gerador, revisor_fn, executor_fn, qualidade_fn):
    """Fluxo completo: criação -> revisão -> correção -> re-revisão ->
    qualidade, até MAX_CICLOS. Cota (429/CotaEsgotada) em qualquer etapa
    converte para AGUARDANDO_COTA com estado preservado, sem fallback pago
    e sem trocar de provedor. Retorna o artefato final (ou o último obtido).
    """
    artefato = None
    try:
        artefato = self.criar(bloco, gerador)
        while True:
            defeitos = self.revisar(bloco, artefato, revisor_fn)
            while defeitos:
                if bloco.ciclo >= MAX_CICLOS:
                    bloco.estado = Estado.ESCALADO_BOB
                    return artefato
                bloco.estado = Estado.CORRIGINDO
                try:
                    artefato = executor_fn(bloco, artefato, defeitos)
                except TypeError:
                    artefato = executor_fn(bloco, artefato)
                bloco.evidencias.append(
                    {"etapa": "correcao", "ciclo": bloco.ciclo + 1, "defeitos": defeitos}
                )
                defeitos = self.revisar(bloco, artefato, revisor_fn)
                if defeitos:
                    bloco.ciclo += 1
            # Sem defeitos: qualidade decide (não avança com qualidade reprovada).
            antes = bloco.estado
            resultado = self.corrigir_e_qualidade(
                bloco, artefato, lambda b, a: a, qualidade_fn
            )
            artefato = resultado
            if bloco.estado == Estado.APROVADO:
                return artefato
            if bloco.estado == Estado.ESCALADO_BOB:
                return artefato
            # Reprovado na qualidade: novo ciclo de criação/revisão.
            artefato = self.criar(bloco, gerador)
    except Exception as exc:
        if _eh_cota_esgotada(exc):
            bloco.estado = Estado.AGUARDANDO_COTA
            bloco.evidencias.append(
                {"etapa": "cota", "erro": str(exc), "fallback_pago": False}
            )
            return artefato
        raise


def _executar_com_provedores(self, bloco, provedores, qualidade_fn):
    """Executa o pipeline usando adaptadores injetados (reais ou simulados).

    `provedores`: mapa nome -> objeto com .nome/.modelo/.gerar (ex.:
    adaptadores.Provedor). A identidade de criador != revisor é provada por
    nome+modelo antes de qualquer chamada.
    """
    try:
        import adaptadores as _adp
    except Exception:
        from . import adaptadores as _adp
    criador = provedores[bloco.criador]
    revisor = provedores[bloco.revisor]
    cb = _adp.montar_callbacks(criador, revisor)  # ValueError se iguais
    bloco.evidencias.append({"etapa": "identidade", **cb["identidade"]})
    return self.executar_pipeline(
        bloco, cb["gerador"], cb["revisor"], cb["executor"], qualidade_fn
    )


SetorDesenvolvimento.executar_pipeline = _executar_pipeline
SetorDesenvolvimento.executar_com_provedores = _executar_com_provedores
