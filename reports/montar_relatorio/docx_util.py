"""Funções para preencher o modelo oficial (.docx) do relatório final sem perder a formatação dele."""
import copy
import re

from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PENDENTE = "⚠"  # parágrafos que começam com esse sinal ficam marcados em amarelo para o grupo completar
CINZA = RGBColor(0x70, 0x80, 0x90)


def _novo_paragrafo_depois(ancora):
    novo = copy.deepcopy(ancora._p)
    for filho in list(novo):
        if filho.tag != qn("w:pPr"):
            novo.remove(filho)
    ppr = novo.find(qn("w:pPr"))
    if ppr is not None:
        novo.remove(ppr)
    ancora._p.addnext(novo)
    from docx.text.paragraph import Paragraph
    return Paragraph(novo, ancora._parent)


def escrever_markdown_simples(paragrafo, texto, tamanho=None):
    """Aceita **negrito**, *itálico* e `código` dentro do texto."""
    pendente = texto.startswith(PENDENTE)
    for pedaco in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)", texto):
        if not pedaco:
            continue
        if pedaco.startswith("**"):
            run = paragrafo.add_run(pedaco[2:-2])
            run.bold = True
        elif pedaco.startswith("*"):
            run = paragrafo.add_run(pedaco[1:-1])
            run.italic = True
        elif pedaco.startswith("`"):
            run = paragrafo.add_run(pedaco[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        else:
            run = paragrafo.add_run(pedaco)
        if tamanho:
            run.font.size = Pt(tamanho)
        if pendente:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return paragrafo


class Escritor:
    """Insere blocos em sequência logo depois de um parágrafo-âncora."""

    def __init__(self, documento, ancora):
        self.doc = documento
        self.cursor = ancora

    def _avancar(self, elemento_ou_paragrafo):
        self.cursor = elemento_ou_paragrafo

    def p(self, texto, recuo=False, espaco_depois=6):
        par = _novo_paragrafo_depois(self.cursor)
        escrever_markdown_simples(par, texto)
        par.paragraph_format.space_after = Pt(espaco_depois)
        if recuo:
            par.paragraph_format.left_indent = Inches(0.25)
        self._avancar(par)
        return par

    def bullets(self, itens):
        for item in itens:
            self.p("• " + item, recuo=True, espaco_depois=3)

    def legenda(self, texto):
        par = self.p("")
        run = par.add_run(texto)
        run.italic = True
        run.font.size = Pt(9)
        run.font.color.rgb = CINZA
        par.alignment = 1
        par.paragraph_format.space_after = Pt(10)
        return par

    def imagem(self, caminho, largura_pol=6.2, legenda=None):
        par = self.p("", espaco_depois=2)
        par.alignment = 1
        par.add_run().add_picture(str(caminho), width=Inches(largura_pol))
        par.paragraph_format.keep_with_next = True
        if legenda:
            self.legenda(legenda)

    def tabela_copiando(self, modelo_tbl, cabecalho, linhas, larguras=None, negrito_primeira_coluna=False):
        """Cria uma tabela com o visual da tabela-modelo do template (cabeçalho azul, linhas zebradas)."""
        novo = copy.deepcopy(modelo_tbl._tbl)
        from docx.table import Table
        tabela = Table(novo, self.cursor._parent)
        linha_cab, linha_a, linha_b = tabela.rows[0]._tr, tabela.rows[1]._tr, tabela.rows[2]._tr if len(tabela.rows) > 2 else tabela.rows[1]._tr
        for tr in list(novo.findall(qn("w:tr")))[1:]:
            novo.remove(tr)
        n = len(cabecalho)
        grid = novo.find(qn("w:tblGrid"))
        larguras = larguras or [int(9360 / n)] * n
        if any(not isinstance(w, int) or w < 100 for w in larguras):
            raise ValueError(f"larguras devem ser inteiros em twips (1 pol = 1440), recebido {larguras}")
        for g in list(grid):
            grid.remove(g)
        for w in larguras:
            col = grid.makeelement(qn("w:gridCol"), {qn("w:w"): str(w)})
            grid.append(col)
        _preencher_linha(linha_cab, cabecalho, larguras)
        for i, valores in enumerate(linhas):
            tr = copy.deepcopy(linha_a if i % 2 == 0 else linha_b)
            _preencher_linha(tr, valores, larguras, negrito_primeira=negrito_primeira_coluna)
            novo.append(tr)
        self.cursor._p.addnext(novo) if hasattr(self.cursor, "_p") else self.cursor.addnext(novo)
        # parágrafo vazio depois da tabela para servir de próxima âncora
        from docx.text.paragraph import Paragraph
        vazio = novo.makeelement(qn("w:p"), {})
        novo.addnext(vazio)
        self._avancar(Paragraph(vazio, self.cursor._parent))
        return tabela


def _preencher_linha(tr, valores, larguras, negrito_primeira=False):
    celulas = tr.findall(qn("w:tc"))
    modelo = celulas[0] if len(celulas) == 1 else celulas[1]
    primeira = celulas[0]
    for tc in celulas:
        tr.remove(tc)
    for j, (valor, largura) in enumerate(zip(valores, larguras)):
        tc = copy.deepcopy(primeira if j == 0 else modelo)
        tc.find(qn("w:tcPr")).find(qn("w:tcW")).set(qn("w:w"), str(largura))
        paragrafos = tc.findall(qn("w:p"))
        for extra in paragrafos[1:]:
            tc.remove(extra)
        p = paragrafos[0]
        runs = p.findall(qn("w:r"))
        rpr = copy.deepcopy(runs[0].find(qn("w:rPr"))) if runs and runs[0].find(qn("w:rPr")) is not None else None
        for r in runs:
            p.remove(r)
        r = p.makeelement(qn("w:r"), {})
        if rpr is not None:
            if j == 0 and negrito_primeira and rpr.find(qn("w:b")) is None:
                rpr.insert(0, rpr.makeelement(qn("w:b"), {}))
            if j > 0 and not negrito_primeira:
                pass
            r.append(rpr)
        t = r.makeelement(qn("w:t"), {qn("xml:space"): "preserve"})
        t.text = str(valor)
        r.append(t)
        p.append(r)
        tr.append(tc)


def remover(elemento):
    el = elemento._p if hasattr(elemento, "_p") else (elemento._tbl if hasattr(elemento, "_tbl") else elemento)
    el.getparent().remove(el)
