"""Testes da API REST (src/api.py). Rodam no container: docker build --target teste ."""
import sys
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import api  # noqa: E402

FEATURES = ["Shipping Mode", "Hora do pedido", "Dia da semana", "Mes"]


class ModeloFalso:
    """Probabilidade 0,9 para Same Day e 0,1 para o resto."""

    def predict_proba(self, x):
        p = np.where(x["Shipping Mode"] == "Same Day", 0.9, 0.1)
        return np.column_stack([1 - p, p])


ARTEFATO = {"pipeline": ModeloFalso(), "limiar": 0.4, "features": FEATURES, "modelo": "falso", "conjunto": "teste"}


def pedido(**mudancas):
    base = {
        "Order Id": 1,
        "order date (DateOrders)": "1/31/2018 13:05",
        "Days for shipment (scheduled)": 0,
        "Shipping Mode": "Same Day",
        "Order Region": "Southeast Asia",
        "Market": "Pacific Asia",
        "Type": "DEBIT",
        "Customer Segment": "Consumer",
        "Department Name": "Fitness",
        "Category Name": "Cleats",
        "Order Item Quantity": 1,
        "Order Item Discount Rate": 0.04,
        "Sales": 327.75,
    }
    base.update(mudancas)
    return base


@pytest.fixture
def cliente():
    return TestClient(api.criar_app(ARTEFATO))


def test_saude_informa_modelo_e_limiar(cliente):
    r = cliente.get("/saude")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "modelo": "falso", "conjunto": "teste", "limiar": 0.4}


def test_prever_devolve_probabilidade_risco_e_acao(cliente):
    r = cliente.post("/prever", json={"pedidos": [pedido(), pedido(**{"Order Id": 2, "Shipping Mode": "Standard Class"})]})
    assert r.status_code == 200
    itens = r.json()["itens"]
    assert [i["risco_atraso"] for i in itens] == [1, 0]
    assert itens[0]["prob_atraso"] == pytest.approx(0.9)
    assert itens[0]["acao_sugerida"].startswith("Risco muito alto")
    assert itens[1]["acao_sugerida"] == "Fluxo normal"


def test_prever_agrega_pela_maior_probabilidade_do_pedido(cliente):
    corpo = {"pedidos": [pedido(**{"Order Id": 7}), pedido(**{"Order Id": 7, "Shipping Mode": "Standard Class"})]}
    itens = cliente.post("/prever", json=corpo).json()["itens"]
    assert [i["prob_atraso_pedido"] for i in itens] == pytest.approx([0.9, 0.9])
    assert [i["risco_atraso_pedido"] for i in itens] == [1, 1]


def test_prever_resume_alertas(cliente):
    r = cliente.post("/prever", json={"pedidos": [pedido(), pedido(**{"Shipping Mode": "First Class"})]})
    assert r.json()["resumo"] == {"itens": 2, "itens_em_risco": 1, "limiar": 0.4}


def test_prever_sem_order_id_omite_agregado_do_pedido(cliente):
    sem_id = pedido()
    del sem_id["Order Id"]
    itens = cliente.post("/prever", json={"pedidos": [sem_id]}).json()["itens"]
    assert "prob_atraso_pedido" not in itens[0] and "order_id" not in itens[0]
    assert itens[0]["risco_atraso"] == 1


def test_prever_lote_misto_agrega_so_quem_tem_id(cliente):
    sem_id = pedido(**{"Shipping Mode": "Standard Class"})
    del sem_id["Order Id"]
    itens = cliente.post("/prever", json={"pedidos": [pedido(**{"Order Id": 5}), sem_id]}).json()["itens"]
    assert itens[0]["order_id"] == 5 and itens[0]["prob_atraso_pedido"] == pytest.approx(0.9)
    assert "prob_atraso_pedido" not in itens[1] and "order_id" not in itens[1]


@pytest.mark.parametrize("campo,valor", [
    ("Shipping Mode", "Teletransporte"),
    ("order date (DateOrders)", "2018-01-31"),
    ("Order Item Quantity", 0),
    ("Order Item Quantity", True),
    ("Order Item Quantity", "1"),
    ("Order Item Discount Rate", 1.5),
    ("Sales", -1),
    ("Sales", "Infinity"),
    ("Category Name", "   "),
])
def test_prever_recusa_campo_invalido(cliente, campo, valor):
    r = cliente.post("/prever", json={"pedidos": [pedido(**{campo: valor})]})
    assert r.status_code == 422


def test_prever_recusa_campo_faltando(cliente):
    sem_modal = pedido()
    del sem_modal["Shipping Mode"]
    assert cliente.post("/prever", json={"pedidos": [sem_modal]}).status_code == 422


def test_prever_recusa_lista_vazia_e_lote_grande(cliente):
    assert cliente.post("/prever", json={"pedidos": []}).status_code == 422
    assert cliente.post("/prever", json={"pedidos": [pedido()] * (api.MAX_PEDIDOS + 1)}).status_code == 422
