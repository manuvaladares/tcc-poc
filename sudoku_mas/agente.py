"""Agente de célula: um agente por variável do DisCSP.

Visão local: o agente conhece apenas o próprio domínio e o último domínio que
recebeu de cada vizinho. Ele guarda os identificadores dos vizinhos, nunca
referências aos outros agentes, e só se comunica pelo Correio.

Regras de propagação (PoC 1):
- eliminação: remove do próprio domínio os valores já fixados por vizinhos;
- candidato único (naked single): domínio com um só valor = célula fixada;
- valor único na unidade (hidden single): se um valor do domínio não cabe em
  nenhum outro agente de uma unidade, o agente fixa esse valor.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import mesa

from sudoku_mas.tabuleiro import VALORES, VAZIO

if TYPE_CHECKING:
    from sudoku_mas.modelo import ModeloSudoku

TIPO_DOMINIO = "dominio"


class AgenteCelula(mesa.Agent):
    def __init__(self, model: "ModeloSudoku", posicao: tuple[int, int], pista: int) -> None:
        super().__init__(model)
        self.posicao = posicao
        self.pista = pista != VAZIO
        self.dominio: set[int] = {pista} if self.pista else set(VALORES)
        self.unidades: tuple[frozenset[int], ...] = ()  # ids dos vizinhos por unidade
        self.vizinhos: frozenset[int] = frozenset()
        self.visao: dict[int, frozenset[int]] = {}
        self.verificacoes = 0  # restrições verificadas por este agente
        self.mudou = False
        self.contradicao = False
        self._anunciou = False

    def conectar(self, unidades: tuple[frozenset[int], ...]) -> None:
        """Chamado pelo ambiente na criação: define com quem o agente se relaciona."""
        self.unidades = unidades
        self.vizinhos = frozenset().union(*unidades)

    @property
    def valor(self) -> int:
        """Valor da célula, ou VAZIO (0) enquanto houver mais de um candidato."""
        return next(iter(self.dominio)) if len(self.dominio) == 1 else VAZIO

    def step(self) -> None:
        for mensagem in self.model.correio.receber(self.unique_id):
            self.visao[mensagem.remetente] = mensagem.conteudo

        antes = frozenset(self.dominio)
        if not self.pista:
            self._eliminar_valores_fixados()
            if self.valor == VAZIO and self.dominio:
                self._valor_unico_na_unidade()

        self.contradicao = not self.dominio
        self.mudou = frozenset(self.dominio) != antes
        if self.mudou or not self._anunciou:
            self._anunciar()

    def _conhecido(self, vizinho: int) -> frozenset[int]:
        return self.visao.get(vizinho, VALORES)

    def _eliminar_valores_fixados(self) -> None:
        for vizinho in self.vizinhos:
            self.verificacoes += 1
            dominio_vizinho = self._conhecido(vizinho)
            if len(dominio_vizinho) == 1:
                self.dominio -= dominio_vizinho

    def _valor_unico_na_unidade(self) -> None:
        for unidade in self.unidades:
            for valor in sorted(self.dominio):
                cabe_em_outro = False
                for vizinho in unidade:
                    self.verificacoes += 1
                    if valor in self._conhecido(vizinho):
                        cabe_em_outro = True
                        break
                if not cabe_em_outro:
                    self.dominio = {valor}
                    return

    def _anunciar(self) -> None:
        conteudo = frozenset(self.dominio)
        for vizinho in sorted(self.vizinhos):
            self.model.correio.enviar(self.unique_id, vizinho, TIPO_DOMINIO, conteudo)
        self._anunciou = True
