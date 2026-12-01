import unittest

from sudoku_mas.instancias import carregar
from sudoku_mas.mensagens import Correio
from sudoku_mas.modelo import ModeloSudoku
from sudoku_mas.tabuleiro import Tabuleiro, posicoes, vizinhos_de

# Tabuleiros do conjunto de Radcliffe (instancias/radcliffe.csv)
FACIL = "200000000900000840040080209000630900720009004010008002000790060070000000008000500"  # linha_1996365, nota 0.0
DIFICIL = "000000090900008400050600003001040900089000001000021006034080070006500000010000800"  # linha_851444, nota 5.9


class TestTabuleiro(unittest.TestCase):
    def test_cada_celula_tem_20_vizinhos(self):
        self.assertTrue(all(len(vizinhos_de(p)) == 20 for p in posicoes()))

    def test_rejeita_pistas_conflitantes(self):
        with self.assertRaisesRegex(ValueError, "conflitantes"):
            Tabuleiro.de_texto("11" + "0" * 79)

    def test_aceita_so_81_digitos_com_zero_para_vazio(self):
        com_pontos = FACIL.replace("0", ".")
        curto = FACIL[:80]
        with self.assertRaises(ValueError):
            Tabuleiro.de_texto(com_pontos)
        with self.assertRaises(ValueError):
            Tabuleiro.de_texto(curto)


class TestCorreio(unittest.TestCase):
    def test_recusa_envio_a_nao_vizinho(self):
        correio = Correio({1: frozenset({2}), 2: frozenset({1}), 3: frozenset()})
        dominio = frozenset({1})
        with self.assertRaises(ValueError):
            correio.enviar(1, 3, "dominio", dominio)

    def test_mensagem_so_chega_no_passo_seguinte(self):
        correio = Correio({1: frozenset({2}), 2: frozenset({1})})
        correio.entregar()
        correio.enviar(1, 2, "dominio", frozenset({1}))
        self.assertEqual(correio.receber(2), [])
        correio.entregar()
        self.assertEqual(len(correio.receber(2)), 1)
        self.assertEqual(correio.total_por_tipo["dominio"], 1)


class TestModelo(unittest.TestCase):
    def test_agentes_nao_guardam_referencias_a_outros_agentes(self):
        modelo = ModeloSudoku(FACIL, seed=1)
        for agente in modelo.celulas.values():
            self.assertTrue(all(isinstance(v, int) for v in agente.vizinhos))

    def test_resolve_nota_zero_por_propagacao(self):
        modelo = ModeloSudoku(FACIL, seed=1)
        self.assertEqual(modelo.executar(), "resolvido")
        self.assertGreater(modelo.correio.total, 0)
        self.assertGreater(modelo.verificacoes_total, 0)

    def test_tabuleiro_dificil_para_em_ponto_fixo_consistente(self):
        modelo = ModeloSudoku(DIFICIL, seed=1)
        self.assertEqual(modelo.executar(), "ponto_fixo")
        self.assertTrue(modelo.consistente())
        self.assertLess(modelo.celulas_resolvidas, 81)

    def test_mesma_semente_da_mesmos_resultados(self):
        a, b = ModeloSudoku(FACIL, seed=7), ModeloSudoku(FACIL, seed=7)
        a.executar(), b.executar()
        self.assertEqual((a.passo, a.correio.total, a.verificacoes_total),
                         (b.passo, b.correio.total, b.verificacoes_total))

    def test_coleta_metricas_por_passo(self):
        modelo = ModeloSudoku(FACIL, seed=1)
        modelo.executar()
        dados = modelo.datacollector.get_model_vars_dataframe()
        self.assertEqual(len(dados), modelo.passo)
        self.assertEqual(dados["mensagens_total"].iloc[-1], modelo.correio.total)


class TestInstancias(unittest.TestCase):
    def test_carrega_instancias_das_seis_faixas(self):
        instancias = carregar("instancias/radcliffe.csv")
        self.assertEqual(len({i.nivel for i in instancias}), 6)
        self.assertTrue(all(i.fonte.startswith("Radcliffe") for i in instancias))


if __name__ == "__main__":
    unittest.main()
