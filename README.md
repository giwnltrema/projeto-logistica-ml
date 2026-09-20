# Projeto de Logística — Modelagem e Implementação

Trabalho da disciplina **Data Project: Modeling & Implementation** (Faculdade Impacta, prof. Alex Torquato Souza Carneiro). O projeto segue a metodologia CRISP-DM e usa dados de cadeia de suprimentos para investigar um problema de logística.

## Contexto

A entrega parcial (09/10) cobre as duas primeiras etapas do CRISP-DM: entendimento do negócio e entendimento dos dados. A modelagem, a avaliação e o relatório final vêm nas etapas seguintes da disciplina.

O problema de negócio a ser modelado ainda está em definição pelo grupo. Esta seção será atualizada assim que a pergunta central for fechada.

## Dados

Base utilizada: [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) (Kaggle), com registros de pedidos, clientes, produtos, envios e prazos de entrega.

O arquivo é grande e não está versionado. Para reproduzir o trabalho, baixe o CSV no Kaggle (é preciso ter conta) e salve em `data/`.

## Estrutura

```
data/        dataset bruto e tratado (fora do controle de versão)
notebooks/   análise exploratória, preparação e modelagem
docs/        relatório parcial (17 itens do template da disciplina)
reports/     figuras e versões exportadas do relatório
```

- Relatório parcial: [`docs/relatorio_parcial.md`](docs/relatorio_parcial.md)
- Análise exploratória inicial: [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb)

## Como reproduzir

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/Scripts/activate    # Windows (Git Bash); em Linux/macOS: .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/01_eda.ipynb
```

## Cronograma

| Data  | Marco                                              |
|-------|----------------------------------------------------|
| 18/09 | Escolha do tema (Logística)                        |
| 09/10 | Relatório parcial (CRISP-DM, etapas 1 e 2)         |
| 28/11 | Relatório final                                    |
| 11/12 | Vídeo de apresentação (10 min)                     |

## Equipe

A divisão do trabalho por seção do relatório está abaixo. Cada frente pode ter mais de um integrante; os nomes serão preenchidos pelo grupo.

| Frente                         | Seções do relatório | Integrantes |
|--------------------------------|---------------------|-------------|
| Negócio e projeto extensionista | 1, 2, 3, 4, 5, 8    |             |
| Riscos e fontes de dados        | 6, 7, 9, 10         |             |
| Dicionário e qualidade          | 11, 12              |             |
| Viés e outliers                 | 13, 14              |             |
| EDA e insights                  | 15, 16, 17          |             |
| Consolidação e revisão final    | Todas               |             |
