"""API REST do modelo de risco de atraso (evolução do script em lote `pontuar_pedidos.py`).

Rodar com Docker (ver README):
    docker build -t risco-atraso .
    docker run --rm -p 127.0.0.1:8000:8000 risco-atraso
Documentação interativa em http://localhost:8000/docs.

Endpoints:
    GET  /saude   modelo carregado e limiar em uso
    POST /prever  pontua de 1 a MAX_PEDIDOS itens de pedido e devolve probabilidade, risco e ação
"""
import json
import os
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator

import pontuar_pedidos as pp

MAX_PEDIDOS = 1000
MODELO_PADRAO = Path(os.environ.get("MODELO", pp.MODELO))
MODAIS = Literal["Standard Class", "Second Class", "First Class", "Same Day"]


class Pedido(BaseModel):
    """Um item de pedido com as colunas do DataCo conhecidas no momento em que o pedido é liberado."""

    # strict: sem coerção ("1" ou true não viram número); textos sem espaços nas pontas; números finitos.
    # Colunas extras do DataCo são ignoradas, para aceitar a linha inteira da base.
    model_config = ConfigDict(populate_by_name=True, extra="ignore", strict=True, str_strip_whitespace=True, allow_inf_nan=False)

    order_id: int | None = Field(None, alias="Order Id", ge=0)
    data_pedido: str = Field(alias="order date (DateOrders)", description="mm/dd/aaaa hh:mm, como no DataCo")
    prazo_programado: int = Field(alias="Days for shipment (scheduled)", ge=0, le=30)
    modal: MODAIS = Field(alias="Shipping Mode")
    regiao: str = Field(alias="Order Region", min_length=1, max_length=80)
    mercado: str = Field(alias="Market", min_length=1, max_length=40)
    pagamento: str = Field(alias="Type", min_length=1, max_length=40)
    segmento: str = Field(alias="Customer Segment", min_length=1, max_length=40)
    departamento: str = Field(alias="Department Name", min_length=1, max_length=80)
    categoria: str = Field(alias="Category Name", min_length=1, max_length=80)
    quantidade: int = Field(alias="Order Item Quantity", ge=1, le=1000)
    desconto: float = Field(alias="Order Item Discount Rate", ge=0, le=1)
    valor: float = Field(alias="Sales", ge=0)

    @field_validator("data_pedido")
    @classmethod
    def data_no_formato_do_dataco(cls, valor):
        datetime.strptime(valor, pp.FORMATO_DATA)  # ValueError vira resposta 422
        return valor


class Lote(BaseModel):
    pedidos: list[Pedido] = Field(min_length=1, max_length=MAX_PEDIDOS)


AGREGADOS = ("order_id", "prob_atraso_pedido", "risco_atraso_pedido")


def _para_dataframe(pedidos):
    # sem Order Id em nenhum item, a coluna não existe e a pontuação não agrega por pedido
    return pd.DataFrame([p.model_dump(by_alias=True, exclude_none=True) for p in pedidos])


def _itens(resultado):
    colunas = ["prob_atraso", "risco_atraso", "acao_sugerida", "prob_atraso_pedido", "risco_atraso_pedido"]
    saida = resultado[[c for c in colunas if c in resultado.columns]]
    if "Order Id" in resultado.columns:
        saida = saida.assign(order_id=resultado["Order Id"].astype("Int64"))
    itens = json.loads(saida.to_json(orient="records"))  # converte tipos do numpy e NaN em JSON puro
    for item in itens:
        if item.get("order_id") is None:  # item sem Order Id num lote misto: não há pedido para agregar
            for chave in AGREGADOS:
                item.pop(chave, None)
    return itens


def criar_app(artefato=None):
    """Cria a API. `artefato` permite injetar um modelo nos testes; sem ele, carrega MODELO ao subir."""

    @asynccontextmanager
    async def ciclo_de_vida(app):
        if getattr(app.state, "artefato", None) is None:
            app.state.artefato = pp.carregar_modelo(MODELO_PADRAO)  # falha ao subir se o modelo não existir
        yield

    app = FastAPI(title="Risco de atraso na entrega — Grupo 12 Commit & Chora", version="1.0", lifespan=ciclo_de_vida)
    app.state.artefato = artefato

    @app.get("/saude")
    def saude(request: Request):
        art = request.app.state.artefato
        return {"status": "ok", "modelo": art.get("modelo"), "conjunto": art.get("conjunto"), "limiar": round(float(art["limiar"]), 4)}

    @app.post("/prever")
    def prever(lote: Lote, request: Request):
        art = request.app.state.artefato
        resultado = pp.pontuar(_para_dataframe(lote.pedidos), art)
        return {
            "itens": _itens(resultado),
            "resumo": {"itens": len(resultado), "itens_em_risco": int(resultado["risco_atraso"].sum()), "limiar": round(float(art["limiar"]), 4)},
        }

    return app


app = criar_app()
