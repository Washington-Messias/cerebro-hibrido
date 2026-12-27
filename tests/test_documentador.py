# tests/test_documentador.py
import sys
import pathlib
import copy

# Ajusta o caminho para a raiz do repositório (onde está o pacote `intelligence`)
ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import pytest
from intelligence.agents.documentador import Documentador, ScopeViolation, TIPOS_PERMITIDOS


@pytest.fixture
def doc():
    return Documentador()


def test_registrar_cria_seq_e_hashes(doc):
    reg = doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
    assert reg["seq"] == 1
    assert reg["previous_hash"] == "0" * 64
    assert isinstance(reg["content_hash"], str) and len(reg["content_hash"]) == 64
    assert isinstance(reg["record_hash"], str) and len(reg["record_hash"]) == 64


def test_cadeia_encadeia_e_verificacao(doc):
    r1 = doc.registrar(tipo="nota", origem="src1", conteudo={"x": 1})
    r2 = doc.registrar(tipo="evidencia", origem="src2", conteudo={"y": 2})
    assert r2["previous_hash"] == r1["record_hash"]
    assert doc.verificar_cadeia() is True


def test_verificar_cadeia_falha_ao_adulterar_conteudo(doc):
    doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
    # altera o conteúdo interno (não via API)
    doc._registros[0]["conteudo"]["a"] = 999  # adulteração interna (D-01)
    assert doc.verificar_cadeia() is False


def test_tipo_fora_do_template_levanta_excecao(doc):
    with pytest.raises(ScopeViolation):
        doc.registrar(tipo="invalido", origem="src", conteudo={})


def test_origem_vazia_levanta_excecao(doc):
    with pytest.raises(ScopeViolation):
        doc.registrar(tipo="nota", origem="", conteudo={})


def test_conteudo_nao_dict_levanta_excecao(doc):
    with pytest.raises(ScopeViolation):
        doc.registrar(tipo="nota", origem="src", conteudo=["lista"])


def test_corrigir_cria_novo_registro_sem_editar_original(doc):
    original = doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
    correcao = doc.corrigir(seq_original=1, origem="src2", conteudo={"a": 2})
    # original permanece intacto
    assert doc.exportar()[0]["conteudo"] == {"a": 1}
    # novo registro tem seq 2 e tipo correcao
    assert correcao["seq"] == 2
    assert correcao["tipo"] == "correcao"
    assert correcao["conteudo"] == {"corrige_seq": 1, "correcao": {"a": 2}}


def test_corrigir_seq_inexistente_levanta_excecao(doc):
    doc.registrar(tipo="nota", origem="src", conteudo={})
    with pytest.raises(ScopeViolation):
        doc.corrigir(seq_original=99, origem="src", conteudo={})


@pytest.mark.parametrize(
    "acao",
    [
        "editar",
        "apagar",
        "alterar_memoria_central",
        "executar",
        "acessar_segredo",
        "publicar",
        "ampliar_escopo",
    ],
)
def test_authorize_negado_para_acoes_proibidas(doc, acao):
    with pytest.raises(ScopeViolation):
        doc.authorize(acao)


def test_authorize_permitido_para_acoes_aceitas(doc):
    for acao in ("registrar", "corrigir_por_novo_registro", "verificar", "exportar"):
        # não deve levantar exceção
        doc.authorize(acao)


def test_exportar_nao_permite_mutar_interno(doc):
    doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
    exportado = doc.exportar()
    # tenta mutar a cópia retornada
    exportado[0]["conteudo"]["a"] = 999
    exportado.append({"seq": 999})
    # o estado interno permanece inalterado
    assert doc.exportar()[0]["conteudo"]["a"] == 1
    assert len(doc.exportar()) == 1
