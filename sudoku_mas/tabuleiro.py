"""tabuleiro e estrutura do ambiente."""

from __future__ import annotations

from dataclasses import dataclass

TAMANHO = 9
LADO_BLOCO = 3
VALORES = frozenset(range(1, TAMANHO + 1))
VAZIO = 0

Posicao = tuple[int, int]


def posicoes() -> list[Posicao]:
    return [(linha, coluna) for linha in range(TAMANHO) for coluna in range(TAMANHO)]


def unidades_de(posicao: Posicao) -> tuple[frozenset[Posicao], ...]:
    """Linha, coluna e bloco da célula, sem a própria célula."""
    linha, coluna = posicao
    topo = (linha // LADO_BLOCO) * LADO_BLOCO
    esquerda = (coluna // LADO_BLOCO) * LADO_BLOCO
    mesma_linha = {(linha, c) for c in range(TAMANHO)}
    mesma_coluna = {(l, coluna) for l in range(TAMANHO)}
    mesmo_bloco = {
        (l, c) for l in range(topo, topo + LADO_BLOCO) for c in range(esquerda, esquerda + LADO_BLOCO)
    }
    return tuple(frozenset(u - {posicao}) for u in (mesma_linha, mesma_coluna, mesmo_bloco))


def vizinhos_de(posicao: Posicao) -> frozenset[Posicao]:
    """Células que compartilham uma restrição com a célula."""
    return frozenset().union(*unidades_de(posicao))


@dataclass(frozen=True)
class Tabuleiro:
    pistas: tuple[int, ...]

    @property
    def numero_de_pistas(self) -> int:
        return sum(valor != VAZIO for valor in self.pistas)

    def pista(self, posicao: Posicao) -> int:
        linha, coluna = posicao
        return self.pistas[linha * TAMANHO + coluna]

    @classmethod
    def de_texto(cls, texto: str) -> "Tabuleiro":
        """Recebe 81 dígitos em ordem de linha, com 0 nas células vazias."""
        texto = texto.strip()
        if len(texto) != TAMANHO * TAMANHO or not texto.isdigit():
            raise ValueError("O tabuleiro deve ter exatamente 81 dígitos, com 0 nas células vazias.")
        tabuleiro = cls(pistas=tuple(int(ch) for ch in texto))
        conflitos = conflitos_em({p: tabuleiro.pista(p) for p in posicoes()})
        if conflitos:
            raise ValueError(f"Pistas conflitantes: {conflitos[0]}")
        return tabuleiro


def conflitos_em(valores: dict[Posicao, int]) -> list[tuple[Posicao, Posicao]]:
    """Pares de células vizinhas com o mesmo valor."""
    conflitos = []
    for posicao, valor in valores.items():
        if valor == VAZIO:
            continue
        for vizinho in vizinhos_de(posicao):
            if vizinho > posicao and valores.get(vizinho) == valor:
                conflitos.append((posicao, vizinho))
    return conflitos


def solucao_valida(tabuleiro: Tabuleiro, valores: dict[Posicao, int]) -> bool:
    """Validador: todas as células preenchidas, sem conflitos e respeitando as pistas."""
    if any(valores[p] == VAZIO for p in posicoes()):
        return False
    if any(tabuleiro.pista(p) not in (VAZIO, valores[p]) for p in posicoes()):
        return False
    return not conflitos_em(valores)
