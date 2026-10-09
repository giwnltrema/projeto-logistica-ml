# Relatório Parcial — Etapas 1 e 2 do CRISP-DM

**Disciplina:** Data Project: Modeling & Implementation — Faculdade Impacta
**Tema:** Logística
**Equipe:** Commit & Chora
**Número da equipe:** *(preencher — confirmar com o professor)*
**Integrantes:** Rai Moura, Thiago Omena, Jonatas Nascimento, Renata Souza, Gabriela Choppick, Gabriel Duarte, Leonardo Gonçalves *(sobrenome a confirmar)*
**Dataset:** DataCo Smart Supply Chain Dataset (Kaggle)

**Modelo original:** [`modelo_relatorio_crispdm_data_science.pdf`](modelo_relatorio_crispdm_data_science.pdf) (8 páginas, 17 seções, mesma numeração deste arquivo).

> Cada seção abaixo tem os sub-tópicos do modelo oficial como checklist. Não precisa responder um por um em tópicos soltos — pode ser texto corrido — mas todos os pontos precisam aparecer.

> **Problema de negócio: prever o risco de atraso na entrega de um pedido** (classificação binária), usando a coluna `Late_delivery_risk` do dataset como alvo. Proposta inicial em 01/10/2026 diante do prazo apertado da entrega; **confirmada pelo grupo por votação** (ver [`docs/Compreensão do Negocio .pdf`](Compreensão%20do%20Negocio%20.pdf), de autoria do Thiago, que documenta a escolha pelo método de Design Thinking).
>
> **Atualização (01/10 a 08/10/2026):** a EDA já rodou com o dataset real (ver [`notebooks/01_eda.ipynb`](../notebooks/01_eda.ipynb)) e o grupo já complementou boa parte do relatório num Google Doc em paralelo — este arquivo foi sincronizado com o que estava pronto até 08/10. **Achados que vale revisar em grupo:** (1) há risco de vazamento de dados — `Days for shipping (real)` e a data real de envio praticamente determinam o alvo e não podem virar feature do modelo; (2) das 3 hipóteses da seção 8, só a do modal de envio (H1) se confirmou como fator forte, só que na direção **oposta** à esperada.

---

## 1. Informações Gerais do Projeto
*(Frente A)*

**Tema do projeto:** previsão de risco de atraso na entrega de pedidos em uma cadeia de suprimentos global, aplicando a metodologia CRISP-DM.

**Número da equipe:** *(preencher — confirmar com o professor)*

**A quem interessa esse projeto:** times de operações e logística, que decidem modal de envio e priorização de pedidos; área comercial/atendimento, que lida com a insatisfação de clientes em caso de atraso; e a gestão, interessada em reduzir custos de frete expresso usado para compensar atrasos.

**Público impactado:** clientes que compram os produtos (recebem o pedido no prazo ou não), equipe de expedição e transportadoras parceiras.

- [x] Tema do projeto
- [ ] Número da equipe *(pendente — confirmar com o professor)*
- [x] A quem interessa esse projeto
- [x] Público impactado

## 2. Contexto de Negócio
*(Frente A)*

O projeto usa a base pública **DataCo Smart Supply Chain Dataset** (180.519 pedidos, 53 colunas, sem linhas duplicadas), que simula as operações de uma empresa de varejo/distribuição atuando em múltiplos países e 4 modais de envio: Standard Class, Second Class, First Class e Same Day. Por ser um dataset público e histórico, não há acesso aos sistemas reais da empresa nem a pessoas para entrevistar — o contexto abaixo é reconstruído a partir da estrutura dos dados, não de uma investigação de campo.

- **Área de negócio envolvida:** logística e operações de distribuição (expedição e entrega de pedidos).
- **Processo de negócio relacionado:** do pedido feito pelo cliente até a entrega final, passando pela escolha do modal de envio e pelo prazo programado de expedição.
- **Situação atual do processo:** o dataset já traz um indicador de risco de atraso por pedido (`Late_delivery_risk`), o que sugere que a empresa simulada acompanha atrasos de forma descritiva/retroativa — depois que já aconteceram —, não de forma preditiva, antes do envio. A análise histórica mostra que o problema é persistente, não um pico isolado: entre 2015 e 2018, o percentual de entregas atrasadas ficou sempre acima de 50%, variando de 54,45% a 56,29% ao longo dos anos. A tendência ao longo do período tem R² ≈ 0,355 (relação linear moderada), mas com poucos anos disponíveis esse número deve ser visto com cautela. [Detalhamento por ano](https://docs.google.com/spreadsheets/d/1ANPoDoirZxi152CL-pMtNJxGHHf7Aif2pgzlIMMGgNc/edit?usp=sharing) *(link da planilha do grupo; pode exigir login da conta da faculdade)*.
- **Sistemas envolvidos:** não é possível identificar os sistemas reais (ERP/OMS) a partir de um dataset público; presume-se um sistema de gestão de pedidos que registra datas programadas e reais de envio.
- **Histórico do problema:** a recorrência e a distribuição dos atrasos ao longo do tempo serão levantadas na EDA (seção 15).
- **Restrições organizacionais ou operacionais:** o dataset é estático (uma fotografia histórica), não há atualização em tempo real nem contato com a empresa de origem — qualquer recomendação do projeto é hipotética, não implementável de fato nesta disciplina.
- **Iniciativas anteriores relacionadas:** não identificadas; não há como saber, a partir do dataset, se já houve tentativa de previsão de atraso.
- **Motivações estratégicas para o projeto:** reduzir custo de frete expresso usado para compensar atrasos, melhorar a experiência do cliente e permitir ação preventiva (por exemplo, trocar o modal de envio) antes que o atraso aconteça.

## 3. Definição do Problema
*(Frente A)*

- **Problema principal:** no momento em que o pedido é processado, não há uma forma de antecipar quais pedidos têm maior risco de chegar atrasados ao cliente, o que impede ações preventivas (mudança de modal, priorização, aviso antecipado ao cliente).
- **Problemas secundários:** possível concentração de atrasos em certos modais de envio, regiões ou categorias de produto *(hipóteses a testar, ver seção 8)*; falta de visibilidade antecipada para quem decide o modal de envio.
- **Evidências da existência do problema:** confirmado na EDA — `Late_delivery_risk` é uma recodificação direta de `Delivery Status` (toda linha com status "Late delivery" tem risco 1, nenhuma outra tem), e o indicador `Days for shipping (real)` sozinho já explica 97,5% dos casos de atraso. Ou seja, o dado só existe depois que o atraso já aconteceu — não há, hoje, nenhuma forma de saber isso antes da entrega.
- **Impactos atuais do problema:** custo extra com frete expresso para compensar atraso, insatisfação do cliente e risco de cancelamento ou devolução.
- **Quem é afetado pelo problema:** o cliente final (recebe fora do prazo), a equipe de atendimento (lida com reclamações) e a área financeira (custos extras).
- **Frequência e escala do problema:** dos 180.519 pedidos do dataset, **98.977 (54,8%) têm risco de atraso** (`Late_delivery_risk = 1`), contra 81.542 (45,2%) sem risco. É um problema frequente, não um evento raro.
- **Como o problema é tratado atualmente:** de forma reativa, presumivelmente após o atraso já ter ocorrido, já que o indicador de risco parece ser registrado, não previsto.
- **Limitações da abordagem atual:** a decisão do modal de envio não parece considerar um risco calculado previamente, só informações do pedido em si.

## 4. Objetivo do Projeto
*(Frente A)*

- **Objetivo principal:** desenvolver um modelo de classificação que preveja, a partir de informações conhecidas no momento do pedido (modal de envio, categoria do produto, região, forma de pagamento, entre outras), se um pedido tem alto risco de atraso na entrega.
- **Objetivos secundários:** identificar os fatores mais associados ao atraso; propor ações de mitigação, como troca de modal de envio para pedidos de alto risco.
- **Métricas de sucesso:** recall e F1-score da classe "atraso". O alvo está razoavelmente equilibrado (54,8% atraso / 45,2% sem atraso — não é um caso de classes raras), então acurácia também é uma métrica válida de acompanhamento, mas recall/F1 continuam mais informativas sobre o que importa para o negócio (não deixar passar pedidos de risco).
- **Indicadores quantitativos esperados:** baseline ingênuo (prever sempre "risco de atraso") já acertaria 54,8% das vezes — qualquer modelo proposto precisa superar isso com folga para se justificar. Meta concreta a fechar com o grupo na reunião de segunda.
- **Critérios de aceitação do projeto:** modelo com recall mínimo a ser definido pelo grupo após a EDA; as 17 seções deste relatório completas; validação do modelo apresentada no relatório final.

## 5. Perguntas Analíticas
*(Frente A)*

- Quais fatores (modal de envio, categoria do produto, região, forma de pagamento, desconto) mais influenciam o risco de atraso na entrega?
- Existe diferença no risco de atraso entre regiões/mercados ou entre modais de envio?
- É possível prever, no momento do pedido, se ele vai atrasar?
- Quais segmentos de clientes ou categorias de produto concentram o maior risco de atraso?

## 6. Impactos Potenciais do Projeto
*(Frente B)*

- **Impactos financeiros:** menos frete expresso usado para compensar atraso; 18,7% dos pedidos do dataset já saem no negativo (`Benefit per order` < 0) — reduzir atraso não resolve isso sozinho, mas pode evitar que o atraso agrave ainda mais a margem desses pedidos.
- **Impactos operacionais:** priorização de pedidos de alto risco antes do envio, em vez de apagar incêndio depois.
- **Impactos estratégicos:** virar a operação de reativa (reagir ao atraso) para preventiva (agir antes dele acontecer).
- **Impactos em experiência do cliente:** menos pedidos chegando fora do prazo prometido — hoje isso acontece em 54,8% dos casos. A literatura acadêmica reforça por que esse ponto importa: "tanto clientes quanto profissionais reconhecem que o prazo de entrega constitui um dos principais fatores de influência na experiência de compra" ([A importância do valor da logística na satisfação do cliente no e-commerce](https://repositorio.ucs.br/items/7cbcd749-484c-4489-aa52-38ccb5ea091b)), e "atrasos são fortemente penalizados, entregas antecipadas geram ganhos relativamente modestos em termos de satisfação" ([Atraso na entrega e satisfação do cliente](https://repositorio.ufmg.br/items/dabb031e-1486-4259-af50-8dea2a54caa3)) — o que justifica o foco do modelo em evitar atraso, e não em antecipar entrega (ver [`docs/Compreensão do Negocio .pdf`](Compreensão%20do%20Negocio%20.pdf)).
- **Impactos regulatórios:** nenhum identificado diretamente; o dataset não tem informação sobre contratos de SLA ou penalidades regulatórias.
- **Impactos tecnológicos:** depende de integrar um modelo de risco ao sistema que decide o modal de envio, hoje aparentemente sem essa camada preditiva.
- **Estimativas:** não é possível estimar ganho financeiro real a partir de um dataset público e histórico — qualquer número aqui seria hipotético. O que dá para estimar com os dados: o quanto um modelo supera o baseline de 54,8% de acerto (ver seção 4), que serve como proxy de "quanto risco deixamos de capturar hoje".

## 7. Riscos e Limitações
*(Frente B)*

- **Falta de dados adequados:** não há dados de custo de frete, SLA contratual nem motivo operacional do atraso — só o resultado final (atrasou ou não).
- **Qualidade de dados insuficiente:** ver detalhamento completo na seção 12 (nulos, colunas constantes, inconsistências de categoria).
- **Mudanças no processo de negócio:** o dataset cobre só 2015–2018; qualquer mudança logística depois disso (nova transportadora, novo centro de distribuição) não está refletida.
- **Dependência de sistemas externos:** o projeto depende 100% do dataset do Kaggle — não há como validar contra o sistema real da empresa de origem, nem pedir dados adicionais.
- **Barreiras organizacionais:** não se aplica da mesma forma que em um projeto real, já que não existe uma empresa real por trás — mas, se o cenário fosse real, a maior barreira seria convencer quem decide o modal de envio a confiar numa previsão em vez da regra atual.
- **Limitações legais ou regulatórias:** os dados de cliente já vêm anonimizados (e-mail e senha mascarados), então o projeto não lida com dados pessoais sensíveis reais.
- **⚠️ Risco específico já confirmado na EDA:** `Days for shipping (real)` e a data real de envio vazam o alvo (97,5% de correspondência) — ver seção 3 e o notebook. Esse é o risco mais concreto do projeto, não um risco genérico de checklist.

## 8. Hipóteses Iniciais
*(Frente A)*

- **H1:** pedidos enviados em modais mais lentos (ex.: Standard Class) têm maior risco de atraso do que modais expressos. — **Testada e refutada na direção esperada, mas o fator é forte:** First Class (95,3% de atraso) e Second Class (76,6%) têm risco muito maior que Standard Class (38,1%) e Same Day (45,7%). Hipótese de explicação a validar com o grupo: modais "rápidos" têm prazo programado mais curto, então qualquer atraso pequeno já estoura o prazo.
- **H2:** determinados mercados/regiões apresentam risco de atraso sistematicamente maior, por distância ou infraestrutura logística. — **Testada, efeito fraco:** a variação entre regiões ficou entre 54% e 58% de atraso, bem menor que o efeito do modal de envio.
- **H3:** pedidos com maior quantidade de itens ou maior valor levam mais tempo para ser processados e, por isso, têm maior risco de atraso. — **Testada e refutada:** correlação entre quantidade de itens e risco de atraso praticamente zero (-0,0001).

Detalhes e gráficos de cada teste estão em [`notebooks/01_eda.ipynb`](../notebooks/01_eda.ipynb), seção "Testando as hipóteses iniciais".

## 9. Fontes de Dados
*(Frente B)*

- **Nome da base de dados:** DataCo Smart Supply Chain Dataset.
- **Sistema de origem:** não identificável — é um dataset público, não temos acesso ao sistema real que o gerou.
- **Responsável pelo dado:** publicado no Kaggle pelo usuário `shashwatwork`; não é a empresa de origem se identificando — o dataset é uma simulação/estudo de caso, não dados de uma empresa real nomeada.
- **Forma de acesso:** download direto do Kaggle, exige conta gratuita. Link em [`README.md`](../README.md).
- **Frequência de atualização:** nenhuma — é uma base estática, publicada uma vez.
- **Histórico disponível:** pedidos de 01/01/2015 a 31/01/2018 (3 anos completos).
- **Volume aproximado:** 180.519 pedidos (linhas), 53 colunas.
- **Sensibilidade / classificação do dado:** dados de cliente (nome, e-mail, senha) já vêm mascarados/anonimizados na origem. Sem informação de CPF, cartão ou outro dado sensível real.

## 10. Descrição dos Conjuntos de Dados
*(Frente B)*

- **Nome do dataset:** DataCo Smart Supply Chain Dataset.
- **Descrição geral:** registros de pedidos de uma operação de varejo/distribuição simulada, com informações de cliente, produto, pedido, envio e status de entrega.
- **Estrutura:** um único arquivo CSV (`DataCoSupplyChainDataset.csv`), uma linha por item de pedido. O próprio Kaggle também disponibiliza um dicionário de campos (`DescriptionDataCoSupplyChain.csv`), usado como base da seção 11.
- **Número de registros:** 180.519.
- **Número de variáveis:** 53.
- **Período coberto:** 01/01/2015 a 31/01/2018.
- **Granularidade dos dados:** um item de pedido por linha — um mesmo pedido (`Order Id`) pode ter várias linhas se tiver mais de um item.
- **Chaves de identificação:** `Order Id` (pedido), `Order Item Id` (item do pedido, chave primária da tabela), `Customer Id` (cliente), `Product Card Id` (produto).

## 11. Dicionário de Dados Inicial
*(Frente C — sincronizado do levantamento do grupo, com base no dicionário oficial do Kaggle e na EDA)*

| Variável | Descrição | Tipo | Valores possíveis | Significado no negócio | Candidata a alvo? |
|---|---|---|---|---|---|
| `Type` | Forma de pagamento do pedido | Categórica | DEBIT (69.295), TRANSFER (49.883), PAYMENT (41.725), CASH (19.616) | Como o cliente pagou; pode se relacionar a risco de fraude | Não |
| `Days for shipping (real)` | Dias que a entrega levou de fato | Numérica discreta | 0 a 6 (média 3,5) | Prazo real; **determina o alvo (vazamento) — não usar como feature** | Não (vazamento) |
| `Days for shipment (scheduled)` | Dias previstos para a entrega, definidos pelo modal de envio | Numérica discreta | 0, 1, 2 ou 4 | Prazo prometido ao cliente (SLA); conhecido no momento do pedido | Não (é feature válida) |
| `Delivery Status` | Situação da entrega frente ao prazo | Categórica | Late delivery (98.977), Advance shipping (41.592), Shipping on time (32.196), Shipping canceled (7.754) | Origem direta do `Late_delivery_risk` | Sim (classificação multiclasse) |
| `Late_delivery_risk` | Indicador de entrega atrasada | Binária (0/1) | 0 (81.542), 1 (98.977) — ≈55% de atrasos | **Alvo escolhido** (seção 3) | **Sim, alvo principal** |
| `Benefit per order` | Lucro/benefício por item/pedido | Numérica contínua | −4.275 a 911,8 (média 22) | Margem da venda; negativo (≈18,7% das linhas) indica prejuízo | Sim (regressão de lucro) |
| `Sales per customer` | Valor líquido pago pelo cliente no item (após desconto) | Numérica contínua | 7,49 a 1.940 | Receita efetiva por item; idêntica a `Order Item Total` | Não |
| `Customer Segment` | Segmento do cliente | Categórica | Consumer (93.504), Corporate (54.789), Home Office (32.226) | Perfil de compra B2C/B2B | Não (feature válida) |
| `Customer City` / `Customer State` / `Customer Country` | Localização do cliente | Categórica | 563 cidades; 46 estados; **só EUA (111.146) e Porto Rico (69.373)** | Ver viés de representação na seção 13 — todos os clientes são dos EUA/PR | Não |
| `Market` | Macrorregião comercial de destino | Categórica | LATAM (51.594), Europe (50.252), Pacific Asia (41.260), USCA (25.799), Africa (11.614) | Usada em planejamento logístico; feature válida | Não |
| `Order Region` / `Order Country` / `Order City` | Destino geográfico do pedido | Categórica | 23 regiões, 164 países, 3.597 cidades | Influencia prazo e custo de entrega | Não |
| `Order Status` | Situação do pedido | Categórica | COMPLETE (59.491), PENDING_PAYMENT (39.832), PROCESSING (21.902), PENDING (20.227), CLOSED (19.616), ON_HOLD (9.804), SUSPECTED_FRAUD (4.062), CANCELED (3.692), PAYMENT_REVIEW (1.893) | Inclui suspeita de fraude (Proposta 2, não escolhida) | Sim (ex.: fraude = SUSPECTED_FRAUD) |
| `Department Name` / `Category Name` / `Product Name` | Hierarquia de produto | Categórica | 11 departamentos, 50 categorias, 118 produtos | Mostra concentração de vendas (ex.: Fan Shop é o maior departamento) | Não |
| `Order Item Quantity` | Quantidade do item no pedido | Numérica discreta | 1 a 5 (1 em 55% das linhas) | **Testada como H3 — sem efeito no atraso** | Não |
| `Order Item Discount Rate` | Percentual de desconto do item | Numérica (fração) | 0 a 0,25 | Política de desconto praticada | Não |
| `Order Item Profit Ratio` | Margem percentual do item (lucro ÷ valor pago) | Numérica contínua | −2,75 a 0,5 (média 0,12) | Negativa = prejuízo; tem outliers relevantes (seção 14) | Sim (regressão de margem) |
| `Sales` / `Order Item Total` / `Order Profit Per Order` | Valores financeiros do item/pedido | Numérica contínua | 9,99 a 2.000 (Sales); `Order Profit Per Order` é idêntica a `Benefit per order` | Receita bruta, receita líquida e lucro, respectivamente | Sim (previsão de receita/lucro) |
| `Shipping Mode` | Modo de envio contratado | Categórica ordinal | Standard Class (107.752), Second Class (35.216), First Class (27.814), Same Day (9.737) | Nível de serviço logístico; **fator mais forte sobre o atraso (H1)** | Não (é feature válida) |
| `order date (DateOrders)` / `shipping date (DateOrders)` | Data/hora do pedido e do envio | Data/hora | 01/01/2015 a 31/01/2018 | Base para sazonalidade e séries temporais; a data de envio real também vaza o alvo | Não |
| `Latitude` / `Longitude` | Coordenadas associadas ao pedido/cliente | Numérica contínua | Lat −33,94 a 48,78 / Long −158 a 115,3 | Não documentado a que local exatamente se refere | Não |

**Colunas sem valor analítico, candidatas a descarte** *(detalhado na seção 12)*: `Customer Email`, `Customer Password` (mascaradas, 100% do mesmo padrão), `Customer Fname`/`Lname`/`Street`/`Zipcode` (dados pessoais ou alta cardinalidade), `Product Description` (100% nula), `Product Image` (só URL), `Product Status` (sempre 0), `Order Zipcode` (86% nula). **Colunas-chave/redundantes** (servem para join, não para o modelo): `Order Id`, `Order Item Id`, `Customer Id`, `Order Customer Id`, `Product Card Id`, `Order Item Cardprod Id`, `Category Id`, `Product Category Id`, `Department Id`.

## 12. Qualidade e Higiene dos Dados
*(Frente C — sincronizado do levantamento do grupo)*

- **Valores ausentes:**
  1. `Order Zipcode`: 155.679 nulos (86% das linhas).
  2. `Product Description`: 100% nula.
  3. `Customer Lname`: 8 nulos.
  4. `Customer Zipcode`: 3 nulos.
- **Dados duplicados:** zero linhas totalmente duplicadas (conferido na EDA, `df.duplicated().sum() == 0`).
- **Campos com baixa variabilidade (constantes):** `Customer Email` e `Customer Password` (mascaradas, sempre o mesmo padrão) e `Product Status` (sempre 0) têm 100% dos valores iguais. Somando com `Product Description` (100% nula) e `Order Zipcode` (86% nula), são 5 colunas, de 53 totais, sem valor analítico — candidatas a descarte (ver seção 11). As demais 48 colunas têm variação suficiente: nenhuma tem um único valor em mais de ~62% das linhas.
- **Inconsistências entre tabelas:**
  1. Nomes de produto inconsistentes entre si: 0 casos.
  2. Clientes com segmento inconsistente: 0 casos.
  3. Categoria "Electronics" com descrição de produto inconsistente com o nome: 3.156 linhas (1.127 + 2.029, conforme segmentação do grupo).
  4. Dois `Category Id` com nome de categoria que não combina com os produtos reais: `Category Id` 13 (rotulado como algo diferente de "chinelo/slide", mas os produtos são slides da Under Armour) e `Category Id` 37 (rotulado diferente de "bolas de golfe", mas os produtos são bolas Titleist/Bridgestone). Sugestão do grupo: tratar como "Footwear" e "Outdoors" respectivamente.
- **Erros de formatação:** `order date (DateOrders)` e `shipping date (DateOrders)` estão como texto (`object`), não como `datetime` — precisam de conversão antes de qualquer análise temporal.
- **Problemas de codificação:** nenhum identificado alem da máscara já aplicada em `Customer Email`/`Customer Password`.
- **Registros inválidos:** verificado preço negativo, quantidade ≤ 0 e lucro "absurdo" — zero casos encontrados.
- **Problemas de integração entre fontes:** não se aplica — é uma única fonte (um CSV), sem integração entre sistemas diferentes.
- **Estratégias de tratamento adotadas:**
  1. Remover as 5 colunas sem valor analítico (seção 11).
  2. Converter as colunas de data de `object` para `datetime`.
  3. Preencher os 8 nulos de `Customer Lname` com "Not Specified" (os outros nulos, de `Order Zipcode`, melhor tratar como categoria "desconhecido" do que preencher, dado o volume de 86%).
  4. **Não usar `Days for shipping (real)` nem `shipping date (DateOrders)` como features do modelo** (vazamento, ver seções 3 e 7).

## 13. Análise de Vieses nos Dados
*(Frente D — rascunho a partir da EDA; Thiago e Rai, revisem e ajustem à vontade)*

- **Viés de seleção:** o dataset representa uma única empresa simulada (DataCo), não o setor de logística em geral. Conclusões daqui não generalizam para outras operações sem validação.
- **Viés de coleta/representação:** `Customer Country` só tem 2 valores — EUA (111.146) e Porto Rico (69.373) — mesmo com `Market`/`Order Region` cobrindo LATAM, Europa, Ásia-Pacífico, África e América do Norte. Ou seja, todo cliente registrado é dos EUA/PR, mas os pedidos são entregues no mundo todo. Isso sugere que a base captura só o lado "comprador" de uma operação específica (ex.: um distribuidor global cuja base de clientes cadastrados é americana), não uma amostra representativa de clientes por região.
  - **Impacto no modelo:** qualquer padrão aprendido sobre "cliente" fica limitado a esse perfil geográfico; o modelo generaliza bem para "onde o pedido é entregue" (`Order Region`), mas não para "quem é o cliente" fora dos EUA/PR.
  - **Mitigação:** usar `Market`/`Order Region`/`Order Country` como as variáveis geográficas do modelo, não `Customer Country`.
- **Viés temporal:** os dados cobrem só 01/2015 a 01/2018. Padrões logísticos podem ter mudado bastante desde então (crescimento do e-commerce, novas transportadoras, etc.).
  - **Mitigação:** tratar as conclusões como válidas para o período da base, não como verdade atual; mencionar essa limitação no relatório final.
- **Viés de sobrevivência:** 7.754 pedidos têm `Delivery Status = Shipping canceled` — nunca chegaram a ser enviados, então nunca tiveram chance real de atrasar.
  - **Impacto no modelo:** se esses pedidos entrarem no treino com `Late_delivery_risk = 0`, o modelo aprende errado (trata "nunca foi enviado" como "foi enviado no prazo").
  - **Mitigação:** decisão a confirmar com o grupo — a sugestão é **excluir os pedidos cancelados** do treinamento do modelo de risco de atraso, já que a pergunta de negócio é sobre pedidos que efetivamente seguem para entrega.

## 14. Detecção de Outliers
*(Frente D — rascunho a partir da EDA)*

- **Método utilizado:** IQR (intervalo interquartil), aplicado nas variáveis financeiras do pedido.
- **Variáveis afetadas e quantidade de outliers** (de 180.519 linhas):
  - `Benefit per order`: 18.942 outliers (10,5%).
  - `Order Item Profit Ratio`: 17.300 outliers (9,6%).
  - `Sales`: 488 outliers (0,3%).
  - `Order Item Discount Rate` e `Order Item Quantity`: 0 outliers pelo critério IQR.
- **Possíveis causas:** 18,7% dos pedidos têm `Benefit per order` negativo (prejuízo) — provavelmente descontos agressivos ou produtos vendidos como isca (loss leader). Os outliers de margem parecem refletir esse comportamento comercial real, não erro de digitação.
- **Estratégia de tratamento:** manter esses valores no dataset para o modelo de risco de atraso (não são as variáveis usadas como feature ali, ver seção 11). Para uma eventual análise de rentabilidade (fora do escopo principal desta entrega), considerar winsorização ou análise separada dos pedidos com prejuízo.

## 15. Análise Exploratória de Dados (EDA)
*(Frente E — rascunho a partir do notebook; Leonardo, revise e complemente com o que já tiver feito)*

- **Estatísticas descritivas:** ver `df.describe()` em [`notebooks/01_eda.ipynb`](../notebooks/01_eda.ipynb) e os valores possíveis de cada variável na seção 11.
- **Distribuição das variáveis:** `Late_delivery_risk` fica em ≈55%/45%; `Shipping Mode` é dominado por Standard Class (107.752 de 180.519, ≈60%); `Market` é liderado por LATAM e Europa.
- **Correlações:** matriz de correlação (heatmap) no notebook. Os pares mais fortes são redundâncias conhecidas (`Benefit per order` ↔ `Order Profit Per Order`, correlação = 1, são a mesma informação duplicada; `Sales` ↔ `Order Item Total`, relacionadas pelo desconto). Fora essas redundâncias, as correlações numéricas com `Late_delivery_risk` são fracas — o sinal mais forte está nas variáveis categóricas (`Shipping Mode`), não nas numéricas.
- **Relações entre variáveis:** ver o teste das 3 hipóteses na seção 8 — `Shipping Mode` tem efeito forte (e invertido) sobre o atraso; `Order Region` tem efeito fraco; `Order Item Quantity` não tem efeito.
- **Análise temporal:** percentual de atraso por ano ficou entre 54,45% e 56,29% de 2015 a 2018 (ver seção 2), com tendência fraca (R² ≈ 0,355).
- **Segmentações relevantes:** por modal de envio (diferença grande, 38,1% a 95,3% de atraso) e por região (diferença pequena, 54% a 58%).
- **Visualizações:** gráfico de barras do % de atraso por modal de envio e matriz de correlação, ambos gerados em [`notebooks/01_eda.ipynb`](../notebooks/01_eda.ipynb).

## 16. Principais Descobertas Iniciais
*(Frente E — rascunho a partir do notebook)*

- O risco de atraso é alto e persistente: ≈55% dos pedidos, estável entre 2015 e 2018 (sempre acima de 50%).
- **O fator mais forte é o modal de envio, e na direção contrária à intuição**: modais "rápidos" (First/Second Class) atrasam muito mais que o Standard Class — provavelmente porque têm prazo programado mais curto, com menos margem de segurança.
- Região geográfica tem efeito fraco sobre o atraso; quantidade de itens no pedido não tem efeito nenhum.
- **Vazamento de dados confirmado:** duas colunas (`Days for shipping (real)` e a data real de envio) praticamente entregam a resposta sozinhas — não podem ser usadas como features.
- Problema inesperado nos dados: dois códigos de categoria de produto (`Category Id` 13 e 37) têm nome que não combina com os produtos reais cadastrados (ver seção 12).
- Outro ponto inesperado: todos os clientes cadastrados são dos EUA ou Porto Rico, apesar dos pedidos serem entregues no mundo todo (ver viés de representação, seção 13).
- 18,7% dos pedidos têm margem negativa (prejuízo) — não está diretamente ligado ao atraso, mas é um achado relevante sobre a saúde financeira das vendas.

## 17. Implicações para as Próximas Etapas
*(Frente E — rascunho a partir do notebook)*

- **Ajustes no objetivo:** o modelo deve prever atraso usando só informações conhecidas no momento do pedido (modal de envio, prazo programado, mercado/região, categoria, segmento de cliente, desconto). `Days for shipping (real)` e a data real de envio ficam de fora.
- **Dados adicionais que ajudariam** (não disponíveis neste dataset): custo real de frete por modal, motivo operacional do atraso, dados de 2019 em diante para checar se o padrão de 2015-2018 ainda vale.
- **Variáveis promissoras para modelagem:** `Shipping Mode` (efeito forte), `Days for shipment (scheduled)`, `Order Region`/`Market` (efeito fraco, mas pode ajudar combinado com outras).
- **Transformações necessárias:** remover as 5 colunas sem valor analítico (seção 12); converter colunas de data para `datetime`; decidir se os pedidos cancelados entram ou saem do treino (seção 13); corrigir os dois `Category Id` com nome inconsistente.
- **Próximos passos do projeto:** com a Frente A, C, D e E documentadas, o próximo passo é a Frente F consolidar o relatório e, na etapa seguinte da disciplina, preparar os dados (seção acima) e treinar o primeiro modelo de classificação.
