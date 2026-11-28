"""Validações complementares pedidas na revisão do modelo (rodar depois do notebook 03).

1. Contagens exatas da matriz de confusão do campeão no teste, por item e agregadas por pedido.
2. Teste temporal: treina com pedidos até 30/06/2017 e testa nos pedidos de 01/07/2017 em diante.
3. Standard Class com todas as variáveis juntas (não só uma por vez).

Uso: python src/validacoes_complementares.py   (gera reports/validacoes_complementares.csv)
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold, cross_val_predict

RAIZ = Path(__file__).resolve().parents[1]
SEED = 42
CORTE_TEMPORAL = pd.Timestamp("2017-07-01")
ALVO = "Late_delivery_risk"


def carregar_base():
    bruto = pd.read_csv(RAIZ / "data" / "DataCoSupplyChainDataset.csv", encoding="latin-1")
    base = bruto.loc[bruto["Delivery Status"] != "Shipping canceled"].copy()
    data = pd.to_datetime(base["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
    base["Hora do pedido"] = data.dt.hour
    base["Dia da semana"] = data.dt.dayofweek
    base["Mes"] = data.dt.month
    base["_data"] = data
    return bruto, base


def metricas(y, prev, prob):
    return {"recall": recall_score(y, prev), "precisao": precision_score(y, prev), "auc": roc_auc_score(y, prob)}


def main():
    artefato = joblib.load(RAIZ / "models" / "modelo_risco_atraso.joblib")
    feats, limiar, pipe = artefato["features"], artefato["limiar"], artefato["pipeline"]
    bruto, base = carregar_base()
    saida = {"itens_cancelados": int((bruto["Delivery Status"] == "Shipping canceled").sum()),
             "pedidos_cancelados": int(bruto.loc[bruto["Delivery Status"] == "Shipping canceled", "Order Id"].nunique())}

    # 1. mesma divisão do notebook 03
    _, idx_teste = next(GroupShuffleSplit(n_splits=1, test_size=0.30, random_state=SEED).split(base, base[ALVO], base["Order Id"]))
    teste = base.iloc[idx_teste].copy()
    teste["prob"] = pipe.predict_proba(teste[feats])[:, 1]
    teste["prev"] = (teste["prob"] >= limiar).astype(int)
    y = teste[ALVO]
    saida.update({"teste_itens": len(teste), "teste_atrasados": int(y.sum()), "teste_alertas": int(teste["prev"].sum()),
                  "teste_vp": int(((y == 1) & (teste["prev"] == 1)).sum()), "teste_fn": int(((y == 1) & (teste["prev"] == 0)).sum()),
                  "teste_fp": int(((y == 0) & (teste["prev"] == 1)).sum())})
    por_pedido = teste.groupby("Order Id").agg(y=(ALVO, "max"), prob=("prob", "max"))
    por_pedido["prev"] = (por_pedido["prob"] >= limiar).astype(int)
    for k, v in metricas(por_pedido["y"], por_pedido["prev"], por_pedido["prob"]).items():
        saida[f"pedido_{k}"] = v
    saida["teste_pedidos"] = len(por_pedido)

    # 2. teste temporal
    treino_t, teste_t = base[base["_data"] < CORTE_TEMPORAL], base[base["_data"] >= CORTE_TEMPORAL]
    pipe_t = clone(pipe).fit(treino_t[feats], treino_t[ALVO])
    prob_t = pipe_t.predict_proba(teste_t[feats])[:, 1]
    for k, v in metricas(teste_t[ALVO], (prob_t >= limiar).astype(int), prob_t).items():
        saida[f"temporal_{k}"] = v
    saida["temporal_itens_treino"], saida["temporal_itens_teste"] = len(treino_t), len(teste_t)

    # 3. Standard Class multivariado
    std = base[base["Shipping Mode"] == "Standard Class"]
    cols = ["Order Region", "Market", "Order Country", "Type", "Customer Segment", "Category Name", "Product Name",
            "Order Item Quantity", "Order Item Discount Rate", "Sales", "Hora do pedido", "Dia da semana", "Mes"]
    x = std[cols].copy()
    for c in cols:
        if not pd.api.types.is_numeric_dtype(x[c]):
            x[c] = x[c].astype("category")
    prob_s = cross_val_predict(HistGradientBoostingClassifier(categorical_features="from_dtype", random_state=SEED), x, std[ALVO],
                               groups=std["Order Id"], cv=StratifiedGroupKFold(5, shuffle=True, random_state=SEED),
                               method="predict_proba", n_jobs=-1)[:, 1]
    saida["standard_multivariado_auc"] = roc_auc_score(std[ALVO], prob_s)

    resultado = pd.Series(saida).round(4)
    resultado.to_csv(RAIZ / "reports" / "validacoes_complementares.csv", header=["valor"])
    print(resultado.to_string())


if __name__ == "__main__":
    main()
