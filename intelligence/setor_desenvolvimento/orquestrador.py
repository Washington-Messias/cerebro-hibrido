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
