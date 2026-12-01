import csv
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

import executar
import preparar_instancias
from preparar_instancias import FAIXAS

FACIL_PONTOS = "2........9.....84..4..8.2.9...63.9..72...9..4.1...8..2...79..6..7.........8...5.."  # formato original do conjunto de Radcliffe


def saida_em_memoria() -> io.TextIOWrapper:
    """Substituto da saída padrão que, como ela, aceita reconfigure()."""
    return io.TextIOWrapper(io.BytesIO(), encoding="utf-8")


def texto_de(saida: io.TextIOWrapper) -> str:
    saida.flush()
    return saida.buffer.getvalue().decode("utf-8")


class TestExecutar(unittest.TestCase):
    def test_mostra_detalhe_e_resumo_das_seis_faixas(self):
        saida = saida_em_memoria()
        argumentos = ["executar.py", "--max-passos", "3", "--detalhe", "--mostrar-grade"]
        with mock.patch.object(sys, "argv", argumentos), mock.patch.object(sys, "stdout", saida):
            executar.main()
        texto = texto_de(saida)
        self.assertIn("instância", texto)
        self.assertTrue(all(faixa in texto for faixa in FAIXAS))


class TestPrepararInstancias(unittest.TestCase):
    def test_grava_arquivo_com_as_instancias_sorteadas(self):
        with tempfile.TemporaryDirectory() as pasta:
            conjunto = os.path.join(pasta, "conjunto.csv")
            destino = os.path.join(pasta, "instancias.csv")
            with open(conjunto, "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["id", "puzzle", "solution", "clues", "difficulty"])
                for i in range(60):
                    w.writerow([i, FACIL_PONTOS, "", 30, (i % 9) * 1.0])

            saida = saida_em_memoria()
            with mock.patch.object(preparar_instancias, "ARQUIVO_CONJUNTO", conjunto), \
                    mock.patch.object(preparar_instancias, "ARQUIVO_INSTANCIAS", destino), \
                    mock.patch.object(sys, "argv", ["preparar_instancias.py", "--por-faixa", "2"]), \
                    mock.patch.object(sys, "stdout", saida):
                preparar_instancias.main()

            with open(destino, encoding="utf-8", newline="") as f:
                linhas = list(csv.DictReader(f, delimiter=";"))
        self.assertEqual(len(linhas), 2 * len(FAIXAS))
        self.assertEqual({linha["nivel"] for linha in linhas}, set(FAIXAS))
        self.assertTrue(all("." not in linha["tabuleiro"] for linha in linhas))
        self.assertIn("Gravado em", texto_de(saida))


if __name__ == "__main__":
    unittest.main()
