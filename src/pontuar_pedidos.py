"""Pontua pedidos novos com o modelo de risco de atraso (implantação em lote).

Uso:
    python src/pontuar_pedidos.py pedidos.csv saida.csv

O CSV de entrada precisa ter as colunas do DataCo usadas pelo modelo (as mesmas de
`artefato["features"]`); a data do pedido pode vir em `order date (DateOrders)`, e as
colunas de hora/dia/mês são criadas a partir dela. A saída traz a probabilidade de atraso,
a classificação pelo limiar escolhido na validação e uma ação sugerida para a operação.
"""
import sys
from pathlib import Path

import joblib
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
MODELO = RAIZ / "models" / "modelo_risco_atraso.joblib"
COLUNA_DATA = "order date (DateOrders)"
COLUNA_PEDIDO = "Order Id"
FORMATO_DATA = "%m/%d/%Y %H:%M"
# Acima disso o pedido está na faixa "estrutural" (First/Second Class, Same Day à tarde), onde o alerta acerta ~9 em 10.
FAIXA_FORTE = 0.70


def carregar_modelo(caminho=MODELO):
    if not Path(caminho).exists():
        raise FileNotFoundError(f"Modelo não encontrado em {caminho}. Rode notebooks/03_modelagem_avaliacao.ipynb antes.")
    return joblib.load(caminho)


def preparar(pedidos, features):
    dados = pedidos.copy()
    if COLUNA_DATA in dados.columns:
        data = pd.to_datetime(dados[COLUNA_DATA], format=FORMATO_DATA)
        dados["Hora do pedido"] = data.dt.hour
        dados["Dia da semana"] = data.dt.dayofweek
        dados["Mes"] = data.dt.month
    faltando = [c for c in features if c not in dados.columns]
    if faltando:
        raise ValueError(f"Colunas obrigatórias ausentes: {faltando}")
    return dados[features]


def acao_sugerida(prob, limiar):
    if prob >= max(FAIXA_FORTE, limiar):
        return "Risco muito alto: rever modal/prazo antes de enviar e avisar o cliente"
    if prob >= limiar:
        return "Risco moderado: colocar na fila de acompanhamento da expedição"
    return "Fluxo normal"


def pontuar(pedidos, artefato):
    x = preparar(pedidos, artefato["features"])
    prob = artefato["pipeline"].predict_proba(x)[:, 1]
    limiar = artefato["limiar"]
    resultado = pedidos.assign(
        prob_atraso=prob.round(4),
        risco_atraso=(prob >= limiar).astype(int),
        acao_sugerida=[acao_sugerida(p, limiar) for p in prob],
    )
    if COLUNA_PEDIDO in resultado.columns:
        # a decisão é por pedido: vale a maior probabilidade entre os itens
        prob_pedido = resultado.groupby(COLUNA_PEDIDO)["prob_atraso"].transform("max")
        resultado = resultado.assign(prob_atraso_pedido=prob_pedido, risco_atraso_pedido=(prob_pedido >= limiar).astype(int))
    return resultado


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    entrada, saida = argv[1], argv[2]
    pedidos = pd.read_csv(entrada, encoding="latin-1")
    resultado = pontuar(pedidos, carregar_modelo())
    resultado.to_csv(saida, index=False)
    print(f"{len(resultado):,} pedidos pontuados; {resultado['risco_atraso'].mean():.1%} marcados como risco -> {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
