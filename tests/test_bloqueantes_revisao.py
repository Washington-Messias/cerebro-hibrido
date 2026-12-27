"""Testes de aceite dos 7 bloqueantes da revisão GPT de 27/12/2026.

P-01 Pesquisador, A-01/A-02 Auditor, M-01/M-02 Monitor,
D-01/D-02 Documentador. Reproduzíveis com unittest (sem pytest).
"""
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "intelligence" / "agents"))

from pesquisador import Researcher, CostNotProvenZero
from auditor import Auditor, ScopeViolation as AuditorViolation
from intelligence.agents.monitor import Monitor, ConfigMonitor, Evento, EstadoSaude
from intelligence.agents.documentador import Documentador, ScopeViolation as DocViolation


class TestP01Pesquisador(unittest.TestCase):
    def test_positivo_gratuidade_comprovada_custo_zero(self):
        out = Researcher().research("x", [{"title": "t", "source_url": "https://e.org",
                                           "claim": "c", "free_proof": "free tier docs"}])
        self.assertEqual(out["cost_brl"], 0)

    def test_negativo_sem_prova_nao_declara_zero(self):
        out = Researcher().research("x", [{"title": "t", "source_url": "https://e.org", "claim": "c"}])
        self.assertNotEqual(out["cost_brl"], 0)
        self.assertEqual(out["cost_status"], "NAO_VERIFICADO")

    def test_negativo_desconhecido_nao_e_gratuito(self):
        out = Researcher().research("x", [])
        self.assertNotEqual(out["cost_brl"], 0)
        self.assertEqual(out["cost_status"], "NAO_VERIFICADO")

    def test_negativo_sem_prova_com_possivel_despesa_suspende(self):
        with self.assertRaises(CostNotProvenZero):
            Researcher().research("x", [{"title": "t", "source_url": "https://e.org",
                                         "claim": "c", "cost_brl": 10}])


class TestA01AuditorDirs(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.tmp.name)
        self.dentro = self.base / "projeto"; self.dentro.mkdir()
        self.fora = self.base / "fora"; self.fora.mkdir()
        (self.dentro / "ok.py").write_text("x=1\n")
        (self.fora / "fora.py").write_text("x=1\n")
        self.aud = Auditor(authorized_dirs=[str(self.dentro)])

    def tearDown(self):
        self.tmp.cleanup()

    def test_positivo_dentro_do_autorizado(self):
        r = self.aud.audit_file(str(self.dentro / "ok.py"))
        self.assertEqual(r["cost_brl"], 0)

    def test_negativo_fora_da_lista(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self.fora / "fora.py"))

    def test_negativo_dotdot(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self.dentro / ".." / "fora" / "fora.py"))

    def test_negativo_symlink_externo(self):
        link = self.dentro / "link.py"
        link.symlink_to(self.fora / "fora.py")
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(link))

    def test_negativo_arquivo_segredo(self):
        (self.dentro / ".env").write_text("X=1\n")
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self.dentro / ".env"))


class TestA02AuditorSandbox(unittest.TestCase):
    def test_negativo_true_isolado_nao_libera(self):
        with self.assertRaises(AuditorViolation):
            Auditor(sandbox_proven=True).authorize("executar_teste")

    def test_positivo_estatica_sem_sandbox_funciona(self):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "ok.py"; f.write_text("x=1\n")
            r = Auditor(authorized_dirs=[d]).audit_file(str(f))
            self.assertIn("sintaxe Python válida", r["fato_comprovado"])


class TestM01MonitorHeartbeat(unittest.TestCase):
    def test_expirado_fonte_falha_e_global(self):
        m = Monitor(ConfigMonitor(cooldown_s=0.0))
        m.heartbeat("svc", ts=100.0)
        self.assertFalse(m.verificar_heartbeat("svc", agora=200.0, timeout_s=10))
        self.assertEqual(m._estado_fonte["svc"], EstadoSaude.FALHA)
        self.assertEqual(m.estado, EstadoSaude.FALHA)

    def test_novo_heartbeat_nao_recupera_automatico(self):
        m = Monitor(ConfigMonitor(cooldown_s=0.0, evidencias_recuperacao=2))
        m.heartbeat("svc", ts=100.0)
        m.verificar_heartbeat("svc", agora=200.0, timeout_s=10)
        m.heartbeat("svc", ts=201.0)
        self.assertEqual(m._estado_fonte["svc"], EstadoSaude.FALHA)
        self.assertEqual(m.estado, EstadoSaude.FALHA)

    def test_recuperacao_por_evidencias_recuperado_nao_ok(self):
        m = Monitor(ConfigMonitor(cooldown_s=0.0, evidencias_recuperacao=2))
        m.heartbeat("svc", ts=100.0)
        m.verificar_heartbeat("svc", agora=200.0, timeout_s=10)
        m.registrar(Evento("svc", "check", True, 201.0))
        self.assertEqual(m._estado_fonte["svc"], EstadoSaude.FALHA)
        m.registrar(Evento("svc", "check", True, 202.0))
        self.assertEqual(m._estado_fonte["svc"], EstadoSaude.RECUPERADO)
        self.assertNotEqual(m.estado, EstadoSaude.OK)
        m.registrar(Evento("svc", "check", True, 203.0))
        self.assertEqual(m._estado_fonte["svc"], EstadoSaude.OK)


class TestM02ConfigMonitor(unittest.TestCase):
    def test_positivo_valido(self):
        ConfigMonitor(limiar_falhas=1, janela_s=0.5, evidencias_recuperacao=1, cooldown_s=0.0)

    def test_negativos_zero_e_negativos(self):
        for kwargs in ({"limiar_falhas": 0}, {"limiar_falhas": -1}, {"limiar_falhas": 1.5},
                       {"janela_s": 0}, {"janela_s": -5.0},
                       {"evidencias_recuperacao": 0}, {"evidencias_recuperacao": -2},
                       {"cooldown_s": -1.0}):
            with self.assertRaises((ValueError, TypeError), msg=str(kwargs)):
                ConfigMonitor(**kwargs)


class TestD01DocumentadorEncapsulamento(unittest.TestCase):
    def test_alterar_original_nao_muda_armazenado(self):
        doc = Documentador()
        conteudo = {"a": {"b": 1}}
        doc.registrar(tipo="nota", origem="src", conteudo=conteudo)
        conteudo["a"]["b"] = 999
        self.assertEqual(doc.exportar()[0]["conteudo"], {"a": {"b": 1}})
        self.assertTrue(doc.verificar_cadeia())

    def test_alterar_exportacao_nao_muda_armazenado(self):
        doc = Documentador()
        doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
        exp = doc.exportar(); exp[0]["conteudo"]["a"] = 999; exp.clear()
        self.assertEqual(len(doc.exportar()), 1)
        self.assertTrue(doc.verificar_cadeia())

    def test_sem_remocao_reordenacao_publica(self):
        doc = Documentador()
        doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
        doc.registrar(tipo="nota", origem="src", conteudo={"a": 2})
        copia = doc.registros
        copia.pop(); copia.reverse()
        self.assertEqual([r["seq"] for r in doc.exportar()], [1, 2])
        self.assertTrue(doc.verificar_cadeia())

    def test_adulteracao_detectada(self):
        doc = Documentador()
        doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
        doc._registros[0]["conteudo"]["a"] = 999
        self.assertFalse(doc.verificar_cadeia())


class TestD02DocumentadorAuthorize(unittest.TestCase):
    def test_operacoes_publicas_passam_por_authorize(self):
        doc = Documentador()
        chamadas = []
        original = doc.authorize
        doc.authorize = lambda acao: (chamadas.append(acao), original(acao))[1]
        doc.registrar(tipo="nota", origem="src", conteudo={"a": 1})
        doc.corrigir(seq_original=1, origem="src", conteudo={"a": 2})
        doc.verificar_cadeia()
        doc.exportar()
        for esperada in ("registrar", "corrigir_por_novo_registro", "verificar", "exportar"):
            self.assertIn(esperada, chamadas)

    def test_negativos_recusados(self):
        doc = Documentador()
        for acao in ("editar", "apagar", "alterar_memoria_central", "ampliar_escopo"):
            with self.assertRaises(DocViolation):
                doc.authorize(acao)


class TestA01SegredoEmDiretorio(unittest.TestCase):
    """A-01 (revisão GPT 27/12/2026): segredo em componente do caminho,
    não só no nome do arquivo."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.tmp.name) / "projeto"
        self.base.mkdir()
        self.aud = Auditor(authorized_dirs=[str(self.base)])

    def tearDown(self):
        self.tmp.cleanup()

    def _criar(self, rel):
        p = self.base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x = 1\n")
        return p

    def test_positivo_arquivo_comum_autorizado(self):
        rel = self.aud.audit_file(str(self._criar("app.py")))
        self.assertIn("sintaxe Python válida", rel["fato_comprovado"])

    def test_negativo_dentro_de_secrets(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self._criar("secrets/producao/config.toml")))

    def test_negativo_dentro_de_credentials(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self._criar("credentials/app.json")))

    def test_negativo_env_production(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self._criar(".env.production")))

    def test_negativo_dentro_de_ssh(self):
        with self.assertRaises(AuditorViolation):
            self.aud.audit_file(str(self._criar(".ssh/config")))


if __name__ == "__main__":
    unittest.main()
