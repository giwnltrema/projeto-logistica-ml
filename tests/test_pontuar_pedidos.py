import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pontuar_pedidos as pp  # noqa: E402

FEATURES = ["Shipping Mode", "Hora do pedido", "Dia da semana", "Mes"]


class ModeloFalso:
    """Devolve probabilidade 0,9 para Same Day e 0,1 para o resto."""

    def predict_proba(self, x):
        p = np.where(x["Shipping Mode"] == "Same Day", 0.9, 0.1)
        return np.column_stack([1 - p, p])


def pedidos():
    return pd.DataFrame({
        "Shipping Mode": ["Same Day", "Standard Class"],
        "order date (DateOrders)": ["1/31/2018 13:05", "1/29/2018 8:00"],
    })


def test_preparar_cria_colunas_de_data():
    x = pp.preparar(pedidos(), FEATURES)
    assert list(x.columns) == FEATURES
    assert x["Hora do pedido"].tolist() == [13, 8]
    assert x["Dia da semana"].tolist() == [2, 0]
    assert x["Mes"].tolist() == [1, 1]


def test_preparar_falha_quando_falta_coluna():
    with pytest.raises(ValueError, match="Colunas obrigatórias ausentes"):
        pp.preparar(pedidos().drop(columns="Shipping Mode"), FEATURES)


def test_pontuar_aplica_limiar_e_acao():
    artefato = {"pipeline": ModeloFalso(), "limiar": 0.4, "features": FEATURES}
    saida = pp.pontuar(pedidos(), artefato)
    assert saida["risco_atraso"].tolist() == [1, 0]
    assert saida["acao_sugerida"].iloc[0].startswith("Risco muito alto")
    assert saida["acao_sugerida"].iloc[1] == "Fluxo normal"
    assert "prob_atraso" in saida.columns


@pytest.mark.parametrize("prob,esperado", [(0.95, "Risco muito alto"), (0.79, "Risco muito alto"), (0.5, "Risco moderado"), (0.2, "Fluxo normal")])
def test_acao_sugerida_por_faixa(prob, esperado):
    assert pp.acao_sugerida(prob, 0.4).startswith(esperado)


def test_carregar_modelo_inexistente_explica_o_que_fazer(tmp_path):
    with pytest.raises(FileNotFoundError, match="03_modelagem_avaliacao"):
        pp.carregar_modelo(tmp_path / "nao_existe.joblib")


def test_pontuar_agrega_por_pedido_pela_maior_probabilidade():
    itens = pd.DataFrame({
        "Order Id": [7, 7, 8],
        "Shipping Mode": ["Same Day", "Standard Class", "Standard Class"],
        "order date (DateOrders)": ["1/31/2018 13:05", "1/31/2018 13:05", "1/29/2018 8:00"],
    })
    saida = pp.pontuar(itens, {"pipeline": ModeloFalso(), "limiar": 0.4, "features": FEATURES})
    assert saida["prob_atraso_pedido"].tolist() == [0.9, 0.9, 0.1]
    assert saida["risco_atraso_pedido"].tolist() == [1, 1, 0]
