"""Modelo (ambiente) do Sudoku multiagente no Mesa."""

from __future__ import annotations

import mesa

from sudoku_mas.agente import AgenteCelula
from sudoku_mas.mensagens import Correio
from sudoku_mas.tabuleiro import (
    LADO_BLOCO, TAMANHO, VAZIO, Tabuleiro, conflitos_em, posicoes, solucao_valida, unidades_de,
)


class ModeloSudoku(mesa.Model):
    def __init__(self, tabuleiro: str | Tabuleiro, seed: int | None = None, max_passos: int = 500) -> None:
        super().__init__(rng=seed)
        self.tabuleiro = tabuleiro if isinstance(tabuleiro, Tabuleiro) else Tabuleiro.de_texto(tabuleiro)
        self.max_passos = max_passos
        self.passo = 0
        self.motivo_parada: str | None = None

        self.celulas: dict[tuple[int, int], AgenteCelula] = {}
        for posicao in posicoes():
            self.celulas[posicao] = AgenteCelula(self, posicao, self.tabuleiro.pista(posicao))

        id_de = {posicao: agente.unique_id for posicao, agente in self.celulas.items()}
        vizinhanca: dict[int, frozenset[int]] = {}
        for posicao, agente in self.celulas.items():
            unidades = tuple(
                frozenset(id_de[p] for p in unidade) for unidade in unidades_de(posicao)
            )
            agente.conectar(unidades)
            vizinhanca[agente.unique_id] = agente.vizinhos
        self.correio = Correio(vizinhanca)

        self.datacollector = mesa.DataCollector(
            model_reporters={
                "mensagens_no_passo": lambda m: m.correio.enviadas_no_passo,
                "mensagens_total": lambda m: m.correio.total,
                "verificacoes_total": lambda m: m.verificacoes_total,
                "celulas_resolvidas": lambda m: m.celulas_resolvidas,
            }
        )

    @property
    def verificacoes_total(self) -> int:
        return sum(agente.verificacoes for agente in self.celulas.values())

    @property
    def celulas_resolvidas(self) -> int:
        return sum(agente.valor != VAZIO for agente in self.celulas.values())

    def valores(self) -> dict[tuple[int, int], int]:
        return {posicao: agente.valor for posicao, agente in self.celulas.items()}

    def resolvido(self) -> bool:
        return solucao_valida(self.tabuleiro, self.valores())

    def consistente(self) -> bool:
        """Sem domínios vazios e sem vizinhos fixados com o mesmo valor."""
        if any(agente.contradicao for agente in self.celulas.values()):
            return False
        return not conflitos_em(self.valores())

    def step(self) -> None:
        self.passo += 1
        self.correio.entregar()
        # Ordem aleatória, reproduzível pela semente. Como as mensagens só chegam
        # no passo seguinte, a ordem não altera o resultado da propagação.
        self.agents.shuffle_do("step")
        self.datacollector.collect(self)
        self._verificar_termino()

    def _verificar_termino(self) -> None:
        if any(agente.contradicao for agente in self.celulas.values()):
            self.motivo_parada = "contradicao"
        elif not self.correio.ha_mensagens_em_transito:
            # Nenhum agente mudou neste passo: ponto fixo da propagação.
            self.motivo_parada = "resolvido" if self.resolvido() else "ponto_fixo"
        elif self.passo >= self.max_passos:
            self.motivo_parada = "limite_de_passos"
        if self.motivo_parada is not None:
            self.running = False

    def executar(self) -> str:
        while self.running:
            self.step()
        return self.motivo_parada

    def grade_em_texto(self) -> str:
        linhas = []
        for linha in range(TAMANHO):
            if linha and linha % LADO_BLOCO == 0:
                linhas.append("------+-------+------")
            partes = []
            for coluna in range(TAMANHO):
                if coluna and coluna % LADO_BLOCO == 0:
                    partes.append("|")
                partes.append(str(self.celulas[(linha, coluna)].valor))
            linhas.append(" ".join(partes))
        return "\n".join(linhas)
