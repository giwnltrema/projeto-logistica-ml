# Relatório Parcial — Etapas 1 e 2 do CRISP-DM

**Disciplina:** Data Project: Modeling & Implementation — Faculdade Impacta
**Tema:** Logística
**Equipe:** Commit & Chora
**Número da equipe:** *(preencher — confirmar com o professor)*
**Integrantes:** Rai Moura, Thiago Omena, Jonatas Nascimento, Renata Souza, Gabriela Choppick, Gabriel Duarte, Leonardo Gonçalves *(sobrenome a confirmar)*
**Dataset:** DataCo Smart Supply Chain Dataset (Kaggle)

**Modelo original:** [`modelo_relatorio_crispdm_data_science.pdf`](modelo_relatorio_crispdm_data_science.pdf) (8 páginas, 17 seções, mesma numeração deste arquivo).

> Cada seção abaixo tem os sub-tópicos do modelo oficial como checklist. Não precisa responder um por um em tópicos soltos — pode ser texto corrido — mas todos os pontos precisam aparecer.

> **Problema de negócio (decidido em 01/10/2026):** prever o risco de atraso na entrega de um pedido (classificação binária), usando a coluna `Late_delivery_risk` do dataset como alvo. Decisão tomada diante do prazo apertado da entrega parcial, seguindo a Proposta 1 discutida no Notion. **O grupo pode revisar esta escolha até o fechamento da Frente A** — se alguém discordar ou tiver argumento melhor, é só trazer para o grupo antes de consolidar o relatório.
>
> As seções 1, 2, 3, 4, 5 e 8 abaixo (Frente A) estão com um primeiro rascunho baseado nessa escolha. Como a equipe ainda não rodou a EDA com o dataset real, vários números e nomes exatos de coluna estão marcados como **(a confirmar)** — é o primeiro trabalho de quem revisar esta frente.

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

O projeto usa a base pública **DataCo Smart Supply Chain Dataset**, que simula as operações de uma empresa de varejo/distribuição atuando em múltiplos países e modais de envio (ex.: Standard Class, First Class, Second Class, Same Day — nomes exatos a confirmar na EDA). Por ser um dataset público e histórico, não há acesso aos sistemas reais da empresa nem a pessoas para entrevistar — o contexto abaixo é reconstruído a partir da estrutura dos dados, não de uma investigação de campo.

- **Área de negócio envolvida:** logística e operações de distribuição (expedição e entrega de pedidos).
- **Processo de negócio relacionado:** do pedido feito pelo cliente até a entrega final, passando pela escolha do modal de envio e pelo prazo programado de expedição.
- **Situação atual do processo:** o dataset já traz um indicador de risco de atraso por pedido (`Late_delivery_risk`), o que sugere que a empresa simulada acompanha atrasos de forma descritiva/retroativa — depois que já aconteceram —, não de forma preditiva, antes do envio.
- **Sistemas envolvidos:** não é possível identificar os sistemas reais (ERP/OMS) a partir de um dataset público; presume-se um sistema de gestão de pedidos que registra datas programadas e reais de envio.
- **Histórico do problema:** a recorrência e a distribuição dos atrasos ao longo do tempo serão levantadas na EDA (seção 15).
- **Restrições organizacionais ou operacionais:** o dataset é estático (uma fotografia histórica), não há atualização em tempo real nem contato com a empresa de origem — qualquer recomendação do projeto é hipotética, não implementável de fato nesta disciplina.
- **Iniciativas anteriores relacionadas:** não identificadas; não há como saber, a partir do dataset, se já houve tentativa de previsão de atraso.
- **Motivações estratégicas para o projeto:** reduzir custo de frete expresso usado para compensar atrasos, melhorar a experiência do cliente e permitir ação preventiva (por exemplo, trocar o modal de envio) antes que o atraso aconteça.

## 3. Definição do Problema
*(Frente A)*

- **Problema principal:** no momento em que o pedido é processado, não há uma forma de antecipar quais pedidos têm maior risco de chegar atrasados ao cliente, o que impede ações preventivas (mudança de modal, priorização, aviso antecipado ao cliente).
- **Problemas secundários:** possível concentração de atrasos em certos modais de envio, regiões ou categorias de produto *(hipóteses a testar, ver seção 8)*; falta de visibilidade antecipada para quem decide o modal de envio.
- **Evidências da existência do problema:** a própria presença da coluna `Late_delivery_risk` no dataset indica que o atraso é um evento recorrente o suficiente para ser monitorado. O percentual real de pedidos atrasados será levantado na EDA.
- **Impactos atuais do problema:** custo extra com frete expresso para compensar atraso, insatisfação do cliente e risco de cancelamento ou devolução.
- **Quem é afetado pelo problema:** o cliente final (recebe fora do prazo), a equipe de atendimento (lida com reclamações) e a área financeira (custos extras).
- **Frequência e escala do problema:** *(a confirmar na EDA — volume total de pedidos e proporção de atrasos)*.
- **Como o problema é tratado atualmente:** de forma reativa, presumivelmente após o atraso já ter ocorrido, já que o indicador de risco parece ser registrado, não previsto.
- **Limitações da abordagem atual:** a decisão do modal de envio não parece considerar um risco calculado previamente, só informações do pedido em si.

## 4. Objetivo do Projeto
*(Frente A)*

- **Objetivo principal:** desenvolver um modelo de classificação que preveja, a partir de informações conhecidas no momento do pedido (modal de envio, categoria do produto, região, forma de pagamento, entre outras), se um pedido tem alto risco de atraso na entrega.
- **Objetivos secundários:** identificar os fatores mais associados ao atraso; propor ações de mitigação, como troca de modal de envio para pedidos de alto risco.
- **Métricas de sucesso:** recall e F1-score da classe "atraso" (mais relevantes que acurácia pura, já que as classes podem estar desbalanceadas — a confirmar na EDA).
- **Indicadores quantitativos esperados:** *(a definir após a EDA, quando a proporção real de atrasos for conhecida)*.
- **Critérios de aceitação do projeto:** modelo com recall mínimo a ser definido pelo grupo após a EDA; as 17 seções deste relatório completas; validação do modelo apresentada no relatório final.

## 5. Perguntas Analíticas
*(Frente A)*

- Quais fatores (modal de envio, categoria do produto, região, forma de pagamento, desconto) mais influenciam o risco de atraso na entrega?
- Existe diferença no risco de atraso entre regiões/mercados ou entre modais de envio?
- É possível prever, no momento do pedido, se ele vai atrasar?
- Quais segmentos de clientes ou categorias de produto concentram o maior risco de atraso?

## 6. Impactos Potenciais do Projeto
*(Frente B)*
- [ ] Impactos financeiros
- [ ] Impactos operacionais
- [ ] Impactos estratégicos
- [ ] Impactos em experiência do cliente
- [ ] Impactos regulatórios
- [ ] Impactos tecnológicos
- [ ] Estimativas (ganho financeiro, redução de custo, aumento de eficiência, redução de risco)

## 7. Riscos e Limitações
*(Frente B)*
- [ ] Falta de dados adequados
- [ ] Qualidade de dados insuficiente
- [ ] Mudanças no processo de negócio
- [ ] Dependência de sistemas externos
- [ ] Barreiras organizacionais
- [ ] Limitações legais ou regulatórias

## 8. Hipóteses Iniciais
*(Frente A)*

- **H1:** pedidos enviados em modais mais lentos (ex.: Standard Class) têm maior risco de atraso do que modais expressos.
- **H2:** determinados mercados/regiões apresentam risco de atraso sistematicamente maior, por distância ou infraestrutura logística.
- **H3:** pedidos com maior quantidade de itens ou maior valor levam mais tempo para ser processados e, por isso, têm maior risco de atraso.

Todas as hipóteses são de ponto de partida e precisam ser testadas com os dados reais na EDA (seção 15).

## 9. Fontes de Dados
*(Frente B)*
- [ ] Nome da base de dados
- [ ] Sistema de origem
- [ ] Responsável pelo dado
- [ ] Forma de acesso
- [ ] Frequência de atualização
- [ ] Histórico disponível
- [ ] Volume aproximado
- [ ] Sensibilidade / classificação do dado

## 10. Descrição dos Conjuntos de Dados
*(Frente B)*
- [ ] Nome do dataset
- [ ] Descrição geral
- [ ] Estrutura (tabelas, arquivos, APIs)
- [ ] Número de registros
- [ ] Número de variáveis
- [ ] Período coberto
- [ ] Granularidade dos dados
- [ ] Chaves de identificação

## 11. Dicionário de Dados Inicial
*(Frente C)*
| Variável | Descrição | Tipo | Unidade | Valores possíveis | Significado no negócio | Candidata a alvo? |
|---|---|---|---|---|---|---|
| | | | | | | |

## 12. Qualidade e Higiene dos Dados
*(Frente C)*
- [ ] Valores ausentes
- [ ] Dados duplicados
- [ ] Inconsistências entre tabelas
- [ ] Erros de formatação
- [ ] Problemas de codificação
- [ ] Registros inválidos
- [ ] Campos com baixa variabilidade
- [ ] Problemas de integração entre fontes
- [ ] Estratégias de tratamento adotadas

## 13. Análise de Vieses nos Dados
*(Frente D)*
- [ ] Viés de seleção
- [ ] Viés de coleta
- [ ] Viés temporal
- [ ] Viés de sobrevivência
- [ ] Viés de representação
- [ ] Evidências, impactos no modelo e estratégias de mitigação

## 14. Detecção de Outliers
*(Frente D)*
- [ ] Método utilizado (IQR, Z-score, visualização, regras de negócio, multivariada)
- [ ] Variáveis afetadas
- [ ] Quantidade de outliers
- [ ] Possíveis causas
- [ ] Estratégia de tratamento

## 15. Análise Exploratória de Dados (EDA)
*(Frente E)*
- [ ] Estatísticas descritivas
- [ ] Distribuição das variáveis
- [ ] Correlações
- [ ] Relações entre variáveis
- [ ] Análise temporal (se aplicável)
- [ ] Segmentações relevantes
- [ ] Visualizações (histogramas, boxplots, scatter plots, matriz de correlação, séries temporais)

## 16. Principais Descobertas Iniciais
*(Frente E)*
- [ ] Padrões relevantes
- [ ] Relações importantes
- [ ] Variáveis potencialmente preditivas
- [ ] Problemas inesperados nos dados

## 17. Implicações para as Próximas Etapas
*(Frente E)*
- [ ] Ajustes necessários no objetivo do projeto
- [ ] Dados adicionais necessários
- [ ] Variáveis promissoras para modelagem
- [ ] Transformações de dados necessárias
- [ ] Próximos passos do projeto
