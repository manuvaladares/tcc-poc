# PoC: Sudoku como DisCSP em um sistema multiagente (Mesa)

Prova de conceito do TCC *Problema de Satisfação de Restrições em Ambiente
Multiagente: um Estudo Aplicado ao Sudoku* (Engenharia de Software, FCTE/UnB).

Cada célula do tabuleiro é um agente. Os agentes só conhecem o próprio domínio
e o que recebem dos vizinhos (mesma linha, coluna ou bloco), e só se comunicam
por mensagens. Nesta primeira PoC, eles resolvem o tabuleiro apenas por
propagação local, com as regras de candidato único e de valor único na unidade.

## Executar

Com Python 3.12:

```powershell
pip install -r requirements.txt
python executar.py --mostrar-grade
python -m unittest discover -v
```

Com Docker (ambiente fixo, recomendado para os experimentos):

```powershell
docker build -t tcc-poc .
docker run --rm tcc-poc                                   # testes
docker run --rm tcc-poc python executar.py --mostrar-grade
```

Opções do executor: `--semente` e `--max-passos`. As instâncias são lidas sempre de
`instancias/radcliffe.csv`.

## Qualidade do código

A cada *push* na `main`, a ação do GitHub em `.github/workflows/sonar.yml` executa os testes
com o coverage.py e envia o código e o relatório de cobertura ao
[SonarQube Cloud](https://sonarcloud.io/project/overview?id=manuvaladares_tcc-poc).
Para medir a cobertura localmente:

```powershell
pip install coverage
python -m coverage run -m unittest discover
python -m coverage report
```

## Instâncias

As instâncias vêm do conjunto *3 million Sudoku puzzles with ratings*, de David
Radcliffe (Kaggle, licença CC0). A nota de dificuldade (0 a 8,5) é calculada
pela fonte com um resolvedor automático, e as faixas seguem Secrieru et al.
(2025): 0-1, 1,1-2, 2,1-3, 3,1-4, 4,1-5 e 5,1-9.

1. Baixe o CSV do Kaggle para a pasta `dados/`, com o nome `sudoku-3m.csv` (fora do Git).
2. Sorteie as instâncias com semente fixa:

```powershell
python preparar_instancias.py --por-faixa 100 --semente 42
python executar.py            # resumo por faixa
python executar.py --detalhe  # uma linha por instância
```

O arquivo `instancias/radcliffe.csv` gerado é versionado; os experimentos leem só ele.

## Estrutura

| Arquivo | Responsabilidade |
|---|---|
| `sudoku_mas/tabuleiro.py` | Leitura do tabuleiro, unidades, vizinhança e validador |
| `sudoku_mas/mensagens.py` | Camada de mensagens: só entre vizinhos, entrega no passo seguinte, contagem por tipo |
| `sudoku_mas/agente.py` | Agente de célula: visão local e regras de propagação |
| `sudoku_mas/modelo.py` | Modelo do Mesa: cria e conecta os agentes, ativa, coleta métricas e verifica o término |
| `sudoku_mas/instancias.py` | Leitura do arquivo de instâncias |
| `preparar_instancias.py` | Sorteia instâncias do conjunto de Radcliffe por faixa de dificuldade |
| `executar.py` | Executa as instâncias e mostra as métricas |
| `instancias/radcliffe.csv` | Instâncias sorteadas: `nome;fonte;nivel;nota;tabuleiro` (nível = faixa da nota) |
| `tests/` | Testes |

## Métricas

- **Mensagens**: total enviado, por tipo (nesta PoC, só `dominio`).
- **Restrições verificadas**: cada comparação entre o domínio do agente e a
  informação de um vizinho.
- **Passos**, **células resolvidas** e **tempo de execução** (depende do hardware).
- **Resultado**: `resolvido`, `ponto_fixo` (a propagação parou antes de
  resolver), `contradicao` ou `limite_de_passos`.
