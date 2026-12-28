import pathlib
import pytest
from intelligence.agents.auditor import Auditor, ScopeViolation

def _report(tmp_path):
    source = tmp_path / "src" / "mod.py"
    source.parent.mkdir()
    source.write_text("x = 1\n", encoding="utf-8")
    auditor = Auditor(authorized_dirs=[source.parent])
    return auditor, auditor.audit_file(str(source))

def test_relatorio_dentro_da_raiz_autorizada(tmp_path):
    auditor, report = _report(tmp_path)
    root = tmp_path / "reports"
    auditor.authorized_report_dirs = [root.resolve()]
    out = pathlib.Path(auditor.write_report(report, str(root / "bot")))
    assert out.exists()
    assert out.parent == (root / "bot").resolve()

def test_relatorio_fora_da_raiz_autorizada_e_bloqueado(tmp_path):
    auditor, report = _report(tmp_path)
    allowed = tmp_path / "allowed"
    auditor.authorized_report_dirs = [allowed.resolve()]
    with pytest.raises(ScopeViolation):
        auditor.write_report(report, str(tmp_path / "outside"))

def test_relatorio_sem_raiz_configurada_e_bloqueado(tmp_path):
    auditor, report = _report(tmp_path)
    with pytest.raises(ScopeViolation):
        auditor.write_report(report, str(tmp_path / "reports"))

def test_relatorio_existente_nao_e_sobrescrito(tmp_path):
    auditor, report = _report(tmp_path)
    root = tmp_path / "reports"
    auditor.authorized_report_dirs = [root.resolve()]
    out = pathlib.Path(auditor.write_report(report, str(root)))
    original = out.read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):
        auditor.write_report({**report, "alterado": True}, str(root))
    assert out.read_text(encoding="utf-8") == original
