import sys; sys.path.insert(0,"intelligence/setor_desenvolvimento")
from orquestrador import Bloco, SetorDesenvolvimento, Estado, ScopeViolation
import pytest
def test_pipeline_aprova():
    s=SetorDesenvolvimento(); b=Bloco("t","testes passam")
    a=s.criar(b, lambda b:"codigo"); d=s.revisar(b,a,lambda b,a:["bug"])
    s.corrigir_e_qualidade(b,a,lambda b,a:"corrigido",lambda b,a:True)
    assert b.estado==Estado.APROVADO
def test_criador_nao_revisa():
    with pytest.raises(ScopeViolation): Bloco("t","c",criador="groq",revisor="groq")
def test_cota_esgotada_preserva_estado():
    s=SetorDesenvolvimento(cotas={"groq":False,"gemini":True}); b=Bloco("t","c")
    with pytest.raises(ScopeViolation): s.criar(b,lambda b:"x")
    assert b.estado==Estado.AGUARDANDO_COTA
def test_tres_reprovacoes_escalam():
    s=SetorDesenvolvimento(); b=Bloco("t","c")
    for _ in range(3):
        a=s.criar(b,lambda b:"x"); s.revisar(b,a,lambda b,a:["bug"])
        s.corrigir_e_qualidade(b,a,lambda b,a:a,lambda b,a:False)
    assert b.estado==Estado.ESCALADO_BOB

def test_adaptadores_provedores_distintos_e_extracao():
    sys.path.insert(0, "intelligence/setor_desenvolvimento")
    import adaptadores
    assert set(adaptadores.PROVEDORES) == {"groq", "gemini"}
    assert adaptadores.extrair_codigo("```python\nx=1\n```") == "x=1\n"
    assert adaptadores.extrair_codigo("x=2") == "x=2\n"
