"""Camada de mensagens entre agentes.

Regras:
- um agente só pode enviar mensagens a seus vizinhos;
- uma mensagem enviada no passo t só é entregue no passo t + 1;
- toda mensagem é contada, por tipo, no momento do envio.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Mensagem:
    remetente: int
    destinatario: int
    tipo: str
    conteudo: Any
    passo_envio: int


class Correio:
    def __init__(self, vizinhanca: dict[int, frozenset[int]]) -> None:
        self._vizinhanca = vizinhanca
        self._em_transito: list[Mensagem] = []
        self._caixas: dict[int, list[Mensagem]] = defaultdict(list)
        self.passo = 0
        self.total_por_tipo: Counter[str] = Counter()
        self.enviadas_no_passo = 0

    def enviar(self, remetente: int, destinatario: int, tipo: str, conteudo: Any) -> None:
        if destinatario not in self._vizinhanca[remetente]:
            raise ValueError(
                f"Agente {remetente} tentou enviar mensagem a {destinatario}, que não é seu vizinho."
            )
        self._em_transito.append(Mensagem(remetente, destinatario, tipo, conteudo, self.passo))
        self.total_por_tipo[tipo] += 1
        self.enviadas_no_passo += 1

    def entregar(self) -> int:
        """Início de um passo: move as mensagens em trânsito para as caixas de entrada."""
        entregues = len(self._em_transito)
        for mensagem in self._em_transito:
            self._caixas[mensagem.destinatario].append(mensagem)
        self._em_transito = []
        self.passo += 1
        self.enviadas_no_passo = 0
        return entregues

    def receber(self, agente: int) -> list[Mensagem]:
        """Esvazia e devolve a caixa de entrada do agente."""
        return self._caixas.pop(agente, [])

    @property
    def total(self) -> int:
        return sum(self.total_por_tipo.values())

    @property
    def ha_mensagens_em_transito(self) -> bool:
        return bool(self._em_transito)
