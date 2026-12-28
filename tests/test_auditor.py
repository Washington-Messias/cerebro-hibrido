import sys, tempfile, pathlib
sys.path.insert(0, "intelligence/agents")
from auditor import Auditor, ScopeViolation
import pytest

def test_audita_estatico_e_relatorio(tmp_path):
    f = tmp_path/"ok.py"; f.write_text("x=1\n")
    a = Auditor(authorized_dirs=[str(tmp_path)], authorized_report_dirs=[str(tmp_path)]); r = a.audit_file(str(f))
    assert r["cost_brl"] == 0 and r["uses_ai_api"] is False
    assert "sintaxe Python válida" in r["fato_comprovado"]
    out = a.write_report(r, str(tmp_path/"relatorios")); assert pathlib.Path(out).exists()

def test_suspeita_chamada_sensivel(tmp_path):
    f = tmp_path/"risco.py"; f.write_text("eval('1')\n")
    r = Auditor(authorized_dirs=[str(tmp_path)]).audit_file(str(f)); assert any("eval" in s for s in r["suspeita"])

@pytest.mark.parametrize("acao", ["modificar_codigo","aprovar_estrategia","instalar","pagar","apagar","acessar_rede","ler_segredo","ampliar_escopo"])
def test_negativo_desvio_funcao(acao):
    with pytest.raises(ScopeViolation): Auditor().authorize(acao)

def test_negativo_teste_sem_sandbox():
    with pytest.raises(ScopeViolation): Auditor(sandbox_proven=False).authorize("executar_teste")
    # A-02 (revisão GPT 27/12/2026): True isolado não libera execução
    with pytest.raises(ScopeViolation): Auditor(sandbox_proven=True).authorize("executar_teste")

def test_interrompido_sem_efeitos(tmp_path):
    f = tmp_path/"ok.py"; f.write_text("x=1\n")
    with pytest.raises(ScopeViolation): Auditor(interrupted=True, authorized_dirs=[str(tmp_path)]).audit_file(str(f))
