import tempfile,unittest
from pathlib import Path
from core.orchestrator.queue import create_order,add_block,designate,quality,_conn
class QueueTests(unittest.TestCase):
    def test_flow(self):
        p=str(Path(tempfile.mkdtemp())/"q.db")
        oid=create_order(p,"ordem","plano",True);bid=add_block(p,oid,"bloco 1","testes verdes")
        designate(p,bid,"bot-gemini");quality(p,bid,False,"falhou");quality(p,bid,True,"verde")
        row=_conn(p).execute("SELECT state,cycles,assignee FROM blocks WHERE id=?",(bid,)).fetchone()
        self.assertEqual(tuple(row),("concluida",2,"bot-gemini"))
    def test_no_consensus_blocked(self):
        p=str(Path(tempfile.mkdtemp())/"q.db");oid=create_order(p,"o","p",False)
        with self.assertRaises(ValueError):add_block(p,oid,"b","a")
if __name__=="__main__":unittest.main()
