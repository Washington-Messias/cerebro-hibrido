"""Teste integrado do Setor de Desenvolvimento (pacote GPT 27/12/2026).

Prova, sem credenciais reais, a integração orquestrador <-> adaptadores
com injeção de dependência: provedores simulados entram pela mesma
interface (adaptadores.Provedor/montar_callbacks) dos provedores reais.
Fluxo completo: artefato -> revisão -> correção -> re-revisão -> qualidade
(qualidade executada pelo executor isolado, em subprocesso).
"""
import sys

sys.path.insert(0, "intelligence/setor_desenvolvimento")
sys.path.insert(0, "intelligence/agents")

import pytest

import adaptadores
from adaptadores import CotaEsgotada, Provedor, montar_callbacks
from executor_isolado import executar_testes_isolado
from orquestrador import Bloco, Estado, SetorDesenvolvimento

CODIGO_COM_DEFEITO = "def soma(a, b):\n    return a - b  # BUG\n"
CODIGO_CORRIGIDO = "def soma(a, b):\n    return a + b\n"
TESTES_ARTEFATO = (
    "from artefato import soma\n"
    "assert soma(2, 3) == 5\n"
    "assert soma(-1, 1) == 0\n"
    "print('ok')\n"
)


def _criador_falso():
    def gerar(prompt):
        if "Corrija" in prompt:
            return f"```python\n{CODIGO_CORRIGIDO}```"
        return f"```python\n{CODIGO_COM_DEFEITO}```"

    return Provedor(nome="groq", modelo="modelo-criador-teste", funcao=gerar)


def _revisor_falso():
    def gerar(prompt):
        if "BUG" in prompt:
            return "defeito: soma subtrai em vez de somar"
        return "SEM_DEFEITOS"

    return Provedor(nome="gemini", modelo="modelo-revisor-teste", funcao=gerar)


def _qualidade_isolada(bloco, artefato):
    return executar_testes_isolado(artefato, TESTES_ARTEFATO)["aprovado"]


def test_fluxo_completo_com_adaptadores_injetados():
    setor = SetorDesenvolvimento()
    bloco = Bloco("soma", "testes do artefato passam", criador="groq", revisor="gemini")
    artefato = setor.executar_com_provedores(
        bloco,
        {"groq": _criador_falso(), "gemini": _revisor_falso()},
        _qualidade_isolada,
    )
    assert bloco.estado == Estado.APROVADO
    assert "return a + b" in artefato
    etapas = [e["etapa"] for e in bloco.evidencias]
    assert "identidade" in etapas and "correcao" in etapas and "qualidade" in etapas
    identidade = next(e for e in bloco.evidencias if e["etapa"] == "identidade")
    assert identidade["criador"] != identidade["revisor"]


def test_criador_igual_revisor_e_recusado():
    p = _criador_falso()
    with pytest.raises(ValueError):
        montar_callbacks(p, p)
    # nome diferente mas mesmo modelo também é o mesmo trabalho se revisando
    outro = Provedor(nome="gemini", modelo=p.modelo, funcao=lambda prompt: "x")
    with pytest.raises(ValueError):
        montar_callbacks(p, outro)


def test_429_vira_aguardando_cota_sem_fallback():
    chamadas = {"criador": 0}

    def gerar_criador(prompt):
        chamadas["criador"] += 1
        return f"```python\n{CODIGO_CORRIGIDO}```"

    def gerar_revisor_429(prompt):
        raise CotaEsgotada("cota gratuita esgotada em custom.gemini (429)")

    setor = SetorDesenvolvimento()
    bloco = Bloco("soma", "testes passam", criador="groq", revisor="gemini")
    setor.executar_com_provedores(
        bloco,
        {
            "groq": Provedor("groq", "m-criador", gerar_criador),
            "gemini": Provedor("gemini", "m-revisor", gerar_revisor_429),
        },
        _qualidade_isolada,
    )
    assert bloco.estado == Estado.AGUARDANDO_COTA
    # sem fallback: criador não foi chamado de novo como revisor nem trocou-se
    # de provedor; a evidência registra fallback_pago=False
    assert chamadas["criador"] == 1
    cota = next(e for e in bloco.evidencias if e["etapa"] == "cota")
    assert cota["fallback_pago"] is False


def test_executor_isolado_nao_ve_segredo_do_pai(monkeypatch):
    monkeypatch.setenv("SEGREDO_TESTE_CEREBRO", "valor-que-nao-pode-vazar")
    testes = (
        "import os\n"
        "assert os.environ.get('SEGREDO_TESTE_CEREBRO') is None\n"
        "print('limpo')\n"
    )
    r = executar_testes_isolado("X = 1\n", testes)
    assert r["aprovado"] is True and r["ambiente_limpo"] is True


def test_executor_isolado_respeita_timeout():
    r = executar_testes_isolado("X = 1\n", "while True:\n    pass\n", timeout_s=2)
    assert r["aprovado"] is False and r["timeout"] is True


def test_executor_isolado_rede_quando_provada():
    testes = (
        "import socket\n"
        "s = socket.socket()\n"
        "s.settimeout(3)\n"
        "try:\n"
        "    s.connect(('1.1.1.1', 53))\n"
        "    print('REDE_ABERTA')\n"
        "except OSError:\n"
        "    print('REDE_BLOQUEADA')\n"
    )
    r = executar_testes_isolado("X = 1\n", testes)
    if r["rede_isolada"]:
        assert "REDE_BLOQUEADA" in r["stdout"]
    # sem namespace de rede disponível, o flag fica False e nada é declarado
