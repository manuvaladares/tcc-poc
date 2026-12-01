"""Executa o sistema multiagente nas instâncias e mostra as métricas.

As instâncias são lidas sempre de instancias/radcliffe.csv.

Uso:
    python executar.py                     # resumo por faixa de dificuldade
    python executar.py --detalhe           # uma linha por instância
    python executar.py --detalhe --mostrar-grade
"""

from __future__ import annotations

import argparse
import sys
import time
from statistics import mean

from sudoku_mas.instancias import carregar
from sudoku_mas.modelo import ModeloSudoku

ARQUIVO_INSTANCIAS = "instancias/radcliffe.csv"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--semente", type=int, default=42)
    parser.add_argument("--max-passos", type=int, default=500)
    parser.add_argument("--detalhe", action="store_true")
    parser.add_argument("--mostrar-grade", action="store_true")
    args = parser.parse_args()

    resultados: dict[str, list[dict]] = {}
    if args.detalhe:
        print(f"{'instância':<16}{'faixa':<8}{'nota':>5}{'pistas':>7}{'resultado':>13}{'passos':>7}"
              f"{'resolvidas':>11}{'mensagens':>10}{'verificações':>13}{'tempo (s)':>10}")
    for instancia in carregar(ARQUIVO_INSTANCIAS):
        modelo = ModeloSudoku(instancia.tabuleiro, seed=args.semente, max_passos=args.max_passos)
        inicio = time.perf_counter()
        motivo = modelo.executar()
        tempo = time.perf_counter() - inicio
        resultados.setdefault(instancia.nivel, []).append({
            "resolvido": motivo == "resolvido", "celulas": modelo.celulas_resolvidas, "passos": modelo.passo,
            "mensagens": modelo.correio.total, "verificacoes": modelo.verificacoes_total, "tempo": tempo,
        })
        if args.detalhe:
            print(f"{instancia.nome:<16}{instancia.nivel:<8}{instancia.nota:>5}{instancia.tabuleiro.numero_de_pistas:>7}"
                  f"{motivo:>13}{modelo.passo:>7}{modelo.celulas_resolvidas:>7}/81 {modelo.correio.total:>10}"
                  f"{modelo.verificacoes_total:>13}{tempo:>10.4f}")
            if args.mostrar_grade:
                print(modelo.grade_em_texto(), end="\n\n")

    print(f"\n{'faixa':<8}{'instâncias':>11}{'resolvidas':>11}{'células (média)':>17}{'passos':>8}"
          f"{'mensagens':>11}{'verificações':>14}{'tempo (s)':>11}")
    for nivel, lista in resultados.items():
        resolvidas = sum(r["resolvido"] for r in lista)
        print(f"{nivel:<8}{len(lista):>11}{resolvidas:>11}{mean(r['celulas'] for r in lista):>17.1f}"
              f"{mean(r['passos'] for r in lista):>8.1f}{mean(r['mensagens'] for r in lista):>11.0f}"
              f"{mean(r['verificacoes'] for r in lista):>14.0f}{mean(r['tempo'] for r in lista):>11.4f}")


if __name__ == "__main__":
    main()
