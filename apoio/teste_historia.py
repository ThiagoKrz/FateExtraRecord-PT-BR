"""Confere o índice do modo História sem abrir o jogo nem alterar textos."""
import json
import unittest
from pathlib import Path

A = Path(__file__).resolve().parent


class Historia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dados = json.loads((A/'historia.json').read_text('utf-8'))
        cls.capitulos, cls.escolhas = dados['capitulos'], dados['escolhas']
        estrutura = json.loads((A/'estrutura.json').read_text('utf-8'))
        cls.chaves = {linha[0] for linhas in estrutura.values() for linha in linhas}
        cls.falas = [(k, m, tipo) for lista in cls.capitulos.values()
                     for _, tipo, passos in lista for k, m in passos]
        cls.mascara = {k: m for k, m, _ in cls.falas}
        cls.ordem = {k: i for i, (k, _, tipo) in enumerate(cls.falas) if not tipo}

    def test_ids(self):
        self.assertEqual(list(self.capitulos), [f'MS{i:02}' for i in range(9)])
        self.assertEqual(len(self.mascara), len(self.falas), 'ID repetido')
        self.assertLessEqual(set(self.mascara), self.chaves)
        self.assertTrue(all(0 < m < 64 for m in self.mascara.values()))

    def test_escolhas(self):
        for k, opcoes in self.escolhas.items():
            self.assertIn(k, self.mascara)
            self.assertGreater(len(opcoes), 1)
            for alvo, fora in opcoes:
                self.assertTrue(not alvo or alvo in self.mascara, k)
                self.assertNotIn(k, fora)
                self.assertNotIn(alvo, fora)
                self.assertLessEqual(set(fora), set(self.mascara))

    def test_marcos_da_historia(self):
        marcos = ['EVENT_00_01_01_0010', 'SCENE_00_0010_0010', 'EVENT_00_01_36_0010',
                  'SCENE_00_0130_0010', 'EVENT_00_02_09_0060', 'EVENT_00_02_14_0010']
        lugares = [self.ordem[k] for k in marcos]
        self.assertEqual(lugares, sorted(lugares))

    def test_rotas(self):
        for i, k in enumerate(('EVENT_01_05_07_0010', 'EVENT_01_05_07_0011', 'EVENT_01_05_07_0012')):
            self.assertEqual(self.mascara[k], 9 << i)


if __name__ == '__main__':
    unittest.main()
