"""Texto das etapas 3.4 a 6 + referências. Os números vêm dos CSVs gerados por notebooks/03_modelagem_avaliacao.ipynb."""
import pandas as pd

from docx_util import PENDENTE as P

BASE_MODELAGEM = 172_765
CANCELADOS = 7_754


def _f(valor, casas=3):
    return f"{valor:.{casas}f}".replace(".", ",")


def _pct(valor, casas=1):
    return f"{valor * 100:.{casas}f}%".replace(".", ",")


def _n(valor):
    return f"{int(round(valor)):,}".replace(",", ".")


def carregar_resultados(pasta):
    t050 = pd.read_csv(pasta / "metricas_teste_limiar_050.csv")
    tlim = pd.read_csv(pasta / "metricas_teste_limiar_recall80.csv")
    params = pd.read_csv(pasta / "melhores_hiperparametros.csv")
    erros = pd.read_csv(pasta / "erros_por_modal.csv")
    campeao = tlim.iloc[0]
    regra = tlim[tlim["Modelo"].str.startswith("Regra")].iloc[0]
    teto = pd.read_csv(pasta / "teto_teorico.csv", index_col=0)["valor"]
    auc_std = pd.read_csv(pasta / "auc_standard_class_por_variavel.csv", index_col=0)["AUC"]
    cv = pd.read_csv(pasta / "limiares_validacao_cruzada.csv")
    extra = pd.read_csv(pasta / "validacoes_complementares.csv", index_col=0)["valor"]
    positivos, fn, fp, vp = extra["teste_atrasados"], extra["teste_fn"], extra["teste_fp"], extra["teste_vp"]
    n_teste = extra["teste_itens"]
    taxa_base = t050.iloc[0]["Precisão"]
    return {
        "t050": t050, "tlim": tlim, "params": params, "erros": erros, "campeao": campeao, "regra": regra,
        "teto": teto, "auc_std": auc_std, "cv": cv, "extra": extra,
        "criterio": {"recall": 0.80, "precisao": taxa_base, "auc": 0.75},
        "taxa_base": taxa_base,
        "teste": {"n": n_teste, "pos": positivos, "vp": vp, "fn": fn, "fp": fp, "vn": n_teste - positivos - fp,
                  "alertas": vp + fp},
    }


def _nome(linha):
    return f"{linha['Modelo']} ({linha['Conjunto']})" if linha["Conjunto"] != "-" else linha["Modelo"]


def secao_3_4(w, res):
    n_teste = res["teste"]["n"]
    w.bullets([
        f"**Base de modelagem:** {_n(BASE_MODELAGEM)} itens de 62.897 pedidos (180.519 itens menos os {_n(CANCELADOS)} itens cancelados).",
        "**Unidade de previsão:** o modelo pontua cada **item**; como todos os itens de um pedido têm o mesmo alvo, a decisão operacional é por pedido usando a **maior probabilidade entre os itens** (seção 5.1 mostra as métricas nos dois níveis).",
        f"**Divisão 70/30 por pedido:** {_n(BASE_MODELAGEM - n_teste)} itens no treino e {_n(n_teste)} no teste, com `random_state = 42`. A divisão é feita por `Order Id` (`GroupShuffleSplit`), não por linha: cada pedido tem em média 2,7 itens e todos compartilham o mesmo alvo, modal, destino e horário. Dividir por linha colocaria itens do mesmo pedido no treino e no teste e o modelo seria avaliado em pedidos que já \"viu\" — um vazamento sutil que, numa primeira rodada com divisão por linha, inflou as métricas do campeão.",
        "**Validação cruzada:** ajuste de hiperparâmetros com **5 dobras agrupadas por pedido e estratificadas pelo alvo** (`StratifiedGroupKFold`), só dentro do treino. O teste só foi usado uma vez, na avaliação final.",
        f"**Desbalanceamento:** a base tem {_pct(res['taxa_base'])} de atrasos e {_pct(1 - res['taxa_base'])} sem atraso — desbalanceamento leve. Por isso **não foi usado SMOTE nem undersampling** (criaria ou descartaria pedidos sem necessidade). O equilíbrio entre recall e precisão foi controlado pelo **limiar de decisão**, escolhido por validação cruzada (seção 5.1).",
    ])


def secao_4_1(w, res):
    w.p("O problema é de **classificação binária supervisionada** (atrasa / não atrasa). Foram testados quatro algoritmos, do mais simples e explicável ao mais flexível, nos dois conjuntos de variáveis da seção 3.3, além de um baseline:")
    w.bullets([
        "**Baseline (sempre \"atraso\")** — a regra de tratar todo pedido como risco. Serve de piso: qualquer modelo útil precisa ter precisão bem acima dela.",
        "**Regressão Logística** — modelo linear e interpretável (coeficientes = peso de cada categoria). Bom ponto de partida e fácil de explicar à operação.",
        "**Árvore de Decisão** — gera regras do tipo \"se modal = First Class então atrasa\", que a operação lê diretamente; capta interações entre modal, região e horário.",
        "**Random Forest** — conjunto de árvores com amostragem; reduz a variância de uma árvore isolada e costuma ser robusto em dados tabulares.",
        "**Gradient Boosting (HistGradientBoosting do scikit-learn)** — árvores treinadas em sequência, cada uma corrigindo os erros da anterior; é o estado da arte em dados tabulares e lida bem com interações (como modal × hora do pedido).",
    ])
    w.p("Algoritmos de regressão, regras de associação e agrupamento não se aplicam, porque o alvo é uma classe conhecida (0/1) para todos os pedidos históricos.")


def secao_4_2(w, res, tabela_modelo):
    w.p("Cada combinação algoritmo × conjunto de variáveis foi treinada dentro de um `Pipeline` (one-hot + MinMaxScaler + modelo) e calibrada com **GridSearchCV** (5 dobras agrupadas por pedido, métrica **AUC-ROC**). A AUC foi usada na busca porque mede a capacidade de ordenar os pedidos por risco independentemente do limiar; o limiar foi escolhido depois, para cumprir o recall mínimo. Grades testadas:")
    w.bullets([
        "Regressão Logística: `C` ∈ {0,1; 1; 10} (força da regularização).",
        "Árvore de Decisão: `max_depth` ∈ {4; 8; 12} × `min_samples_leaf` ∈ {20; 100}.",
        "Random Forest (150 árvores): `max_depth` ∈ {10; 16} × `min_samples_leaf` ∈ {10; 50}.",
        "HistGradientBoosting (200 iterações): `learning_rate` ∈ {0,05; 0,1} × `max_leaf_nodes` ∈ {15; 31}.",
    ])
    p = res["params"].fillna("")
    linhas = []
    t = res["t050"].dropna(subset=["AUC CV"]).reset_index(drop=True)
    for i, row in p.iterrows():
        pares = [f"{c}={_fmt_param(row[c])}" for c in ["C", "max_depth", "min_samples_leaf", "learning_rate", "max_leaf_nodes"] if row[c] != ""]
        linhas.append([row["modelo"], ", ".join(pares), _f(t.loc[i, "AUC CV"], 4)])
    w.p("Melhor configuração encontrada para cada modelo:", espaco_depois=3)
    w.tabela_copiando(tabela_modelo, ["Modelo (conjunto)", "Melhores hiperparâmetros", "AUC média na validação cruzada"],
                      linhas, larguras=[3400, 3760, 2200], negrito_primeira_coluna=True)


def _fmt_param(v):
    try:
        f = float(v)
        return str(int(f)) if f.is_integer() else str(f).replace(".", ",")
    except (TypeError, ValueError):
        return str(v)


def secao_4_3(w, res, fig, tabela_modelo):
    t = res["t050"].dropna(subset=["AUC treino"])
    linhas = [[_nome(r), _f(r["Acurácia treino"]), _f(r["Acurácia"]), _f(r["AUC treino"]), _f(r["AUC"]), _f(r["AUC treino"] - r["AUC"])]
              for _, r in t.iterrows()]
    w.tabela_copiando(tabela_modelo, ["Modelo (conjunto)", "Acurácia treino", "Acurácia teste", "AUC treino", "AUC teste", "Diferença AUC"],
                      linhas, larguras=[2860, 1300, 1300, 1300, 1300, 1300], negrito_primeira_coluna=True)
    w.imagem(fig / "m01_treino_vs_teste.png", 6.0, "Figura 6 — AUC no treino e no teste por modelo.")
    grupo = t[t["Conjunto"] == "grupo"]
    amp = t[t["Conjunto"] == "ampliado"]
    gap_rf = float(amp.loc[amp["Modelo"] == "Random Forest", "AUC treino"].iloc[0] - amp.loc[amp["Modelo"] == "Random Forest", "AUC"].iloc[0])
    gap_hgb = float(amp.loc[amp["Modelo"].str.startswith("Gradient"), "AUC treino"].iloc[0] - amp.loc[amp["Modelo"].str.startswith("Gradient"), "AUC"].iloc[0])
    w.bullets([
        f"**Conjunto do grupo — sem overfitting, mas com sinal de underfitting:** treino e teste praticamente iguais (AUC ≈ {_f(grupo['AUC'].mean(), 2)} em todos os algoritmos). Com só 4 variáveis categóricas, todos os modelos chegam ao mesmo teto: o modal sozinho explica quase tudo o que essas variáveis conseguem explicar, e trocar de algoritmo não ajuda. A limitação está nas variáveis, não no modelo.",
        f"**Conjunto ampliado — overfitting nos modelos de árvore:** a diferença de AUC entre treino e teste sobe para {_f(gap_rf)} no Random Forest (overfitting claro: ele decora combinações de região, produto e horário que não se repetem) e {_f(gap_hgb)} no Gradient Boosting (moderado). Mesmo assim, a AUC de teste do conjunto ampliado fica acima da do conjunto do grupo, porque a variável nova que importa (hora do pedido) traz sinal real. A diferença foi controlada limitando profundidade, tamanho mínimo das folhas e número de folhas na busca de hiperparâmetros.",
        "Na validação cruzada as médias das 5 dobras ficaram próximas da AUC de teste, o que confirma que o resultado não depende de uma divisão específica.",
    ])


def _criterios_falhos(c, res):
    falhas = []
    if c["Recall"] < res["criterio"]["recall"]:
        falhas.append(f"recall {_f(c['Recall'])} < 0,80")
    if c["Precisão"] <= res["taxa_base"]:
        falhas.append(f"precisão {_f(c['Precisão'])} ≤ taxa base")
    if c["AUC"] < res["criterio"]["auc"]:
        falhas.append(f"AUC {_f(c['AUC'])} < 0,75")
    return falhas


def secao_5_1(w, res, fig, tabela_modelo):
    w.p("**Tabela 1 — Métricas na base de teste com o limiar padrão (0,50).** Classe positiva = \"atraso\".", espaco_depois=3)
    cab = ["Algoritmo / Modelo", "Acurácia", "Precisão (Precision)", "Sensibilidade (Recall)", "F1-Score", "AUC / Curva ROC"]
    larg = [2860, 1300, 1300, 1300, 1300, 1300]
    linhas = [[_nome(r), _f(r["Acurácia"]), _f(r["Precisão"]), _f(r["Recall"]), _f(r["F1"]), _f(r["AUC"])] for _, r in res["t050"].iterrows()]
    w.tabela_copiando(tabela_modelo, cab, linhas, larguras=larg, negrito_primeira_coluna=True)
    t = res["t050"].dropna(subset=["AUC CV"])
    w.p(f"Com o limiar 0,50 todos os modelos têm precisão alta ({_f(t['Precisão'].min(), 2)}–{_f(t['Precisão'].max(), 2)}), mas recall baixo ({_f(t['Recall'].min(), 2)}–{_f(t['Recall'].max(), 2)}): apontam os atrasos \"certos\" (First e Second Class, Same Day à tarde) e deixam passar os do Standard Class. Nenhum atende à meta de recall ≥ 0,80.")
    w.p("**Escolha do limiar e do campeão (só com o treino).** Para cada modelo foram geradas previsões *out-of-fold* (validação cruzada agrupada por pedido) e escolhido o **maior limiar que ainda dá recall ≥ 0,80**. O campeão é o modelo com a **maior precisão out-of-fold mantendo recall ≥ 0,80** — exatamente o objetivo do negócio. Só depois os limiares foram aplicados ao teste. Como referência, a tabela inclui a **regra de negócio sem ML** (alertar todo First Class, Second Class e Same Day feito a partir do meio-dia).", espaco_depois=3)
    w.p("**Tabela 2 — Métricas na base de teste com o limiar escolhido na validação cruzada (meta: recall ≥ 0,80).** O campeão está na primeira linha.", espaco_depois=3)
    lin2 = []
    for _, r in res["tlim"].iterrows():
        rotulo = _nome(r) if pd.isna(r["Limiar"]) else f"{_nome(r)} — limiar {_f(r['Limiar'], 2)}"
        lin2.append([rotulo, _f(r["Acurácia"]), _f(r["Precisão"]), _f(r["Recall"]), _f(r["F1"]), _f(r["AUC"]) if not pd.isna(r["Limiar"]) else "—"])
    w.tabela_copiando(tabela_modelo, cab, lin2, larguras=larg, negrito_primeira_coluna=True)
    c = res["campeao"]
    falhas = _criterios_falhos(c, res)
    if not falhas:
        veredito = "**atende aos três critérios de aceitação** (recall ≥ 0,80; precisão acima da taxa base; AUC ≥ 0,75)"
    else:
        veredito = "**não atende a todos os critérios de aceitação** (" + "; ".join(falhas) + ")"
    w.p(f"O campeão, **{c['Modelo']} com o conjunto {c['Conjunto']}**, chega no teste a recall {_f(c['Recall'])}, precisão {_f(c['Precisão'])} e AUC {_f(c['AUC'])} — {veredito}. A regra de negócio sem ML tem precisão muito maior ({_f(res['regra']['Precisão'])}), mas recall de apenas {_f(res['regra']['Recall'])}: ela é o ponto de partida que o modelo precisa estender para chegar à meta.")
    if falhas:
        tl = res["tlim"]
        outros = tl[(tl["Recall"] >= 0.80) & (tl["Precisão"] > res["taxa_base"]) & tl["Limiar"].notna()
                    & (tl["AUC"] >= 0.75)].sort_values("Precisão", ascending=False)
        txt_outros = ""
        if len(outros):
            o = outros.iloc[0]
            txt_outros = f" Outro modelo ({_nome(o)}) chegou a recall {_f(o['Recall'])} no teste, mas não foi escolhido porque a escolha tinha que ser feita só com a validação cruzada — trocar de campeão depois de ver o teste seria usar o teste para escolher."
        w.p(f"**Por que o recall ficou um pouco abaixo da meta no teste?** O limiar escolhido na validação cruzada ({_f(c['Limiar'], 3)}) cai exatamente na faixa de probabilidade dos pedidos Standard Class (taxa de atraso ≈ 40%), onde o modelo não consegue diferenciar os pedidos. Nessa faixa, uma diferença mínima entre a amostra de treino e a de teste muda a quantidade de pedidos Standard Class alertados e desloca o recall em alguns pontos. Na validação cruzada o mesmo limiar entregou recall 0,80; no teste, {_f(c['Recall'])}.{txt_outros} A seção 5.2 mostra que isso é um limite dos dados, não do algoritmo.")
    ex = res["extra"]
    w.p(f"**Validações complementares** (`src/validacoes_complementares.py`): (1) **por pedido** (probabilidade máxima entre os itens), o campeão tem recall {_f(ex['pedido_recall'])}, precisão {_f(ex['pedido_precisao'])} e AUC {_f(ex['pedido_auc'])} em {_n(ex['teste_pedidos'])} pedidos de teste — no nível em que a operação decide, **a meta de recall é atingida**; (2) **teste temporal** — treinando só com pedidos até 30/06/2017 e testando nos {_n(ex['temporal_itens_teste'])} itens de julho/2017 em diante, o mesmo limiar dá recall {_f(ex['temporal_recall'])}, precisão {_f(ex['temporal_precisao'])} e AUC {_f(ex['temporal_auc'])}. A AUC se mantém no futuro, mas o par recall/precisão se desloca, o que confirma que o limiar fica numa faixa sensível e precisa ser recalibrado a cada retreino (seção 6.4).")
    w.imagem(fig / "m02_matriz_confusao.png", 6.4, "Figura 7 — Matriz de confusão do campeão na base de teste, com o limiar 0,50 e com o limiar escolhido.")
    w.imagem(fig / "m03_roc_precisao_recall.png", 6.5, "Figura 8 — Curvas ROC (teste) e curva precisão × recall do campeão; a linha vermelha marca a meta de recall e a cinza, a taxa de atraso.")


def secao_5_2(w, res, fig):
    t = res["teste"]
    c = res["campeao"]
    regra = res["regra"]
    teto = res["teto"]
    reducao = 1 - t["alertas"] / t["n"]
    auc_max = res["auc_std"].max()
    w.p(f"**Tradução para a operação (base de teste: {_n(t['n'])} itens, {_n(t['pos'])} atrasados).**", espaco_depois=3)
    w.bullets([
        f"**Sem modelo** (tratar tudo como risco): para alcançar todos os atrasos, a operação teria que agir sobre **100%** dos pedidos — e {_pct(1 - res['taxa_base'])} dessas ações seriam desnecessárias.",
        f"**Regra de negócio** (modal + corte do meio-dia): antecipa {_pct(regra['Recall'], 0)} dos atrasos e acerta {_pct(regra['Precisão'], 0)} dos alertas. É a parte **estrutural** do atraso — prazos que a operação não cumpre.",
        f"**Modelo campeão no limiar da meta:** emite {_n(t['alertas'])} alertas (**{_pct(reducao, 0)} menos ações** que alertar tudo) e captura **{_n(t['vp'])} atrasos ({_pct(c['Recall'], 0)})**; cerca de {round(c['Precisão'] * 10)} em cada 10 alertas se confirmam. Ficam de fora {_n(t['fn'])} atrasos, praticamente todos do Standard Class.",
    ])
    w.p(f"**Qual é o limite destes dados?** Para saber se os erros são do modelo ou dos dados, cada variável disponível no momento do pedido foi testada sozinha, só nos pedidos Standard Class (notebook 03, seção 5b). **Todas tiveram AUC entre {_f(res['auc_std'].min(), 2)} e {_f(auc_max, 2)}** — o mesmo que sortear — e um modelo com **todas as variáveis juntas** (que capta interações) também ficou em AUC {_f(res['extra']['standard_multivariado_auc'], 2)}. Ou seja, dentro do Standard Class o atraso não depende de nada que se saiba no momento do pedido (destino, produto, pagamento, valor, horário). Como referência de melhor caso — acertar 100% dos atrasos estruturais e completar a meta escolhendo pedidos Standard Class ao acaso —, **a precisão com recall 0,80 seria {_f(teto['precisao_maxima_recall_080'])}**. O campeão fica nesse patamar (precisão {_f(c['Precisão'])} com recall {_f(c['Recall'])}), ou seja, **extrai praticamente todo o sinal disponível**: melhorar de verdade exige dados novos (transportadora, estoque, rota), não outro algoritmo.")
    w.imagem(fig / "m04_importancia_variaveis.png", 5.4, "Figura 9 — Importância por permutação das variáveis no modelo campeão (queda de AUC ao embaralhar cada variável).")
    w.p("**O que o modelo aprendeu.** O **modal de envio** é de longe o fator principal; em segundo lugar vem a **hora em que o pedido foi feito**. A Figura 10 mostra o porquê: **no Same Day existe um corte exato ao meio-dia** — pedidos feitos até 11h59 nunca atrasam e pedidos feitos a partir das 12h atrasam sempre. Nos outros modais a hora não altera a taxa. É uma regra operacional clara (horário de corte do envio no mesmo dia) e foi um dos pontos levados ao parceiro extensionista.")
    w.imagem(fig / "m05_atraso_por_hora.png", 5.8, "Figura 10 — Taxa de atraso por hora do pedido em cada modal; a linha pontilhada marca o meio-dia.")
    w.p("**Escolha do modelo final e forma de uso.**", espaco_depois=3)
    w.bullets([
        f"O campeão foi escolhido pela **maior precisão out-of-fold com recall ≥ 0,80** (critério do negócio, decidido só com o treino): **{c['Modelo']} ({c['Conjunto']})**. Como no teste por item o recall ficou {_f(c['Recall'])} (meta 0,80) e por pedido {_f(res['extra']['pedido_recall'])}, ele é apresentado como **modelo candidato para piloto**, não como modelo aprovado sem ressalvas: a implantação deve começar acompanhada (seção 6.4) e com o limiar recalibrado.",
        f"Na prática, a recomendação é usar o escore em **duas faixas**: (1) **alerta forte** — pedidos estruturais (First/Second Class, Same Day à tarde), com precisão em torno de {_f(regra['Precisão'], 2)}, para ação preventiva de verdade (rever modal/prazo, avisar o cliente); (2) **acompanhamento** — os demais pedidos acima do limiar da meta, que entram numa fila de monitoramento, já que ali o alerta acerta menos.",
        "O resultado mais valioso para o negócio é o diagnóstico: **a maior parte do atraso previsível é causada pelo próprio prazo prometido** (First Class promete 1 dia e nunca cumpre; Same Day depois do meio-dia não sai no mesmo dia). Corrigir esses prazos reduz o atraso sem precisar de modelo nenhum.",
    ])


def secao_5_3(w, res, tabela_modelo):
    e = res["erros"]
    linhas = [[r["Shipping Mode"], _n(r["pedidos"]), _pct(r["taxa_atraso"]), _pct(r["alertas"]), _n(r["FN"]), _n(r["FP"]), _pct(r["recall_no_modal"])]
              for _, r in e.iterrows()]
    w.p("**Tabela 3 — Erros do modelo campeão por modal de envio (base de teste, limiar da meta).**", espaco_depois=3)
    w.tabela_copiando(tabela_modelo, ["Modal", "Itens", "Taxa de atraso", "% alertados", "Falsos negativos", "Falsos positivos", "Recall no modal"],
                      linhas, larguras=[1760, 1100, 1300, 1300, 1300, 1300, 1300], negrito_primeira_coluna=True)
    std = e[e["Shipping Mode"] == "Standard Class"].iloc[0]
    sec = e[e["Shipping Mode"] == "Second Class"].iloc[0]
    sd = e[e["Shipping Mode"] == "Same Day"].iloc[0]
    w.bullets([
        "**First Class:** depois de tirar os cancelados, todos os pedidos atrasam e todos são sinalizados — sem erro. O prazo prometido de 1 dia não é cumprido pela operação.",
        f"**Same Day:** {_n(sd['FN'])} falsos negativos e {_n(sd['FP'])} falsos positivos, graças ao corte do meio-dia.",
        f"**Second Class:** o modelo sinaliza {_pct(sec['alertas'], 0)} dos pedidos (≈{_pct(sec['taxa_atraso'], 0)} atrasam). Gera {_n(sec['FP'])} falsos positivos e {_n(sec['FN'])} falsos negativos.",
        f"**Standard Class concentra todos os erros relevantes:** {_n(std['FN'])} falsos negativos e {_n(std['FP'])} falsos positivos; o recall nesse modal é {_pct(std['recall_no_modal'], 0)} e o modelo alerta {_pct(std['alertas'], 0)} dos pedidos, quase a mesma proporção dos que atrasam ({_pct(std['taxa_atraso'], 0)}). Como mostrado na seção 5.2, nenhuma variável separa atrasados de não atrasados nesse modal — os alertas ali são praticamente sorteados. O atraso no Standard Class depende de fatores que a base não tem (transportadora, estoque, rota, clima).",
        "**Entre mercados de destino**, o recall varia pouco (de cerca de 0,74 na África a 0,80 na Europa — diferença explicada pela mistura de modais de cada mercado), ou seja, o modelo não favorece nem prejudica sistematicamente nenhuma região.",
    ])
    w.p("**Custo de cada erro.** O **falso negativo** é o erro caro: o pedido atrasa sem aviso, o cliente reclama e pode haver frete de compensação ou cancelamento. O **falso positivo** custa uma ação preventiva desnecessária (priorizar a expedição, avisar o cliente de um possível atraso) — mais barato que o atraso não previsto. Por isso o limiar foi deslocado a favor do recall. Mas no Standard Class esse deslocamento só troca falsos negativos por falsos positivos quase na mesma proporção; a forma de reduzir os dois ao mesmo tempo é obter variáveis operacionais novas, que a base pública não traz.")


def secao_6_1(w, res):
    lim = _f(res["campeao"]["Limiar"], 2)
    w.p(f"A solução é entregue de duas formas que usam o mesmo artefato: **pontuação em lote (batch scoring)**, executada antes de cada janela de expedição, e uma **API REST em FastAPI empacotada em Docker**, que pontua cada pedido no momento em que é liberado.")
    w.bullets([
        "**Artefato:** o pipeline completo (pré-processamento + modelo) e o limiar ficam em `models/modelo_risco_atraso.joblib`, gerado pelo notebook `03_modelagem_avaliacao.ipynb`.",
        "**Execução:** `python src/pontuar_pedidos.py pedidos_do_dia.csv saida.csv` lê os pedidos novos (as mesmas colunas do DataCo usadas pelo modelo), calcula a probabilidade de atraso, aplica o limiar " + lim + " e devolve três colunas: `prob_atraso`, `risco_atraso` (0/1) e `acao_sugerida`.",
        "**Ação sugerida (duas faixas, seção 5.2):** probabilidade ≥ 0,70 (pedidos estruturais: First/Second Class, Same Day à tarde) → **alerta forte**: rever modal/prazo antes de enviar e avisar o cliente; entre o limiar e 0,70 → **acompanhamento**: fila de monitoramento da expedição; abaixo do limiar → fluxo normal.",
        "**API REST (`src/api.py`):** `GET /saude` informa o modelo carregado e o limiar; `POST /prever` recebe de 1 a 1.000 itens de pedido em JSON (as mesmas colunas do DataCo) e devolve, para cada um, `prob_atraso`, `risco_atraso`, `acao_sugerida` e, quando há `Order Id`, a probabilidade agregada do pedido (`prob_atraso_pedido`, a maior entre os itens), além de um resumo com o total de itens em risco. A entrada é validada por esquema (Pydantic): modal fora dos quatro valores, data fora do formato, quantidade zero ou em texto, desconto fora de 0–1, valor negativo ou infinito e texto vazio são recusados com erro 422 antes de chegar ao modelo; item sem `Order Id` é pontuado sozinho, sem agregado de pedido. A documentação interativa fica em `/docs`.",
        "**Docker:** o `Dockerfile` tem dois alvos — `teste`, que instala as dependências fixadas em `requirements-api.txt` e roda os 26 testes automatizados (17 da API e 9 da pontuação), e `api`, que copia o modelo, roda como usuário sem privilégios (sem permissão de escrita no código e no modelo) e expõe a porta 8000 com *healthcheck*. Uso: `docker build -t risco-atraso .` e `docker run -p 127.0.0.1:8000:8000 risco-atraso` (só na máquina local, pois a API ainda não tem autenticação). Validação feita: a imagem subiu com o modelo real e pontuou amostras reais da base (1.000 itens: recall 0,79, precisão 0,69, coerente com o teste da seção 5.1).",
        "**Integração:** o sistema de pedidos (ou uma planilha com um script simples) chama `POST /prever` quando o pedido é liberado e mostra a ação sugerida para a expedição; o lote diário continua disponível para quem prefere a lista consolidada.",
        "**Regra operacional imediata, sem modelo:** pedidos Same Day feitos depois do meio-dia devem ter o prazo prometido revisto ou não ser oferecidos como \"mesmo dia\" — o dado mostra 100% de atraso nesse caso.",
    ])


def secao_6_2(w, fig, tabela_modelo):
    w.p("**Atividade extensionista — validação do modelo com uma empresa real.** A disciplina exige conectar o projeto a uma organização real. Como o modelo foi treinado em uma base pública, a contribuição do parceiro foi validar o problema e o uso da solução numa operação de verdade, e a contribuição do grupo para o parceiro é um diagnóstico de onde nascem os atrasos e uma proposta prática para preveni-los.")
    w.bullets([
        "**Empresa parceira:** Bem Mais Hortifruti — distribuidora de hortifrúti no centro de São Paulo; cerca de 18 a 19 clientes recorrentes (restaurantes, padarias, comércios e casas de repouso) e média de 10 pedidos de entrega por dia.",
        "**Pessoa entrevistada:** Yara Ferreira, responsável administrativa (recebe e monta os pedidos, controla pagamentos e emite notas).",
        "**Data, local e duração:** 20/11/2026, entrevista presencial gravada em vídeo, cerca de 8 minutos de gravação (5 min 34 s após a edição).",
        "**Integrante do grupo que conduziu a entrevista:** Jonatas Nascimento.",
        "**Roteiro:** (1) como a operação funciona; (2) onde e por que o atraso acontece; (3) apresentação dos achados do modelo com os gráficos (atraso por modal, horário de corte, tamanho do pedido); (4) se uma ferramenta de previsão ajudaria no dia a dia.",
    ])
    w.p("**O que a entrevista mostrou.** Na Bem Mais, os pedidos chegam todos por WhatsApp até cerca de 20h do dia anterior, a equipe compra e separa as mercadorias no entreposto e entrega por rota, em dias combinados com cada cliente. Segundo a entrevistada, não existem pedidos \"rápidos\" planejados: o atraso nasce de **pedidos urgentes fora da rota** e de **pedidos com muitos itens em pequena quantidade**. Se a equipe ainda está no entreposto, o pedido urgente é encaixado com atraso de horas; se o caminhão já saiu, é preciso alguém voltar, pedir ao fornecedor ou contratar um frete avulso, e o mais provável é ficar para o dia seguinte. Como o caminhão só sai carregado, **um pedido demorado atrasa todos os clientes do dia**. Isso acontece \"com bastante frequência\", mas a empresa não mede a taxa de atraso.")
    w.p("**Validação dos achados do modelo:**")
    w.tabela_copiando(tabela_modelo, ["Achado do modelo (base DataCo)", "O que a parceira relatou", "Resultado"], [
        ["Os envios mais rápidos atrasam mais: o prazo prometido é menor do que a operação consegue cumprir", "O atraso vem do pedido urgente, que precisa ser encaixado fora da rota já planejada", "Confirma o mecanismo"],
        ["Existe um horário de corte: pedido Same Day feito depois do meio-dia sempre atrasa", "Corte às 20h do dia anterior; o que chega depois ou fora da rota atrasa ou fica para o dia seguinte", "Confirma"],
        ["Região e tamanho do pedido quase não mudam o atraso", "Pedidos grandes e variados atrasam muito, porque exigem passar em vários setores do entreposto e seguram o caminhão", "Contesta: na operação dela a composição do pedido importa"],
        ["Faltam dados operacionais para prever o Standard Class", "Uma ferramenta ajudaria se trouxesse trânsito, acidentes, clima e o horário previsto de chegada em cada cliente", "Confirma a limitação e indica os dados que faltam"],
    ], larguras=[3200, 3800, 2360], negrito_primeira_coluna=True)
    w.p("A divergência sobre o tamanho do pedido tem explicação: na base DataCo cada item é uma linha e o pedido não espera os demais para sair, enquanto na distribuidora todos os pedidos dividem o mesmo caminhão. Por isso, uma versão do modelo para o parceiro deve incluir o **número de itens e de setores por pedido**, além dos dados que ela citou (trânsito, clima, horário de chegada da mercadoria no entreposto).")
    w.p("**Resposta sobre o uso da ferramenta:** \"Olha, eu acho que sim. Principalmente com a previsibilidade que eu preciso pra passar pro meu cliente\" — saber se há trânsito, acidente ou chuva e a que horas vai chegar em cada cliente. E concluiu: \"Me ajudaria bastante.\"")
    fotos = fig / "p01_parceiro_fotos.jpg"
    if fotos.exists():
        w.imagem(fotos, 5.6, "Figura 11 — Registro fotográfico da operação da Bem Mais Hortifruti: pátio de carga e veículos de entrega, área coberta com as caixas de hortifrúti, estoque interno e sacaria no galpão (placas e telefones borrados).")
    else:
        w.p(P + " **Registro fotográfico:** [inserir as fotos do local, com placas e telefones borrados].")
    w.p("**Vídeo da entrevista (5 min 34 s, editado):** https://drive.google.com/file/d/1jj9oOHJch1kgryF_7qUGpGqBf9ANox7N/view?usp=sharing")
    w.p("**Impacto para o parceiro e para a sociedade.** Para o parceiro, o projeto entrega (1) um diagnóstico de que o atraso depende mais do **horário de corte, dos pedidos fora da rota e da composição do pedido** do que da região; (2) uma ação imediata e barata — **começar a registrar, por pedido, o horário de saída e de entrega**, o que hoje não é medido; e (3) um método replicável para priorizar pedidos de risco com dados que a empresa já tem ou pode passar a coletar. Para a sociedade, entregas de alimentos perecíveis no prazo significam menos desperdício de comida, menos fretes avulsos para compensar atrasos e restaurantes, padarias e casas de repouso abastecidos na hora certa — ganhos que alcançam principalmente pequenos negócios, que não têm equipe de dados.")


def secao_6_3(w, res):
    c = res["campeao"]
    w.p("A narrativa para gestores e stakeholders não técnicos segue cinco passos:")
    w.bullets([
        "**O problema:** mais da metade dos pedidos chega atrasada — 55% em todos os anos de 2015 a 2018. Não é um pico, é a regra.",
        "**A surpresa:** quem mais atrasa são os envios mais rápidos. First Class atrasa em todos os pedidos enviados, e Second Class em 8 de cada 10. O prazo prometido é mais curto do que a operação consegue cumprir. E no Same Day há um horário de corte escondido: pedido feito depois do meio-dia sempre atrasa.",
        "**O limite:** no Standard Class (60% dos pedidos) o atraso não tem relação com nada que se sabe no momento do pedido; ali o modelo não faz milagre, e melhorar exige dados da operação (transportadora, estoque, rota).",
        f"**A solução:** um modelo que, no momento do pedido, dá uma nota de risco. Ele confirma a regra estrutural (First/Second Class e Same Day à tarde: cerca de {round(res['regra']['Precisão'] * 10)} em cada 10 alertas se confirmam) e, para chegar a {_pct(c['Recall'], 0)} dos atrasos, estende o alerta a parte do Standard Class. A operação deixa de tratar todos os pedidos como urgentes.",
        "**A decisão:** (1) rever os prazos prometidos do First e Second Class; (2) aplicar o corte do meio-dia no Same Day; (3) usar a lista diária de pedidos de risco para priorizar a expedição e avisar o cliente antes que ele reclame; (4) começar a registrar transportadora e estoque para a próxima versão do modelo.",
    ])
    w.p("A apresentação em vídeo (cerca de 10 minutos, 17 slides) segue essa narrativa e usa a taxa de atraso por ano, a taxa por modal (Figura 4), o corte do meio-dia (Figura 10), a matriz de confusão (Figura 7), a importância das variáveis (Figura 9) e as fotos da visita à parceira (Figura 11).")


def _roi(precisao, recall, evitavel, razao):
    """Retorno por unidade de custo dos alertas, a cada 100 pedidos que atrasariam.

    Cada alerta custa 1 unidade (Ct); evitar um atraso vale `razao` unidades (Ca / Ct); só a fração
    `evitavel` dos atrasos alertados é de fato evitada. ROI = (VP·e·Ca − alertas·Ct) / (alertas·Ct) = e·razão·precisão − 1.
    """
    vp = 100 * recall
    alertas = vp / precisao
    beneficio = vp * evitavel * razao - alertas
    return beneficio / alertas, beneficio


def secao_6_4(w, res, tabela_modelo):
    c, r = res["campeao"], res["regra"]
    w.p("**Atendimento aos comentários da avaliação da entrega final.** Os quatro pontos levantados pelo professor foram tratados assim:")
    w.tabela_copiando(tabela_modelo, ["Comentário do professor", "Como foi resolvido", "Onde"], [
        ["Integrar trânsito em tempo real, rota e estoque para diferenciar o risco dentro do Standard Class", "Especificação das variáveis operacionais, de onde vêm e em que momento existem, com o plano de coleta na Bem Mais (a base pública não as tem)", "6.4 — Variáveis operacionais"],
        ["Evoluir de script em lote para API REST em FastAPI com Docker", "API implementada (`src/api.py`), com validação de entrada por esquema, 26 testes automatizados e imagem Docker testada com o modelo real", "6.1 e repositório"],
        ["Preencher o número da equipe e os RAs pendentes no cabeçalho", "Grupo 12 e os RAs dos sete integrantes na capa", "Capa e 1.1"],
        ["Conduzir teste em modo sombra na Bem Mais Hortifruti e quantificar o ROI", "Protocolo proposto para validação futura com a parceira (medir, rodar em sombra e depois um piloto controlado) e análise de sensibilidade do ROI com as métricas do modelo: ponto de equilíbrio, a confirmar com os custos e a eficácia medidos", "6.4 — Modo sombra e ROI"],
    ], larguras=[3200, 4200, 1960], negrito_primeira_coluna=True)

    w.p("**Variáveis operacionais para o Standard Class.** O Standard Class concentra quase todos os erros porque, nele, nenhuma variável conhecida no momento do pedido separa atraso de não atraso (seção 5.2). Composição do pedido, pedido urgente fora da rota, trânsito e clima foram citados pela entrevistada; rota e estoque vêm do comentário do professor e da análise do grupo. Nenhuma delas existe na base DataCo, então entram como contrato de dados da próxima versão:")
    w.tabela_copiando(tabela_modelo, ["Variável", "Fonte", "Quando existe", "Como entra no modelo"], [
        ["Trânsito na rota (tempo previsto ÷ tempo normal)", "API de mapas (Google Maps, Waze ou TomTom)", "No despacho do caminhão", "Numérica; atualiza a nota de risco"],
        ["Rota: nº de paradas, distância e posição do cliente na rota", "Roteirização do dia", "No fechamento da rota", "Numéricas"],
        ["Estoque: itens em falta que exigem compra extra no entreposto", "Lista de compras e conferência da separação", "Na separação", "Contagem de itens em falta"],
        ["Composição do pedido: nº de itens e de setores do entreposto", "Pedido recebido por WhatsApp ou planilha", "No recebimento do pedido", "Numéricas (ponto contestado pela parceira)"],
        ["Pedido urgente fora da rota", "Registro do atendimento", "No recebimento", "Binária"],
        ["Chuva e alertas de clima", "API meteorológica", "Previsão do dia", "Binária ou mm previstos"],
    ], larguras=[2700, 2500, 1900, 2260], negrito_primeira_coluna=True)
    w.p("Com esses campos, o mesmo pipeline (seção 3.4) ganha novas colunas e a API passa a aceitá-las como opcionais, sem mudar o contrato atual. Como no DataCo, cada variável só entra se existir **antes** da decisão de expedir, para não reintroduzir vazamento.")

    w.p("**Teste em modo sombra na Bem Mais Hortifruti.** No modo sombra o modelo roda, mas ninguém age pelo alerta; depois os alertas são comparados com o que de fato aconteceu. O protocolo abaixo é uma proposta do grupo para validação futura com a parceira (ainda não apresentada nem executada; depende de a empresa passar a registrar os pedidos, o que hoje não faz):")
    w.bullets([
        "**Semanas 1 a 4 — medir:** a equipe registra, por pedido, o horário do pedido, nº de itens e de setores, se foi urgente fora da rota, horário de saída do caminhão e horário de entrega. O atraso é definido como entrega depois da janela combinada com o cliente. Hoje nada disso é medido, então esta etapa já entrega a primeira taxa de atraso real da empresa.",
        "**Semanas 5 a 8 — sombra:** a cada manhã é gerada a lista de pedidos de risco — primeiro com a regra de negócio adaptada (corte das 20h e pedido urgente fora da rota) e, assim que houver dados suficientes, com o modelo retreinado nos registros da própria Bem Mais. Ninguém muda a operação por causa da lista.",
        "**Medidas:** recall e precisão locais; custo médio de um atraso (produto perdido, desconto ou reembolso, frete avulso); custo de tratar um alerta (minutos da equipe para remanejar ou avisar o cliente).",
        "**Semanas 9 a 12 — piloto controlado:** o modo sombra mede quantos atrasos o alerta antecipa, mas não quanto a ação evita (a fração e da fórmula abaixo). Para isso, a ação (separar primeiro, remanejar a rota ou avisar o cliente) é aplicada em dias alternados, e a taxa de atraso dos pedidos alertados é comparada entre dias com e sem ação.",
        "**Critério para usar de verdade:** recall local ≥ 0,80 no modo sombra e ROI positivo no piloto, com os custos e a fração evitada medidos.",
    ])
    w.p(f"**ROI.** Com Ct o custo de tratar um alerta, Ca o custo de um atraso e e a fração dos atrasos alertados que a ação consegue evitar, o retorno é ROI = (atrasos evitados × Ca − alertas × Ct) ÷ (alertas × Ct), que, com as métricas do modelo, vira **ROI = e × (Ca ÷ Ct) × precisão − 1**. Com a precisão do campeão ({_f(c['Precisão'])}), o modelo **se paga sempre que e × Ca ÷ Ct > {_f(1 / c['Precisão'], 2)}**, isto é, quando evitar um atraso vale mais que cerca de 1,5 vez o custo de tratar um alerta, já descontada a parte dos atrasos que não dá para evitar. Os custos saem do modo sombra e a fração evitada, do piloto; até lá, a tabela abaixo é uma análise de sensibilidade, por 100 itens que atrasariam (métricas por item da seção 5.1, as mesmas para modelo e regra), em unidades do custo de um alerta:")
    linhas = []
    for e in (0.25, 0.50):
        for razao in (2, 5, 10):
            roi_m, ben_m = _roi(c["Precisão"], c["Recall"], e, razao)
            roi_r, ben_r = _roi(r["Precisão"], r["Recall"], e, razao)
            linhas.append([f"{_pct(e, 0)} · {razao}×", f"{_pct(roi_m, 0)} ({ben_m:+.0f})", f"{_pct(roi_r, 0)} ({ben_r:+.0f})"])
    w.tabela_copiando(tabela_modelo, ["Fração evitável · Ca ÷ Ct", "Modelo: ROI (benefício líquido)", "Regra simples: ROI (benefício líquido)"], linhas, larguras=[3000, 3180, 3180], negrito_primeira_coluna=True)
    cruzamento = (c["Recall"] / c["Precisão"] - r["Recall"] / r["Precisão"]) / (c["Recall"] - r["Recall"])
    w.p(f"A regra simples tem ROI maior por alerta, porque acerta mais quando alerta (precisão {_f(r['Precisão'])}), mas pega só {_pct(r['Recall'], 0)} dos atrasos. O **benefício líquido do modelo passa o da regra quando e × Ca ÷ Ct for maior que {_f(cruzamento, 1)}** — por exemplo, metade dos atrasos evitável e um atraso custando mais de 5 alertas —, porque ele evita mais atrasos. Os números são ilustrativos: a decisão final depende dos custos e da fração evitada medidos na Bem Mais.")

    w.bullets([
        "**Monitoramento do desempenho:** depois que cada pedido é entregue, o resultado real (atrasou ou não) é comparado com a previsão. Mensalmente, calculam-se recall, precisão e AUC; **se o recall cair abaixo de 0,75 ou a precisão abaixo de 0,65 por dois meses seguidos, o modelo é retreinado**.",
        "**Drift de dados:** acompanhar a distribuição das entradas (participação de cada modal, mercado e faixa de horário) com o PSI (*Population Stability Index*); PSI > 0,2 em qualquer variável importante dispara uma revisão.",
        "**Drift de conceito:** a taxa real de atraso por modal é acompanhada; se a operação mudar os prazos prometidos ou a transportadora, a relação aprendida deixa de valer e o modelo deve ser retreinado com os dados novos.",
        "**Retreino:** trimestral com os últimos 12 meses de pedidos, ou antes, se algum gatilho acima disparar. O limiar é recalculado a cada retreino para manter o recall ≥ 0,80.",
        "**Governança:** cada versão do modelo é salva com data, dados usados, métricas e limiar; mudanças passam por *pull request* revisado no repositório do projeto; o modelo não usa dados pessoais (só modal, destino, produto, pagamento e horário).",
        "**Limitações metodológicas assumidas:** os hiperparâmetros foram escolhidos com validação cruzada no treino inteiro e o limiar/campeão com previsões out-of-fold desses mesmos hiperparâmetros (sem validação cruzada aninhada), o que deixa a precisão de validação levemente otimista; a divisão principal é aleatória por pedido (o teste temporal da seção 5.1 complementa); e a base é pública e simulada.",
        "**Próximos passos:** executar o modo sombra na Bem Mais Hortifruti e medir os custos reais; coletar as variáveis operacionais da tabela acima e retreinar o modelo com os dados do parceiro; escolher o limiar pelo custo total (não só pelo recall) assim que os custos forem conhecidos; publicar a API num serviço de nuvem com autenticação quando houver uso real.",
    ])


def secao_6_5(w, res):
    w.bullets([
        "**O dado manda mais que o algoritmo.** Com as 4 variáveis iniciais, todos os algoritmos empataram; o ganho veio de acrescentar informação (sobretudo a hora do pedido), não de trocar de modelo.",
        "**Vazamento aparece de formas sutis.** Além das colunas óbvias (prazo real, data de envio, status de entrega), descobrimos que dividir a base por linha punha itens do mesmo pedido no treino e no teste e inflava as métricas. Separar por pedido deixou a avaliação honesta — e os números mais baixos.",
        "**Saber o limite dos dados é tão importante quanto bater a meta.** Testar as variáveis dentro do Standard Class (sozinhas e juntas) mostrou que ali não há sinal; isso transformou um \"modelo fraco\" num diagnóstico útil: o atraso previsível é causado pelos prazos prometidos, e o restante depende de dados que a empresa precisa começar a coletar.",
        "**Decisões de dados são decisões de negócio.** Excluir os itens cancelados e escolher o limiar pelo recall foram decisões tomadas pela pergunta de negócio (pedidos que seguem para entrega; não deixar passar atraso), não pela métrica mais bonita.",
        "**A EDA vale o tempo gasto.** A hipótese H1 refutada \"ao contrário\" virou o principal achado do projeto, e o corte do meio-dia virou uma recomendação aplicável sem modelo nenhum.",
        "**Trabalho em grupo:** a divisão por frentes (negócio, dados, qualidade, vieses, EDA, consolidação) e o repositório no GitHub com revisão por *pull request* permitiram que sete pessoas trabalhassem em paralelo; o maior desafio foi manter o relatório sincronizado entre o Google Docs e o repositório.",
        "**Contribuição para o parceiro:** a Bem Mais Hortifruti saiu da conversa com um diagnóstico de onde nascem seus atrasos (pedidos fora da rota e pedidos grandes que seguram o caminhão) e com a sugestão de medir, por pedido, o horário de saída e de entrega — o primeiro passo para prever atrasos na própria operação.",
    ])


def referencias(w):
    w.bullets([
        "BREIMAN, Leo. Random forests. **Machine Learning**, v. 45, n. 1, p. 5-32, 2001.",
        "CHAPMAN, Pete et al. **CRISP-DM 1.0: step-by-step data mining guide**. SPSS Inc., 2000.",
        "COMMIT & CHORA (Grupo 12). **Projeto Logística ML: previsão de risco de atraso na entrega** (código, notebooks e gerador deste relatório). Repositório GitHub, 2026. Disponível em: https://github.com/giwnltrema/projeto-logistica-ml. Acesso em: 28 nov. 2026.",
        "CONSTANTE, Fabian; SILVA, Fernando; PEREIRA, António. **DataCo Smart Supply Chain for Big Data Analysis**. Mendeley Data, v. 5, 2019. Disponível em: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis. Acesso em: 01 out. 2026.",
        "HUNTER, John D. Matplotlib: a 2D graphics environment. **Computing in Science & Engineering**, v. 9, n. 3, p. 90-95, 2007.",
        "KE, Guolin et al. LightGBM: a highly efficient gradient boosting decision tree. In: **Advances in Neural Information Processing Systems 30**, 2017. (base do HistGradientBoosting do scikit-learn)",
        "McKINNEY, Wes. Data structures for statistical computing in Python. In: **Proceedings of the 9th Python in Science Conference**, p. 56-61, 2010.",
        "MELO, D. G. de. **Modelagem não linear via B-splines sob a ótica da teoria dos prospectos**. 2026. Monografia (Especialização) – Universidade Federal de Minas Gerais, Belo Horizonte, 2026. Disponível em: https://repositorio.ufmg.br/server/api/core/bitstreams/17031dbd-84e7-4219-90cd-7d05bdb2ad7d/content. Acesso em: 28 nov. 2026.",
        "NEGRI, L. **A importância do valor da logística na satisfação do cliente no e-commerce**. 2026. Trabalho de Conclusão de Curso (Bacharelado em Administração) – Universidade de Caxias do Sul, Caxias do Sul, 2026. Disponível em: https://repositorio.ucs.br/server/api/core/bitstreams/171274fe-cb5a-4194-8091-d0811c583c05/content. Acesso em: 28 nov. 2026.",
        "NOGARE, Diego. **Projetos com CRISP-DM e Machine Learning Canvas**. 2024.",
        "PEDREGOSA, Fabian et al. Scikit-learn: machine learning in Python. **Journal of Machine Learning Research**, v. 12, p. 2825-2830, 2011.",
        "STUDER, Stefan et al. Towards CRISP-ML(Q): a machine learning process model with quality assurance methodology. **arXiv preprint** arXiv:2103.08112, 2021.",
        "WASKOM, Michael L. seaborn: statistical data visualization. **Journal of Open Source Software**, v. 6, n. 60, p. 3021, 2021.",
    ])
