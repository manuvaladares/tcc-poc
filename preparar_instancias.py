"""Sorteia instâncias do conjunto de Radcliffe (Kaggle) por faixa de dificuldade.

Fonte: "3 million Sudoku puzzles with ratings", David Radcliffe, Kaggle, CC0.
A nota de dificuldade (0 a 8,5) é calculada pela fonte com um resolvedor
automático. As faixas seguem Secrieru et al. (2025).

O sorteio usa semente fixa: a mesma semente sobre o mesmo arquivo gera sempre
as mesmas instâncias. Os experimentos leem apenas o arquivo gerado.

O conjunto completo é lido de dados/sudoku-3m.csv, e as instâncias sorteadas
são gravadas em instancias/radcliffe.csv.

Uso:
    python preparar_instancias.py
    python preparar_instancias.py --por-faixa 100 --semente 42
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import sys
from collections.abc import Sequence

from sudoku_mas.tabuleiro import Tabuleiro

FONTE = "Radcliffe (2020), Kaggle, CC0"
FAIXAS = ["0-1", "1,1-2", "2,1-3", "3,1-4", "4,1-5", "5,1-9"]
ARQUIVO_CONJUNTO = "dados/sudoku-3m.csv"
ARQUIVO_INSTANCIAS = "instancias/radcliffe.csv"


def faixa_de(nota: float) -> str:
    """Faixa da nota de dificuldade, como em Secrieru et al. (2025)."""
    if nota <= 1:
        return FAIXAS[0]
    if nota > 5:
        return FAIXAS[-1]
    return FAIXAS[math.ceil(nota) - 1]


def coluna(cabecalho: Sequence[str] | None, nome: str) -> str:
    if not cabecalho:
        raise ValueError("O arquivo não tem linha de cabeçalho.")
    for c in cabecalho:
        if c.strip().lower() == nome:
            return c
    raise ValueError(f"Coluna '{nome}' não encontrada. Colunas do arquivo: {cabecalho}")


def sortear(caminho: str, por_faixa: int, semente: int) -> tuple[dict[str, list[tuple[str, str, str]]], dict[str, int]]:
    """Amostragem de reservatório por faixa: lê o arquivo uma vez, sem carregá-lo inteiro."""
    rng = random.Random(semente)
    escolhidas: dict[str, list[tuple[str, str, str]]] = {f: [] for f in FAIXAS}
    vistas = dict.fromkeys(FAIXAS, 0)
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        col_tabuleiro = coluna(leitor.fieldnames, "puzzle")
        col_nota = coluna(leitor.fieldnames, "difficulty")
        for numero, linha in enumerate(leitor, start=2):  # linha 1 é o cabeçalho
            nota = linha[col_nota].strip()
            faixa = faixa_de(float(nota))
            item = (f"linha_{numero}", nota, linha[col_tabuleiro].strip().replace(".", "0"))
            vistas[faixa] += 1
            if len(escolhidas[faixa]) < por_faixa:
                escolhidas[faixa].append(item)
            else:
                j = rng.randrange(vistas[faixa])
                if j < por_faixa:
                    escolhidas[faixa][j] = item
    return escolhidas, vistas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--por-faixa", type=int, default=100)
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    escolhidas, vistas = sortear(ARQUIVO_CONJUNTO, args.por_faixa, args.semente)
    with open(ARQUIVO_INSTANCIAS, "w", encoding="utf-8", newline="") as saida:
        escritor = csv.writer(saida, delimiter=";")
        escritor.writerow(["nome", "fonte", "nivel", "nota", "tabuleiro"])
        for faixa in FAIXAS:
            for nome, nota, texto in escolhidas[faixa]:
                Tabuleiro.de_texto(texto)  # valida antes de gravar
                escritor.writerow([nome, FONTE, faixa, nota, texto])
            print(f"faixa {faixa:>6}: {vistas[faixa]:>9} no conjunto, {len(escolhidas[faixa])} sorteadas")
    print(f"Gravado em {ARQUIVO_INSTANCIAS} (semente {args.semente}).")


if __name__ == "__main__":
    main()
