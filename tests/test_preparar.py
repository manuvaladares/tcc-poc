import csv
import os
import tempfile
import unittest

from preparar_instancias import faixa_de, sortear

FACIL_PONTOS = "2........9.....84..4..8.2.9...63.9..72...9..4.1...8..2...79..6..7.........8...5.."  # formato original do conjunto de Radcliffe


class TestPreparar(unittest.TestCase):
    def test_faixas_de_secrieru(self):
        self.assertEqual([faixa_de(n) for n in (0, 1.0, 1.1, 2.0, 3.5, 5.0, 5.1, 8.5)],
                         ["0-1", "0-1", "1,1-2", "1,1-2", "3,1-4", "4,1-5", "5,1-9", "5,1-9"])

    def test_sorteio_reproduzivel_e_converte_ponto_em_zero(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "mini.csv")
            with open(caminho, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["id", "puzzle", "solution", "clues", "difficulty"])
                for i in range(50):
                    w.writerow([i, FACIL_PONTOS, "", 30, (i % 9) * 1.0])
            a, _ = sortear(caminho, por_faixa=2, semente=42)
            b, _ = sortear(caminho, por_faixa=2, semente=42)
            self.assertEqual(a, b)
            self.assertTrue(all(len(v) == 2 for v in a.values()))
            self.assertTrue(all("." not in t for v in a.values() for _, _, t in v))


if __name__ == "__main__":
    unittest.main()
