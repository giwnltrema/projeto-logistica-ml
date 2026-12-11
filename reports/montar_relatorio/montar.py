"""Monta o Relatório Final (.docx) em cima do modelo oficial da disciplina.

Uso: python reports/montar_relatorio/montar.py <modelo.docx> <saida.docx>
Precisa ter rodado antes notebooks/01b_figuras_eda.ipynb e notebooks/03_modelagem_avaliacao.ipynb.
"""
import sys
from pathlib import Path

import docx
import pandas as pd
from docx.oxml.ns import qn

import conteudo_etapas_1_3 as e13
import conteudo_etapas_4_6 as e46
from docx_util import Escritor, remover

RAIZ = Path(__file__).resolve().parents[2]
FIG = RAIZ / "reports" / "figures"
REP = RAIZ / "reports"

CAPA = {
    "Nome do Grupo / Projeto:": "Grupo 12 — Commit & Chora — Previsão de Risco de Atraso na Entrega (Logística)",
    "Integrantes da Equipe:": "Rai Moura (RA 2403212), Thiago Omena (RA 2404363), Jonatas Nascimento (RA 2402797), Renata Souza (RA 2402950), "
                              "Gabriela Choppick (RA 2301158), Gabriel Duarte (RA 2402821), Leonardo Gonçalves (RA 2402839)",
    "Data de Entrega Final:": "28/11/2026",
}


def preencher_capa(doc):
    for linha in doc.tables[0].rows:
        rotulo = linha.cells[0].text.strip()
        if rotulo in CAPA:
            par = linha.cells[1].paragraphs[0]
            runs = par.runs
            runs[0].text = CAPA[rotulo]
            for r in runs[1:]:
                r.text = ""
            if "⚠" in CAPA[rotulo]:
                from docx.enum.text import WD_COLOR_INDEX
                runs[0].font.highlight_color = WD_COLOR_INDEX.YELLOW


def remover_caixas_de_instrucao(doc):
    """Tira as caixas de orientação/guia (texto cinza do modelo), como pede o próprio modelo."""
    for tabela in list(doc.tables):
        texto = tabela._tbl.xpath("string(.)")
        if "ORIENTAÇÕES GERAIS" in texto or "Guia de Preenchimento" in texto:
            remover(tabela)


def paragrafos_por_titulo(doc):
    return {p.text.strip(): p for p in doc.paragraphs if p.style.name.startswith("Heading")}


def limpar_ate_proximo_titulo(titulo_par):
    """Remove o texto de instrução (e tabelas de exemplo) entre um título e o próximo título."""
    el = titulo_par._p.getnext()
    tabelas_exemplo = []
    while el is not None:
        estilo = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if el.tag == qn("w:p") and estilo is not None and estilo.get(qn("w:val")).startswith("Heading"):
            break
        if el.tag == qn("w:sectPr"):
            break
        proximo = el.getnext()
        if el.tag == qn("w:tbl"):
            tabelas_exemplo.append(el)
        el.getparent().remove(el)
        el = proximo
    return tabelas_exemplo


def main(modelo, saida):
    doc = docx.Document(modelo)
    preencher_capa(doc)
    remover_caixas_de_instrucao(doc)

    titulos = paragrafos_por_titulo(doc)
    sumario = titulos["SUMÁRIO DO RELATÓRIO"]
    nota = sumario._p.getnext()  # "(O sumário abaixo será atualizado...)" — instrução, sai
    nota.getparent().remove(nota)

    from docx.table import Table
    tabelas_modelo = {}
    for titulo, par in titulos.items():
        if titulo[:3] in {"2.2", "5.1"}:
            exemplo = limpar_ate_proximo_titulo(par)
            tabelas_modelo[titulo[:3]] = Table(exemplo[0], par._parent)
        elif titulo[:2] in {"1.", "2.", "3.", "4.", "5.", "6."} or titulo.startswith("REFERÊNCIAS"):
            limpar_ate_proximo_titulo(par)

    res = e46.carregar_resultados(REP)
    criterio = res["criterio"]
    secoes = {
        "1.1": lambda w: e13.secao_1_1(w),
        "1.2": lambda w: e13.secao_1_2(w),
        "1.3": lambda w: e13.secao_1_3(w),
        "1.4": lambda w: e13.secao_1_4(w, criterio["recall"], criterio["precisao"], criterio["auc"], res["taxa_base"]),
        "1.5": lambda w: e13.secao_1_5(w),
        "2.1": lambda w: e13.secao_2_1(w),
        "2.2": lambda w: e13.secao_2_2(w, tabelas_modelo["2.2"]),
        "2.3": lambda w: e13.secao_2_3(w, FIG),
        "2.4": lambda w: e13.secao_2_4(w, FIG),
        "3.1": lambda w: e13.secao_3_1(w),
        "3.2": lambda w: e13.secao_3_2(w),
        "3.3": lambda w: e13.secao_3_3(w),
        "3.4": lambda w: e46.secao_3_4(w, res),
        "4.1": lambda w: e46.secao_4_1(w, res),
        "4.2": lambda w: e46.secao_4_2(w, res, tabelas_modelo["5.1"]),
        "4.3": lambda w: e46.secao_4_3(w, res, FIG, tabelas_modelo["5.1"]),
        "5.1": lambda w: e46.secao_5_1(w, res, FIG, tabelas_modelo["5.1"]),
        "5.2": lambda w: e46.secao_5_2(w, res, FIG),
        "5.3": lambda w: e46.secao_5_3(w, res, tabelas_modelo["5.1"]),
        "6.1": lambda w: e46.secao_6_1(w, res),
        "6.2": lambda w: e46.secao_6_2(w, FIG, tabelas_modelo["5.1"]),
        "6.3": lambda w: e46.secao_6_3(w, res),
        "6.4": lambda w: e46.secao_6_4(w, res, tabelas_modelo["5.1"]),
        "6.5": lambda w: e46.secao_6_5(w, res),
        "REF": lambda w: e46.referencias(w),
    }
    for titulo, par in titulos.items():
        chave = "REF" if titulo.startswith("REFERÊNCIAS") else titulo[:3]
        if chave in secoes:
            secoes[chave](Escritor(doc, par))

    # pede ao Word para atualizar o sumário ao abrir
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        upd = settings.makeelement(qn("w:updateFields"), {qn("w:val"): "true"})
        depois = ["hdrShapeDefaults", "footnotePr", "endnotePr", "compat", "docVars", "rsids", "mathPr",
                  "attachedSchema", "themeFontLang", "clrSchemeMapping", "doNotIncludeSubdocsInStats",
                  "doNotAutoCompressPictures", "forceUpgrade", "captions", "readModeInkLockDown", "smartTagType",
                  "schemaLibrary", "shapeDefaults", "doNotEmbedSmartTags", "decimalSymbol", "listSeparator"]
        alvo = next((el for el in settings if el.tag.split("}")[1] in depois), None)
        alvo.addprevious(upd) if alvo is not None else settings.append(upd)
    doc.save(saida)
    print("salvo:", saida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
