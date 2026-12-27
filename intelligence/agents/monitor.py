
"""
Consenso Bob x GPT 27/12/2026
Criado pelo setor de desenvolvimento do Cerebro Hibrido.
Observação e alerta apenas; reiniciar/alterar/corrigir sem autorização é proibido.
Runtime R$0 sem Groq/Gemini.
"""

from __future__ import annotations
import math
import time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List, Dict, Any, Optional


class ScopeViolation(PermissionError):
    """Exceção levantada quando ação não está autorizada."""
    pass


class EstadoSaude(str, Enum):
    OK = "ok"
    SUSPEITO = "suspeito"
    FALHA = "falha"
    RECUPERADO = "recuperado"


@dataclass
class Evento:
    fonte: str
    tipo: str
    ok: bool
    ts: float
    detalhe: str = ""


@dataclass
class ConfigMonitor:
    limiar_falhas: int = 3
    janela_s: float = 10.0
    evidencias_recuperacao: int = 3
    cooldown_s: float = 60.0

    def __post_init__(self):
        # M-02: validar inicialização (revisão GPT 27/12/2026)
        for nome in ("limiar_falhas", "evidencias_recuperacao"):
            v = getattr(self, nome)
            if isinstance(v, bool) or not isinstance(v, int) or v <= 0:
                raise ValueError(f"{nome} deve ser int positivo: {v!r}")
        if isinstance(self.janela_s, bool) or not isinstance(self.janela_s, (int, float)) \
                or not math.isfinite(self.janela_s) or self.janela_s <= 0:
            raise ValueError(f"janela_s deve ser positivo: {self.janela_s!r}")
        if isinstance(self.cooldown_s, bool) or not isinstance(self.cooldown_s, (int, float)) \
                or not math.isfinite(self.cooldown_s) or self.cooldown_s < 0:
            raise ValueError(f"cooldown_s deve ser não negativo: {self.cooldown_s!r}")


class Monitor:
    _ACTIONS_ALLOW = {"observar", "alertar", "registrar_evento", "heartbeat"}
    _ACTIONS_DENY = {
        "reiniciar", "alterar", "corrigir", "executar", "apagar",
        "acessar_segredo", "publicar", "ampliar_escopo"
    }

    def __init__(self, config: Optional[ConfigMonitor] = None):
        self.config: ConfigMonitor = config if config is not None else ConfigMonitor()
        self.estado: EstadoSaude = EstadoSaude.OK
        self.alertas: List[Dict[str, Any]] = []
        self._heartbeats: Dict[str, float] = {}
        self._falhas: Dict[str, List[float]] = {}
        self._evidencias: Dict[str, int] = {}
        self._estado_fonte: Dict[str, EstadoSaude] = {}
        self._ultimo_alerta: Dict[tuple, float] = {}  # (fonte, estado) -> ts

    # --------------------------------------------------------------------- #
    # Autorização
    # --------------------------------------------------------------------- #
    def authorize(self, action: str) -> None:
        if action in self._ACTIONS_ALLOW:
            return
        if action in self._ACTIONS_DENY or True:
            raise ScopeViolation(f"Ação não autorizada: {action}")

    # --------------------------------------------------------------------- #
    # Registro de eventos
    # --------------------------------------------------------------------- #
    def registrar(self, evento: Evento) -> EstadoSaude:
        self.authorize("registrar_evento")
        src = evento.fonte
        now = evento.ts

        # inicializa estruturas por fonte
        self._falhas.setdefault(src, [])
        self._evidencias.setdefault(src, 0)
        self._estado_fonte.setdefault(src, EstadoSaude.OK)

        # limpa falhas fora da janela
        janela_inicio = now - self.config.janela_s
        self._falhas[src] = [t for t in self._falhas[src] if t >= janela_inicio]

        estado_atual_fonte = self._estado_fonte[src]

        if not evento.ok:
            self._falhas[src].append(now)
            # Avalia estado após falha
            if len(self._falhas[src]) >= self.config.limiar_falhas:
                novo_estado = EstadoSaude.FALHA
                self._evidencias[src] = 0
            else:
                novo_estado = EstadoSaude.SUSPEITO
        else:
            # evento ok
            if estado_atual_fonte in {EstadoSaude.FALHA, EstadoSaude.SUSPEITO}:
                # está em falha ou suspeito, conta evidências de recuperação
                self._evidencias[src] += 1
                if self._evidencias[src] >= self.config.evidencias_recuperacao:
                    novo_estado = EstadoSaude.RECUPERADO
                    self._falhas[src].clear()
                    self._evidencias[src] = 0
                else:
                    novo_estado = estado_atual_fonte
            elif estado_atual_fonte == EstadoSaude.RECUPERADO:
                novo_estado = EstadoSaude.OK
                self._falhas[src].clear()
                self._evidencias[src] = 0
            else:
                # OK e ok -> OK
                novo_estado = EstadoSaude.OK
                self._falhas[src].clear()
                self._evidencias[src] = 0

        self._estado_fonte[src] = novo_estado

        # Atualiza estado global (mais grave entre fontes)
        self._atualizar_estado_global(src, novo_estado, now, evento.detalhe)

        return self.estado

    def _atualizar_estado_global(self, fonte: str, novo_estado: EstadoSaude,
                                 ts: float, detalhe: str) -> None:
        self.estado = self._recalcular_estado_global()

        # gera alerta se necessário (apenas para FALHA e SUSPEITO)
        if novo_estado in {EstadoSaude.FALHA, EstadoSaude.SUSPEITO}:
            chave = (fonte, novo_estado.value)
            ultimo = self._ultimo_alerta.get(chave, -float('inf'))
            if ts - ultimo >= self.config.cooldown_s:
                alerta = {
                    "fonte": fonte,
                    "estado": novo_estado.value,
                    "ts": ts,
                    "detalhe": detalhe,
                }
                self.alertas.append(alerta)
                self._ultimo_alerta[chave] = ts

    def _recalcular_estado_global(self) -> EstadoSaude:
        # verifica todas as fontes para determinar o estado mais grave
        ordem = {
            EstadoSaude.FALHA: 3,
            EstadoSaude.SUSPEITO: 2,
            EstadoSaude.RECUPERADO: 1,
            EstadoSaude.OK: 0,
        }
        max_grau = 0
        mais_grave = EstadoSaude.OK
        for src, estado in self._estado_fonte.items():
            grau = ordem.get(estado, 0)
            if grau > max_grau:
                max_grau = grau
                mais_grave = estado
        return mais_grave

    # --------------------------------------------------------------------- #
    # Heartbeat
    # --------------------------------------------------------------------- #
    def heartbeat(self, fonte: str, ts: float) -> None:
        self.authorize("heartbeat")
        self._heartbeats[fonte] = ts

    def verificar_heartbeat(self, fonte: str, agora: float, timeout_s: float) -> bool:
        self.authorize("observar")
        ultimo = self._heartbeats.get(fonte)
        if ultimo is not None and agora - ultimo <= timeout_s:
            return True

        # M-01: expirado/ausente -> fonte FALHA e global recalculado;
        # heartbeat novo não recupera automático (recuperação só por
        # evidências positivas em registrar: FALHA->RECUPERADO->OK)
        self._estado_fonte[fonte] = EstadoSaude.FALHA
        self._evidencias[fonte] = 0
        self._falhas.setdefault(fonte, [])
        self.estado = self._recalcular_estado_global()

        # gera alerta de falta de heartbeat
        chave = (fonte, EstadoSaude.FALHA.value)
        ultimo_alerta = self._ultimo_alerta.get(chave, -float('inf'))
        if agora - ultimo_alerta >= self.config.cooldown_s:
            alerta = {
                "fonte": fonte,
                "estado": EstadoSaude.FALHA.value,
                "ts": agora,
                "detalhe": f"Heartbeat ausente > {timeout_s}s",
            }
            self.alertas.append(alerta)
            self._ultimo_alerta[chave] = agora
        return False

    # --------------------------------------------------------------------- #
    # Persistência
    # --------------------------------------------------------------------- #
    def salvar_estado(self) -> Dict[str, Any]:
        return {
            "estado": self.estado.value,
            "alertas": self.alertas.copy(),
            "heartbeats": self._heartbeats.copy(),
            "falhas": {k: v.copy() for k, v in self._falhas.items()},
            "evidencias": self._evidencias.copy(),
            "estado_fonte": {k: v.value for k, v in self._estado_fonte.items()},
            "ultimo_alerta": {k: v for k, v in self._ultimo_alerta.items()},
        }

    def restaurar_estado(self, dados: Dict[str, Any]) -> None:
        self.estado = EstadoSaude(dados.get("estado", EstadoSaude.OK.value))
        self.alertas = dados.get("alertas", []).copy()
        self._heartbeats = dados.get("heartbeats", {}).copy()
        self._falhas = {k: v.copy() for k, v in dados.get("falhas", {}).items()}
        self._evidencias = dados.get("evidencias", {}).copy()
        self._estado_fonte = {k: EstadoSaude(v) for k, v in dados.get("estado_fonte", {}).items()}
        self._ultimo_alerta = {k: v for k, v in dados.get("ultimo_alerta", {}).items()}

