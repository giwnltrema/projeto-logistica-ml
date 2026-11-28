"""Texto das etapas 1 a 3 (base: relatório parcial v4 + rascunho do grupo no modelo final + correções da avaliação)."""
from docx_util import PENDENTE as P


def _v(x):
    return f"{x:.2f}".replace(".", ",")


def _p(x):
    return f"{x:.1%}".replace(".", ",")


def secao_1_1(w):
    w.bullets([
        "**Tema do Projeto:** previsão do risco de atraso na entrega de pedidos em uma cadeia de suprimentos global, com a metodologia CRISP-DM (classificação binária).",
        "**Nome / Número da Equipe:** Commit & Chora — equipe nº 12.",
        "**Stakeholders Interessados:** times de operações e logística, que decidem o modal de envio e a prioridade de expedição; área comercial/atendimento, que absorve a insatisfação do cliente quando o pedido atrasa; e a gestão, interessada em reduzir o frete expresso usado para compensar atrasos.",
        "**Público Impactado:** os clientes que compram os produtos (recebem ou não no prazo prometido), a equipe de expedição e as transportadoras parceiras.",
    ])


def secao_1_2(w):
    w.p("**Setor e organização estudada.** O problema se insere na logística de distribuição do varejo com venda a distância (e-commerce e venda B2B), em que o pedido é registrado, recebe um prazo prometido conforme o modal de envio contratado (Standard Class, Second Class, First Class ou Same Day) e segue para expedição e transporte. A base usada é o **DataCo Smart Supply Chain Dataset** (Kaggle), que reproduz a operação de uma empresa de varejo/distribuição com 180.519 itens de pedido entre 2015 e 2018, clientes cadastrados nos EUA e em Porto Rico e entregas para 164 países. Por ser uma base pública e histórica, o contexto operacional foi reconstruído a partir dos próprios dados e validado com o parceiro extensionista descrito abaixo.")
    w.p("**Situação atual.** O atraso é acompanhado de forma retroativa: o indicador `Late_delivery_risk` só é conhecido depois da entrega. A taxa de atraso ficou acima de 50% em todos os anos da base (de 54,45% a 56,29%), o que mostra um problema estrutural e não um pico isolado. Não há, na base, nenhum sinal de uma camada preditiva antes do envio.")
    w.p("**Parceiro extensionista (Carga Extensionista obrigatória).**")
    w.bullets([
        "**Empresa:** Bem Mais Hortifruti — distribuidora de frutas, legumes e verduras no centro de São Paulo, que atende cerca de 18 a 19 clientes recorrentes (restaurantes, padarias, comércios e casas de repouso), com média de 10 pedidos de entrega por dia.",
        "**Entrevistada:** Yara Ferreira, responsável pela parte administrativa — recebe e monta os pedidos, controla pagamentos e emite as notas aos clientes.",
        "**Formato:** entrevista presencial conduzida por Jonatas Nascimento, integrante do grupo, gravada em vídeo em 20/11/2026, com os gráficos do projeto apresentados no notebook; autorização de gravação e de uso de imagem dada em voz alta no início.",
        "**Como o problema aparece no parceiro:** os pedidos chegam todos por WhatsApp até cerca de 20h do dia anterior; a equipe compra e separa no entreposto e entrega por rota, em dias combinados com cada cliente. O caminhão só sai depois de carregado com todos os pedidos, então um pedido urgente fora da rota ou um pedido com muitos itens pequenos atrasa a saída e, com ela, **todos os clientes do dia**. Segundo a entrevistada, isso acontece \"com bastante frequência\", mas a empresa não mede a taxa de atraso.",
    ])
    w.p("O parceiro não fornece dados para o treino (o modelo é treinado na base DataCo, de uma distribuidora de outro porte e ramo); o papel dele é **validar se o problema, as variáveis e a forma de uso propostas fazem sentido numa operação real**. O registro completo da atividade está na seção 6.2.")


def secao_1_3(w):
    w.bullets([
        "**Problema principal:** no momento em que o pedido é processado, não existe forma de saber quais pedidos têm maior risco de chegar atrasados ao cliente. Sem isso, não há ação preventiva (mudar o modal, priorizar a expedição, avisar o cliente antes).",
        "**Evidências:** na base, 98.977 dos 180.519 itens (54,8%) estão marcados como atrasados. A EDA mostrou que `Late_delivery_risk` é uma recodificação direta de `Delivery Status` e que comparar `Days for shipping (real)` com o prazo programado reproduz o alvo em 97,5% das linhas e identifica 100% dos atrasos — ou seja, a informação de atraso só existe **depois** da entrega.",
        "**Impactos atuais:** frete expresso para compensar atrasos, contatos de reclamação no atendimento, risco de cancelamento e devolução. A literatura de e-commerce aponta o prazo de entrega como um dos principais fatores da experiência de compra, e mostra que o atraso pesa muito mais na satisfação do que a entrega antecipada ajuda.",
        "**Quem é afetado:** o cliente final, a equipe de atendimento e a área financeira.",
        "**Como é tratado hoje e limitações:** de forma reativa, depois que o atraso aconteceu. A escolha do modal não considera um risco calculado antes do envio — e a EDA mostrou que justamente os modais mais rápidos (First e Second Class) são os que mais atrasam, o que sugere prazos prometidos curtos demais para a capacidade real da operação.",
    ])


def secao_1_4(w, recall_min, precisao_min, auc_min, taxa_base):
    w.bullets([
        "**Objetivo principal:** desenvolver um modelo de classificação que, usando apenas informações conhecidas no momento do pedido, indique se o pedido tem alto risco de atraso na entrega.",
        "**Objetivos secundários:** identificar os fatores mais associados ao atraso e propor ações de mitigação para os pedidos sinalizados (revisão do modal ou do prazo prometido, prioridade na expedição, aviso antecipado ao cliente).",
        f"**Métricas de sucesso:** o foco é **não deixar passar pedidos que vão atrasar**, por isso a métrica principal é o **Recall da classe \"atraso\"**, acompanhada de Precisão, F1-score e AUC-ROC. A acurácia é registrada, mas não decide (o alvo é quase equilibrado e um modelo que marca tudo como atraso já acerta {_p(taxa_base)}).",
    ])
    w.p("**Critérios de aceitação (fixados antes da avaliação na base de teste):**", espaco_depois=3)
    w.bullets([
        f"**Recall da classe \"atraso\" ≥ {_v(recall_min)}** — o modelo deve sinalizar pelo menos 80% dos pedidos que de fato atrasam;",
        f"**Precisão acima da taxa de atraso da base ({_p(taxa_base)})** — o modelo precisa ser melhor do que simplesmente alertar todos os pedidos; sem essa trava, prever \"atraso\" para todos atingiria recall 1,0 e não teria utilidade operacional;",
        f"**AUC-ROC ≥ {_v(auc_min)}** — capacidade mínima de ordenar os pedidos do maior para o menor risco;",
        "**Sem vazamento:** nenhuma variável disponível só depois do envio pode entrar no modelo;",
        "**Validação com o parceiro extensionista** da utilidade do alerta (seção 6.2) e relatório com as 6 etapas do CRISP-DM completas.",
    ])


def secao_1_5(w):
    w.p("**Perguntas analíticas**", espaco_depois=3)
    w.bullets([
        "Quais fatores (modal de envio, região, categoria do produto, forma de pagamento, desconto, momento do pedido) mais influenciam o risco de atraso?",
        "Existe diferença de risco entre regiões/mercados ou entre modais de envio?",
        "É possível prever, no momento do pedido, se ele vai atrasar — e com que qualidade?",
        "Quais segmentos de cliente ou categorias de produto concentram mais atraso?",
    ])
    w.p("**Hipóteses iniciais e resultado do teste na EDA**", espaco_depois=3)
    w.bullets([
        "**H1** — modais mais lentos (Standard Class) atrasam mais que os expressos. **Refutada na direção, mas o fator é o mais forte da base:** First Class atrasa em 95,3% dos casos e Second Class em 76,6%, contra 38,1% do Standard Class e 45,7% do Same Day. Os modais rápidos têm prazo prometido curto e estouram com qualquer atraso pequeno.",
        "**H2** — algumas regiões/mercados atrasam sistematicamente mais. **Efeito fraco:** entre os 5 mercados a taxa vai só de 54,4% a 55,2%; entre as 23 regiões, de 48,8% a 58,0% — bem menos que a diferença entre modais.",
        "**H3** — pedidos com mais itens ou maior valor atrasam mais. **Refutada:** correlação praticamente nula (−0,0001).",
    ])
    w.p("**Riscos e limitações**", espaco_depois=3)
    w.bullets([
        "**Vazamento de dados (risco confirmado):** `Days for shipping (real)`, `shipping date (DateOrders)` e `Delivery Status` praticamente entregam a resposta e foram excluídas.",
        "**Base pública e simulada:** não há acesso ao sistema de origem, custo de frete, SLA contratual nem motivo do atraso; conclusões valem para o período e a operação da base (2015–2018).",
        "**Viés de sobrevivência:** 7.754 itens (2.855 pedidos) cancelados nunca foram enviados (tratamento definitivo na seção 2.3/3.1).",
        "**Viés de representação:** todos os clientes cadastrados são dos EUA/Porto Rico, embora as entregas sejam globais.",
        "**Barreira de adoção:** num cenário real, a maior barreira seria convencer quem decide o modal a confiar em um escore em vez da regra atual — ponto discutido com o parceiro extensionista.",
    ])


def secao_2_1(w):
    w.bullets([
        "**Fonte:** DataCo Smart Supply Chain for Big Data Analysis, publicado no Kaggle (usuário shashwatwork), download com conta gratuita. Dataset público de uma operação simulada — não identifica uma empresa real.",
        "**Estrutura:** um arquivo CSV (`DataCoSupplyChainDataset.csv`) com **180.519 linhas e 53 colunas**, acompanhado do dicionário oficial `DescriptionDataCoSupplyChain.csv`.",
        "**Granularidade:** uma linha por item de pedido (o mesmo `Order Id` pode ocupar várias linhas). Chaves: `Order Id`, `Order Item Id` (chave primária), `Customer Id`, `Product Card Id`.",
        "**Período coberto:** 01/01/2015 a 31/01/2018; base estática, sem atualização.",
        "**Sensibilidade:** nome, e-mail e senha de cliente já vêm mascarados na origem; não há CPF, cartão ou outro dado pessoal real.",
    ])


DICIONARIO = [
    ("Late_delivery_risk", "Binária (0/1)", "Indica se a entrega atrasou em relação ao prazo prometido", "0 (81.542) · 1 (98.977)", "Variável Alvo (Target)"),
    ("Shipping Mode", "Categórica", "Modal de envio contratado", "Standard (107.752), Second (35.216), First (27.814), Same Day (9.737)", "Preditiva — fator mais forte (H1)"),
    ("Days for shipment (scheduled)", "Numérica discreta", "Prazo prometido em dias, definido pelo modal", "0, 1, 2 ou 4", "Preditiva (redundante com o modal)"),
    ("Market", "Categórica", "Macrorregião comercial de destino", "LATAM, Europe, Pacific Asia, USCA, Africa", "Preditiva"),
    ("Order Region", "Categórica", "Região de destino do pedido", "23 regiões", "Preditiva"),
    ("Type", "Categórica", "Forma de pagamento", "DEBIT, TRANSFER, PAYMENT, CASH", "Preditiva (conjunto ampliado)"),
    ("Customer Segment", "Categórica", "Segmento do cliente", "Consumer, Corporate, Home Office", "Preditiva (conjunto ampliado)"),
    ("Department / Category Name", "Categórica", "Hierarquia do produto", "11 departamentos, 50 categorias", "Preditiva (conjunto ampliado)"),
    ("Order Item Quantity / Discount Rate / Sales", "Numérica", "Quantidade, % de desconto e valor bruto do item", "1–5 · 0–0,25 · 9,99–2.000", "Preditiva (conjunto ampliado)"),
    ("order date (DateOrders)", "Data/hora", "Data e hora em que o pedido foi feito", "01/2015 a 01/2018", "Origem de hora, dia da semana e mês"),
    ("Days for shipping (real)", "Numérica discreta", "Dias que a entrega levou de fato", "0 a 6", "Excluir — vazamento"),
    ("shipping date (DateOrders)", "Data/hora", "Data real do envio", "01/2015 a 01/2018", "Excluir — vazamento"),
    ("Delivery Status", "Categórica", "Situação da entrega frente ao prazo", "Late (98.977), Advance (41.592), On time (32.196), Canceled (7.754)", "Excluir — vazamento; usada só para filtrar cancelados"),
    ("Order Status", "Categórica", "Situação do pedido no sistema", "COMPLETE, PENDING, CLOSED, CANCELED, SUSPECTED_FRAUD…", "Excluir — muda após o pedido"),
    ("Benefit per order / Order Profit Per Order", "Numérica contínua", "Lucro do item (colunas idênticas)", "−4.275 a 911,8", "Excluir — resultado financeiro"),
    ("Customer City / State / Country", "Categórica", "Localização do cliente", "Só EUA (111.146) e Porto Rico (69.373)", "Excluir — viés de representação"),
    ("Latitude / Longitude", "Numérica", "Coordenadas sem documentação de origem", "Lat −33,9 a 48,8", "Excluir"),
    ("Customer Email / Password / Fname / Lname / Street / Zipcode", "Texto", "Dados pessoais mascarados", "Constantes ou alta cardinalidade", "Excluir"),
    ("Product Description / Product Image / Product Status / Order Zipcode", "Diversos", "Sem informação útil", "100% nula, URL, sempre 0, 86% nula", "Excluir"),
    ("Order Id, Order Item Id, Customer Id, Product Card Id e demais *Id", "Numérico / ID", "Identificadores e chaves de junção", "1 a N", "Identificador (Excluir)"),
]


def secao_2_2(w, tabela_modelo):
    w.p("A tabela resume as 53 colunas da base bruta agrupadas pelo papel que tiveram no projeto (o levantamento detalhado, com contagens por categoria, está no relatório parcial e no `notebooks/01_eda.ipynb`).")
    w.tabela_copiando(tabela_modelo, ["Nome da Variável", "Tipo de Dado", "Descrição do Atributo", "Valores Possíveis", "Papel (Alvo/Preditiva)"],
                      DICIONARIO, larguras=[2100, 1250, 2350, 2160, 1500])


def secao_2_3(w, fig):
    w.p("**Qualidade**", espaco_depois=3)
    w.bullets([
        "**Valores ausentes:** `Order Zipcode` 155.679 nulos (86%), `Product Description` 100% nula, `Customer Lname` 8 nulos, `Customer Zipcode` 3 nulos. Nenhuma dessas colunas é usada pelo modelo.",
        "**Duplicatas:** zero linhas duplicadas (`df.duplicated().sum() == 0`).",
        "**Colunas constantes:** `Customer Email`, `Customer Password` (mascaradas) e `Product Status` (sempre 0).",
        "**Inconsistências:** 3.156 linhas de \"Electronics\" com descrição incompatível com o produto; `Category Id` 13 e 37 com nome que não corresponde aos produtos (slides Under Armour → Footwear; bolas Titleist/Bridgestone → Outdoors).",
        "**Formato:** as datas vêm como texto e precisam ser convertidas para `datetime`. Não foram encontrados preço negativo, quantidade ≤ 0 nem lucro absurdo.",
        "**Colunas redundantes:** `Benefit per order` = `Order Profit Per Order` (correlação 1); `Sales per customer` = `Order Item Total`; e `Days for shipment (scheduled)` é determinado 1 para 1 pelo `Shipping Mode` (Same Day = 0, First = 1, Second = 2, Standard = 4 dias).",
    ])
    w.p("**Outliers (critério IQR)**", espaco_depois=3)
    w.p("Nas variáveis financeiras, `Benefit per order` tem 18.942 outliers (10,5%), `Order Item Profit Ratio` 17.300 (9,6%) e `Sales` 488 (0,3%); `Order Item Discount Rate` e `Order Item Quantity` não têm outliers. Os valores extremos vêm de vendas com prejuízo (18,7% dos itens têm lucro negativo — descontos agressivos ou produtos usados como chamariz), não de erro de digitação. Como essas variáveis financeiras são resultado da venda e não entram no modelo de atraso, foram **mantidas sem tratamento**; numa análise de rentabilidade a recomendação seria winsorizar ou separar os pedidos com prejuízo.")
    w.imagem(fig / "e02_boxplots_outliers.png", 5.8, "Figura 1 — Boxplots das variáveis financeiras, com a quantidade de outliers pelo critério IQR.")
    w.p("**Vieses**", espaco_depois=3)
    w.bullets([
        "**Seleção:** a base representa uma única operação simulada; as conclusões não se generalizam para todo o setor sem validação (por isso a conversa com o parceiro extensionista).",
        "**Representação:** todos os clientes cadastrados são dos EUA/Porto Rico, mas as entregas vão para 164 países. **Mitigação:** a geografia entra no modelo pelo destino (`Market`, `Order Region`), nunca por `Customer Country`.",
        "**Temporal:** só 2015–2018. **Mitigação:** resultados tratados como válidos para o período; plano de retreino e monitoramento na seção 6.4.",
        "**Sobrevivência — regra definitiva:** os **7.754 itens (de 2.855 pedidos) com Delivery Status = \"Shipping canceled\" foram excluídos da base de modelagem**. Eles nunca foram enviados, mas aparecem com `Late_delivery_risk = 0`; mantê-los ensinaria ao modelo que \"não foi enviado\" equivale a \"chegou no prazo\". Por isso o **ponto de decisão do modelo é o momento em que o pedido é liberado para expedição** (pagamento aprovado, não cancelado), e não o clique de compra: nesse instante o cancelamento já é conhecido, e todas as variáveis usadas (modal, destino, produto, pagamento, horário do pedido) também. A exclusão alinha treino e uso real. Efeito: a base de modelagem fica com 172.765 linhas e a taxa de atraso sobe de 54,8% para 57,3%.",
    ])


def secao_2_4(w, fig):
    w.p("As figuras abaixo foram geradas em `notebooks/01b_figuras_eda.ipynb` a partir do CSV bruto.")
    w.imagem(fig / "e01_histogramas.png", 5.6, "Figura 2 — Histogramas das principais variáveis numéricas.")
    w.p("Os histogramas mostram que o prazo programado só assume os valores 0, 1, 2 e 4 dias (um por modal), enquanto o prazo real vai de 0 a 6 dias. A quantidade de itens se concentra em 1 (55% das linhas), o desconto é discreto entre 0 e 25%, e lucro e margem têm cauda longa à esquerda (prejuízos).")
    w.imagem(fig / "e04_correlacao.png", 6.2, "Figura 3 — Matriz de correlação das variáveis numéricas (sem identificadores).")
    w.p("Fora das redundâncias já descritas, as correlações numéricas com `Late_delivery_risk` são fracas. A única relevante é com o **prazo programado** (negativa: quanto menor o prazo prometido, maior o atraso) — e com o **prazo real**, que é justamente o vazamento. O sinal do problema está nas variáveis categóricas, sobretudo no modal de envio.")
    w.imagem(fig / "e03_hipoteses.png", 6.5, "Figura 4 — Taxa de atraso por modal (H1), por mercado (H2) e por quantidade de itens (H3).")
    w.imagem(fig / "e05_atraso_por_ano.png", 4.6, "Figura 5 — Taxa de atraso por ano: o problema é estável (54,45% a 56,29%).")
    w.p("**Principais descobertas que direcionaram o projeto:**", espaco_depois=3)
    w.bullets([
        "O risco de atraso é alto e persistente (≈55% em todos os anos).",
        "O modal de envio é o fator dominante e age ao contrário da intuição: os modais rápidos atrasam mais porque prometem menos dias.",
        "Região tem efeito pequeno; quantidade de itens não tem efeito.",
        "Três colunas vazam o alvo e não podem ser usadas.",
        "Todos os clientes são dos EUA/PR, apesar das entregas globais.",
        "18,7% dos itens são vendidos com prejuízo — achado financeiro fora do escopo do modelo, mas relevante para o negócio.",
    ])


def secao_3_1(w):
    w.p("A preparação foi feita em `notebooks/Preparação_Dados.ipynb` e consolidada no pipeline de `notebooks/03_modelagem_avaliacao.ipynb`:")
    w.bullets([
        "**Remoção de linhas:** exclusão dos 7.754 itens (2.855 pedidos) cancelados (seção 2.3). Não havia duplicatas a remover.",
        "**Remoção de colunas por vazamento:** `Days for shipping (real)`, `shipping date (DateOrders)` e `Delivery Status` — só existem depois que o pedido foi (ou não) entregue no prazo; `Order Status` também sai, porque muda ao longo do ciclo do pedido.",
        "**Remoção de colunas sem valor analítico:** e-mail, senha, nome, endereço e CEP do cliente; `Product Description` (100% nula), `Product Image`, `Product Status` (constante), `Order Zipcode` (86% nula), latitude/longitude e todas as colunas de identificador.",
        "**Remoção de colunas financeiras de resultado** (lucro, margem, totais e preços por item): descrevem o resultado da venda, não o risco logístico. Do bloco financeiro, só `Sales` e `Order Item Discount Rate` são testadas no conjunto ampliado.",
        "**Conversão de tipos:** `order date (DateOrders)` convertida de texto para `datetime`.",
        "**Nulos:** nenhuma coluna usada pelo modelo tem valores ausentes, então não foi necessária imputação.",
    ])


def secao_3_2(w):
    w.bullets([
        "**Novas variáveis (conjunto ampliado):** a partir da data do pedido foram criadas **hora do pedido** (0–23), **dia da semana** (0–6) e **mês** (1–12). São conhecidas no instante em que o pedido entra, sem risco de vazamento.",
        "**Codificação das categóricas:** a primeira versão da preparação usou **Binary Encoding** (`category_encoders`) em `Shipping Mode`, `Order Region` e `Market`, gerando o arquivo `docs/Modelo_Dados.csv`. Na versão final, a codificação passou para **One-Hot Encoding** dentro de um `Pipeline` do scikit-learn: com poucas categorias (4 modais, 23 regiões, 5 mercados, 50 categorias), o one-hot não gera colunas demais e evita a ordem artificial que o binary encoding cria entre categorias; além disso, o encoder passa a ser ajustado só com o treino.",
        "**Normalização:** **MinMaxScaler** nas variáveis numéricas (prazo programado, quantidade, desconto, valor, hora, dia, mês), para que nenhuma domine a Regressão Logística por estar em escala maior. Também é ajustado só no treino, dentro do pipeline. Para os modelos de árvore a escala não muda o resultado.",
    ])


def secao_3_3(w):
    w.p("Foram comparados **dois conjuntos de variáveis**, ambos só com informação disponível no momento do pedido:")
    w.bullets([
        "**Conjunto do grupo (4 variáveis):** `Shipping Mode`, `Days for shipment (scheduled)`, `Order Region` e `Market`. O modal é o fator mais forte (H1); região e mercado têm efeito pequeno, mas podem ajudar combinados com o modal; o prazo programado é redundante com o modal e foi mantido por ser a informação de SLA que a operação enxerga.",
        "**Conjunto ampliado (14 variáveis):** o conjunto do grupo + forma de pagamento, segmento do cliente, departamento, categoria, quantidade, desconto, valor, hora, dia da semana e mês.",
    ])
    w.p("**Descartadas:** as colunas de vazamento, os identificadores, os dados pessoais e as colunas financeiras de resultado (seção 3.1), além de `Customer Country/State/City` pelo viés de representação. A contribuição de cada variável mantida foi medida depois do treino por **importância por permutação** (seção 5.2), o que confirmou o modal como fator principal e mostrou que, das variáveis extras, só a hora do pedido acrescenta sinal relevante.")
