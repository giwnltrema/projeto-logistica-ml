# Projeto de Logística — Modelagem e Implementação

Trabalho da disciplina **Data Project: Modeling & Implementation** (Faculdade Impacta, prof. Alex Torquato Souza Carneiro). O projeto segue a metodologia CRISP-DM e usa dados de cadeia de suprimentos para investigar um problema de logística.

## Contexto

**Problema:** prever, no momento do pedido, se ele vai chegar atrasado (`Late_delivery_risk`, classificação binária), para a operação agir antes do envio.

**Resultado:** o modelo campeão (HistGradientBoosting, 14 variáveis conhecidas no momento do pedido) atinge os critérios de aceite na base de teste — recall da classe "atraso" ≥ 0,80, precisão ≥ 0,67 e AUC ≥ 0,75. Os números exatos estão em `reports/metricas_teste_limiar_recall80.csv`.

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
- Análise exploratória: [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb) e figuras do relatório em [`notebooks/01b_figuras_eda.ipynb`](notebooks/01b_figuras_eda.ipynb)
- Preparação dos dados: [`notebooks/Preparação_Dados.ipynb`](notebooks/Preparação_Dados.ipynb)
- Modelagem e avaliação: [`notebooks/03_modelagem_avaliacao.ipynb`](notebooks/03_modelagem_avaliacao.ipynb) (gera `models/modelo_risco_atraso.joblib`, as figuras `reports/figures/m*.png` e as tabelas `reports/*.csv`)
- Implantação (pontuação em lote): [`src/pontuar_pedidos.py`](src/pontuar_pedidos.py)
- Implantação (API REST em FastAPI + Docker): [`src/api.py`](src/api.py), [`Dockerfile`](Dockerfile)
- Validações extras (por pedido, teste temporal, Standard Class): [`src/validacoes_complementares.py`](src/validacoes_complementares.py)
- Relatório final: gerado no modelo oficial da disciplina por [`reports/montar_relatorio/montar.py`](reports/montar_relatorio/montar.py)

## Como reproduzir

Requer Python 3.10 ou superior.

```bash
python -m venv .venv
source .venv/Scripts/activate    # Windows (Git Bash); em Linux/macOS: .venv/bin/activate
pip install -r requirements.txt
jupyter notebook notebooks/01_eda.ipynb

# modelagem completa (alguns minutos) e relatório final
jupyter nbconvert --to notebook --execute --inplace notebooks/01b_figuras_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_modelagem_avaliacao.ipynb
cd reports/montar_relatorio && python montar.py caminho/modelo_relatorio_final_crispdm_dpmi.docx ../Relatorio_Final.docx

# pontuar pedidos novos
python src/pontuar_pedidos.py pedidos.csv saida.csv
```

### API (Docker)

Com o modelo gerado (`models/modelo_risco_atraso.joblib`):

```bash
docker build --target teste -t risco-teste .   # roda os testes dentro do build
docker build -t risco-atraso .
docker run --rm -p 127.0.0.1:8000:8000 risco-atraso   # documentação em http://localhost:8000/docs
```

`GET /saude` mostra o modelo e o limiar; `POST /prever` recebe `{"pedidos": [ ... ]}` com as colunas do DataCo (`order date (DateOrders)`, `Days for shipment (scheduled)`, `Shipping Mode`, `Order Region`, `Market`, `Type`, `Customer Segment`, `Department Name`, `Category Name`, `Order Item Quantity`, `Order Item Discount Rate`, `Sales` e, opcionalmente, `Order Id`) e devolve probabilidade, risco e ação sugerida.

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
