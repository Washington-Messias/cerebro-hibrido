import pytest
from intelligence.agents.pesquisador import Researcher, CostNotProvenZero

def test_lista_vazia_nao_prova_custo_zero():
    with pytest.raises(CostNotProvenZero):
        Researcher().compare_free_alternatives([])

def test_alternativas_com_prova_permitem_comparacao():
    result = Researcher().compare_free_alternatives([
        {"name": "A", "cost_brl": 0, "free_proof": "documentacao oficial", "score": 1}
    ])
    assert result["cost_brl"] == 0
    assert result["recommendation"] == "A"
