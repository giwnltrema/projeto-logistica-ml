# Projeto de Logística — Data Project: Modeling & Implementation

Projeto da disciplina **Data Project: Modeling & Implementation** (Faculdade Impacta), aplicando a metodologia **CRISP-DM** a um problema de **Logística**.

## 📂 Estrutura do repositório

```
projeto-logistica-ml/
├── data/          # datasets (brutos e tratados) — ver instruções abaixo
├── notebooks/      # notebooks Jupyter (EDA, preparação, modelagem)
├── reports/         # gráficos, exports e versões do relatório em PDF/DOCX
├── docs/            # relatório em Markdown, roteiro de entrevista, anotações
└── README.md
```

## 📊 Dataset

*(preencher depois que o grupo confirmar a escolha final)*

- Nome: `DataCo Supply Chain Dataset` (Kaggle) — sugestão inicial, sujeita a confirmação do grupo
- Link: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis
- Como obter: baixar manualmente do Kaggle (precisa de conta) e colocar o CSV dentro de `data/`. O arquivo não vai pro Git (ver `.gitignore`) por ser muito grande — cada um baixa localmente.

## 🚀 Como clonar e contribuir (mesmo sem experiência com Git)

1. Instale o [GitHub Desktop](https://desktop.github.com/) (interface visual, não precisa de terminal) **ou** use o terminal com `git clone <link-do-repo>`
2. Crie uma branch com seu nome antes de mexer: `git checkout -b seu-nome`
3. Faça as alterações, salve (`commit`) e suba (`push`) pra sua branch
4. Abra um Pull Request pra juntar com a branch principal (`main`) — assim a gente revisa antes de mesclar

Dúvida com Git, chama no grupo que ajudamos.

## 📅 Prazos

| Data | Entrega |
|---|---|
| 18/09 | Escolha final do tema (✅ Logística) |
| **09/10** | **Relatório Parcial (Etapas 1 e 2 do CRISP-DM)** |
| 28/11 | Relatório Final |
| 11/12 | Vídeo de Apresentação (10 min) |

## 👥 Divisão de frentes (relatório parcial)

| Frente | Responsável | Itens do relatório |
|---|---|---|
| A — Negócio + Extensionista | *(a definir)* | 1, 2, 3, 4, 5, 8 |
| B — Riscos + Fontes de Dados | *(a definir)* | 6, 7, 9, 10 |
| C — Dicionário + Qualidade | *(a definir)* | 11, 12 |
| D — Viés + Outliers | *(a definir)* | 13, 14 |
| E — EDA + Insights | *(a definir)* | 15, 16, 17 |
| F — Consolidação | *(a definir)* | Revisão final |

O relatório em si está em `docs/relatorio_parcial.md` — já com os 17 itens e sub-tópicos do modelo oficial do professor.
