"""Leitura do arquivo de instâncias."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from sudoku_mas.tabuleiro import Tabuleiro


@dataclass(frozen=True)
class Instancia:
    nome: str
    fonte: str
    nivel: str
    nota: float
    tabuleiro: Tabuleiro


def carregar(caminho: str | Path) -> list[Instancia]:
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return [
            Instancia(
                linha["nome"], linha["fonte"], linha["nivel"], float(linha["nota"]),
                Tabuleiro.de_texto(linha["tabuleiro"]),
            )
            for linha in csv.DictReader(arquivo, delimiter=";")
        ]
