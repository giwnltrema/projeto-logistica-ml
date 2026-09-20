# Projeto de Logística — Análise de Supply Chain com CRISP-DM

Projeto da disciplina **Data Project: Modeling & Implementation** (Faculdade Impacta, prof. Alex Torquato Souza Carneiro), aplicando a metodologia **CRISP-DM** a um problema de logística, com base no [DataCo Smart Supply Chain Dataset](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis).

## Sumário

- [Sobre o projeto](#sobre-o-projeto)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Dataset](#dataset)
- [Configuração do ambiente](#configuração-do-ambiente)
- [Fluxo de trabalho com Git](#fluxo-de-trabalho-com-git)
- [Cronograma](#cronograma)
- [Equipe](#equipe)

## Sobre o projeto

O objetivo é aplicar as duas primeiras etapas do CRISP-DM — *Business Understanding* e *Data Understanding* — a um cenário de logística e cadeia de suprimentos, culminando em um relatório parcial e, na sequência, na modelagem e no relatório final da disciplina.

O documento de referência da entrega parcial está em [`docs/relatorio_parcial.md`](docs/relatorio_parcial.md), estruturado nos 17 itens definidos pelo professor.

## Estrutura do repositório

```
projeto-logistica-ml/
├── data/                  dataset bruto e tratado (não versionado, ver .gitignore)
├── notebooks/             notebooks de EDA, preparação e modelagem
├── reports/               gráficos, exports e versões do relatório
├── docs/                  relatório em Markdown e anotações do grupo
├── requirements.txt       dependências Python do projeto
└── README.md
```

## Dataset

- **Nome:** DataCo Smart Supply Chain Dataset
- **Fonte:** [Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)
- **Acesso:** requer conta no Kaggle. Baixe o CSV manualmente e salve em `data/`.

O arquivo não é versionado no Git por ser grande demais (ver `.gitignore`) — cada integrante baixa a própria cópia local.

## Configuração do ambiente

```bash
python -m venv .venv
source .venv/Scripts/activate   # Windows (Git Bash)
# source .venv/bin/activate      # Linux/macOS

pip install -r requirements.txt
jupyter notebook notebooks/01_eda.ipynb
```

## Fluxo de trabalho com Git

1. Clone o repositório: `git clone <url-do-repo>`
2. Crie uma branch a partir da `main` com seu nome: `git checkout -b nome-sobrenome`
3. Faça commits das suas alterações e envie a branch: `git push -u origin nome-sobrenome`
4. Abra um Pull Request para `main` — o grupo revisa antes de mesclar

Dúvidas sobre Git, alinhar com o grupo.

## Cronograma

| Data | Entrega |
|---|---|
| 18/09 | Escolha final do tema (Logística) |
| **09/10** | **Relatório Parcial (Etapas 1 e 2 do CRISP-DM)** |
| 28/11 | Relatório Final |
| 11/12 | Vídeo de apresentação (10 min) |

## Equipe

| Frente | Responsável | Seções do relatório |
|---|---|---|
| A — Negócio e Extensionista | *a definir* | 1, 2, 3, 4, 5, 8 |
| B — Riscos e Fontes de Dados | *a definir* | 6, 7, 9, 10 |
| C — Dicionário e Qualidade | *a definir* | 11, 12 |
| D — Viés e Outliers | *a definir* | 13, 14 |
| E — EDA e Insights | *a definir* | 15, 16, 17 |
| F — Consolidação | *a definir* | Revisão final |
