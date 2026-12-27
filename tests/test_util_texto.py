import sys; sys.path.insert(0,'intelligence/setor_desenvolvimento')
import unittest
from util_texto import slug


class TestSlug(unittest.TestCase):
    def test_ola_mundo(self):
        self.assertEqual(slug('Ola Mundo'), 'ola-mundo')

    def test_acao_reacao(self):
        self.assertEqual(slug('Acao & Reacao!'), 'acao-reacao')

    def test_espacos_duplos(self):
        self.assertEqual(slug('  Espacos  Duplos  '), 'espacos-duplos')

    def test_string_vazia(self):
        self.assertEqual(slug(''), '')


if __name__ == '__main__':
    unittest.main()
