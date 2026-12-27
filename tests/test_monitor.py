
# tests/test_monitor.py
import sys
import time
from pathlib import Path

# add repository root to sys.path so that `intelligence.agents.monitor` can be imported
repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

import pytest
from intelligence.agents.monitor import (
    Monitor,
    Evento,
    EstadoSaude,
    ScopeViolation,
    ConfigMonitor,
)


@pytest.fixture
def base_time():
    """Fixed reference timestamp for deterministic tests."""
    return 1_000_000_000.0  # arbitrary epoch


def test_inicia_ok():
    m = Monitor()
    assert m.estado == EstadoSaude.OK
    assert m.alertas == []


def test_falha_suspeito(base_time):
    m = Monitor()
    ev = Evento(fonte="svcA", tipo="test", ok=False, ts=base_time)
    m.registrar(ev)
    assert m.estado == EstadoSaude.SUSPEITO
    assert len(m.alertas) == 1
    assert m.alertas[0]["fonte"] == "svcA"
    assert m.alertas[0]["estado"] == EstadoSaude.SUSPEITO.value


def test_falha_janela_com_alerta_unico(base_time):
    cfg = ConfigMonitor(limiar_falhas=3, janela_s=10.0, cooldown_s=60.0)
    m = Monitor(config=cfg)

    # three failures within the window
    for i in range(3):
        ev = Evento(fonte="svcB", tipo="test", ok=False, ts=base_time + i * 2)
        m.registrar(ev)

    assert m.estado == EstadoSaude.FALHA
    # two alerts: one for SUSPEITO transition and one for FALHA transition (different states, so different dedup keys)
    assert len(m.alertas) == 2
    assert m.alertas[0]["estado"] == EstadoSaude.SUSPEITO.value
    assert m.alertas[1]["estado"] == EstadoSaude.FALHA.value


def test_falha_fora_da_janela_nao_acumula(base_time):
    cfg = ConfigMonitor(limiar_falhas=3, janela_s=5.0, cooldown_s=0.0)
    m = Monitor(config=cfg)

    # three failures spaced beyond the window -> each window only sees one failure
    for i in range(3):
        ev = Evento(fonte="svcC", tipo="test", ok=False, ts=base_time + i * 6)
        m.registrar(ev)

    # never reaches threshold
    assert m.estado == EstadoSaude.SUSPEITO
    # three alerts (one per failure) because cooldown is zero
    assert len(m.alertas) == 3
    assert all(a["estado"] == EstadoSaude.SUSPEITO.value for a in m.alertas)


def test_dedup_cooldown(base_time):
    cfg = ConfigMonitor(cooldown_s=30.0)
    m = Monitor(config=cfg)

    ev1 = Evento(fonte="svcD", tipo="test", ok=False, ts=base_time)
    m.registrar(ev1)
    assert len(m.alertas) == 1

    # second failure within cooldown period should not generate a new alert (same state SUSPEITO)
    ev2 = Evento(fonte="svcD", tipo="test", ok=False, ts=base_time + 10)
    m.registrar(ev2)
    assert len(m.alertas) == 1

    # after cooldown expires a new alert is emitted for SUSPEITO
    ev3 = Evento(fonte="svcD", tipo="test", ok=False, ts=base_time + 40)
    m.registrar(ev3)
    assert len(m.alertas) == 2


def test_recuperacao_evolucao_estado(base_time):
    cfg = ConfigMonitor(limiar_falhas=2, evidencias_recuperacao=3, cooldown_s=0.0)
    m = Monitor(config=cfg)

    # trigger failure
    for i in range(2):
        ev = Evento(fonte="svcE", tipo="test", ok=False, ts=base_time + i)
        m.registrar(ev)
    assert m.estado == EstadoSaude.FALHA

    # three ok events -> reaches RECUPERADO on the third evidence
    for i in range(2):
        ev = Evento(fonte="svcE", tipo="test", ok=True, ts=base_time + 10 + i)
        m.registrar(ev)
        assert m.estado == EstadoSaude.FALHA
    
    ev_rec = Evento(fonte="svcE", tipo="test", ok=True, ts=base_time + 12)
    m.registrar(ev_rec)
    assert m.estado == EstadoSaude.RECUPERADO

    # next ok should bring state to OK
    ev = Evento(fonte="svcE", tipo="test", ok=True, ts=base_time + 20)
    m.registrar(ev)
    assert m.estado == EstadoSaude.OK


def test_recuperacao_falha_volta_para_falha(base_time):
    cfg = ConfigMonitor(limiar_falhas=1, evidencias_recuperacao=2, cooldown_s=0.0)
    m = Monitor(config=cfg)

    # failure -> FALHA
    ev_f = Evento(fonte="svcF", tipo="test", ok=False, ts=base_time)
    m.registrar(ev_f)
    assert m.estado == EstadoSaude.FALHA

    # two ok -> RECUPERADO (nao OK)
    ev_ok1 = Evento(fonte="svcF", tipo="test", ok=True, ts=base_time + 1)
    m.registrar(ev_ok1)
    assert m.estado == EstadoSaude.FALHA

    ev_ok2 = Evento(fonte="svcF", tipo="test", ok=True, ts=base_time + 2)
    m.registrar(ev_ok2)
    assert m.estado == EstadoSaude.RECUPERADO

    # ok seguinte -> OK
    ev_ok3 = Evento(fonte="svcF", tipo="test", ok=True, ts=base_time + 3)
    m.registrar(ev_ok3)
    assert m.estado == EstadoSaude.OK

    # nova falha com limiar 1 -> FALHA
    ev_f2 = Evento(fonte="svcF", tipo="test", ok=False, ts=base_time + 10)
    m.registrar(ev_f2)
    assert m.estado == EstadoSaude.FALHA


def test_heartbeat_ok(base_time):
    m = Monitor()
    m.heartbeat("svcG", ts=base_time)
    assert m.verificar_heartbeat("svcG", agora=base_time + 5, timeout_s=10) is True
    # no alert generated
    assert not any(a["fonte"] == "svcG" for a in m.alertas)


def test_heartbeat_expirado_gera_alerta(base_time):
    cfg = ConfigMonitor(cooldown_s=20.0)
    m = Monitor(config=cfg)

    # no heartbeat ever registered
    assert m.verificar_heartbeat("svcH", agora=base_time, timeout_s=5) is False
    assert len(m.alertas) == 1
    assert m.alertas[0]["estado"] == EstadoSaude.FALHA.value

    # second check within cooldown does not add another alert
    assert m.verificar_heartbeat("svcH", agora=base_time + 10, timeout_s=5) is False
    assert len(m.alertas) == 1

    # after cooldown a new alert appears
    assert m.verificar_heartbeat("svcH", agora=base_time + 30, timeout_s=5) is False
    assert len(m.alertas) == 2


def test_authorize_denied_actions():
    m = Monitor()
    with pytest.raises(ScopeViolation):
        m.authorize("reiniciar")
    with pytest.raises(ScopeViolation):
        m.authorize("acessar_segredo")
    # allowed actions do not raise
    m.authorize("observar")
    m.authorize("heartbeat")


def test_salvar_e_restaurar_estado(base_time):
    cfg = ConfigMonitor(limiar_falhas=2, evidencias_recuperacao=2, cooldown_s=0.0)
    m = Monitor(config=cfg)

    # generate some state
    ev_f = Evento(fonte="svcI", tipo="test", ok=False, ts=base_time)
    m.registrar(ev_f)
    ev_f2 = Evento(fonte="svcI", tipo="test", ok=False, ts=base_time + 1)
    m.registrar(ev_f2)  # now in FALHA
    m.heartbeat("svcI", ts=base_time + 2)

    saved = m.salvar_estado()

    # create a fresh monitor and restore
    m2 = Monitor(config=cfg)
    m2.restaurar_estado(saved)

    assert m2.estado == m.estado
    assert m2.alertas == m.alertas
    assert m2._heartbeats == m._heartbeats
    assert m2._falhas == m._falhas
    assert m2._evidencias == m._evidencias
    assert m2._estado_fonte == m._estado_fonte
    assert m2._ultimo_alerta == m._ultimo_alerta

