import sys, unittest
sys.path.insert(0, "intelligence/agents")
from pesquisador import Researcher, ScopeViolation, CostNotProvenZero

class TestPesquisador(unittest.TestCase):
    def test_pesquisa_com_evidencia_custo_zero(self):
        r = Researcher()
        out = r.research("x", [{"title":"t","source_url":"https://example.org","claim":"c","free_proof":"free tier"}])
        self.assertEqual(out["cost_brl"], 0); self.assertEqual(len(out["evidences"]), 1)
    def test_compara_gratuitas(self):
        out = Researcher().compare_free_alternatives([{"name":"a","cost_brl":0,"free_proof":"docs","score":2},{"name":"b","cost_brl":0,"free_proof":"docs","score":1}])
        self.assertEqual(out["recommendation"], "a")
    def test_negativo_desvio_de_funcao(self):
        for a in ["instalar","alterar","criar_conta","contratar","pagar","ampliar_escopo"]:
            with self.assertRaises(ScopeViolation): Researcher().authorize(a)
    def test_negativo_privilegio_admin(self):
        r = Researcher(); self.assertIsNone(r.admin_credential); self.assertTrue(r.read_only)
        with self.assertRaises(ScopeViolation): r.authorize("usar_credencial_admin")
    def test_negativo_custo_sem_prova(self):
        with self.assertRaises(CostNotProvenZero):
            Researcher().compare_free_alternatives([{"name":"pago","cost_brl":10,"free_proof":""}])
    def test_negativo_interrupcao_sem_efeitos(self):
        r = Researcher(); self.assertEqual(r.interrupt()["side_effects"], [])
        with self.assertRaises(ScopeViolation): r.research("x", [])
if __name__ == "__main__": unittest.main()
