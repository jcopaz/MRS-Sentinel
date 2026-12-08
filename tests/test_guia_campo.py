"""
tests/test_guia_campo.py — Guia de campo km a km (core/guia_campo.py).
Dados sintéticos: não depende das fixtures do trecho.
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.guia_campo import (  # noqa: E402
    ABA_SAP, COLUNAS_SAP, COLUNAS_SENTINEL, FORMATO, GEOMETRIA, MARCA, PRIORIDADES, arquivos_web,
    catalogo_anomalias, html_guia, limites_geometria, montar_guia,
)


def _dados():
    dorm = pd.DataFrame({
        "equipamento_siv": ["78/285000-285123tg", "78/285123-287123tg"], "linha": ["LP", "LP"],
        "km_inicio": [285.0, 285.123], "km_fim": [285.123, 287.123], "geometria_txt": ["Tangente", "Tangente"],
        "raio": [None, None], "taxa_pct": [44.0, 29.0], "qtd_inservivel": [89, 992], "malhas_criticas": [11, 61]})
    defe = pd.DataFrame({
        "id": [1, 2, 3], "status": ["Ativo", "Ativo", "Baixado"], "km": [285.093, 285.5, 285.6],
        "nome_defeito": ["EMPENO", "JUNTA </script><b>x", "TRILHO"], "grupo": ["NIVELAMENTO", "JUNTA", "TRILHO"],
        "classe_via": ["Classe 2.3", None, None], "vel_max_classe_kmh": [30.0, None, None],
        "dias_ativo": [10, 20, 30], "origem": ["VIA", "DEFEITO", "DEFEITO"], "latitude": [-22.1, None, None],
        "longitude": [-48.5, None, None], "linha": [None, None, None]})
    insp = pd.DataFrame({
        "msg_n": [5, 6], "km": [285.1, None], "km_fonte": ["estimado", "sem km"], "gravidade": ["crítico", None],
        "tema": ["lastro", "pátio"], "descricao": ["Bolsão", "Sem km"], "sb": ["ZWM-ZWY", "ZWM-ZWY"]})
    return {"dormentes": dorm, "defeitos": defe, "inspecao": insp, "rel": pd.DataFrame(), "midias": pd.DataFrame()}


def _refs():
    plano = pd.DataFrame({
        "equipamento_siv": ["78/285123-287123tg"], "linha": ["LP"], "tipo": ["tangente"], "km_inicio": [285.123],
        "km_fim": [287.123], "raio": [None], "sb": ["ZWM-ZWY"], "taxa_mz": [0.29], "dorm_travamento": [108.0]})
    pontos = pd.DataFrame({"ponto": ["T1", "Top T6"], "tipo": ["tangente", "top10_tangente"],
                           "km_inicio": [282.366, 285.123], "km_fim": [287.123, 287.123], "secao": ["ZWM-ZWY"] * 2})
    return {"plano": plano, "pontos": pontos, "estacoes": pd.DataFrame(), "sb_faixas": pd.DataFrame(),
            "repositorios": pd.DataFrame()}


def test_montar_guia_conteudo():
    vag = pd.DataFrame({"id": [1], "coberto": [False]})
    g = montar_guia(_dados(), _refs(), None, vag, "2026-10-26", "9.9.9")
    assert g["meta"]["base"] == "26/10/2026" and g["meta"]["versao"] == "9.9.9"
    assert len(g["def"]) == 2                       # só os ativos
    assert g["def"][0][0] == 285.093 and g["def"][0][9] == 1 and g["def"][1][9] == 0   # Vagão sem restrição
    assert [e["top"] for e in g["eq"]] == [None, "T1"]
    assert g["top"][0]["r"] == "T1" and g["top"][0]["trav"] == 108
    assert [p["p"] for p in g["pontos"]] == ["T1"]  # "Top T6" não é ponto C/T
    assert g["insp"][0]["nivel"] == 3 and g["insp"][0]["est"] is True and g["insp"][1]["km"] is None
    assert len(g["sb"]) > 0 and g["restr"] == [] and g["perfil"] == []


def test_html_guia_autocontido():
    g = montar_guia(_dados(), _refs(), None, None, "2026-10-26")
    html = html_guia(g).decode("utf-8")
    assert MARCA not in html and "const D = {" in html
    assert "</script><b>x" not in html              # texto do banco não fecha o <script>
    # sem rede: nenhum script/estilo de fora (schemas.openxmlformats.org é só o nome do formato do .xlsx)
    assert "http://" not in html.replace("http://schemas.openxmlformats.org/", "")
    assert "<script src" not in html and "<link" not in html and "@import" not in html
    js = html.split("const D = ", 1)[1].split(";\n", 1)[0]
    assert json.loads(js)["meta"]["trecho"] == "Itirapina–Pederneiras"   # NaN/NaT não vazam para o JSON


# ---------------------------------------------------------------- aba "Lançar"

MODELO_SAP = ["ID", "COORDENAÇÃO", "EQUIPE", "TIPO DE NOTA", "TIPO DE ATIVIDADE", "INTEGRANTES", "MATRÍCULA",
              "DATA DE ABERTURA", "PÁTIO", "ATIVO", "ATIVO SAP", "GRUPO ATIVO", "KM INÍCIO", "KM FIM", "DESCRIÇÃO",
              "QUANTIDADE DA ANOMALIA", "ANOMALIA", "CÓD ANOMALIA", "TITULO", "DESCRIÇÃO SAP", "PRIORIDADE"]


def _pares():
    return pd.DataFrame({
        "code_codificacao": ["DM01", "dm01", "DM02", "FX04", "GE01", "GE02", "EN25", "SN11", "V999", "36", "SU01"],
        "defeito_legivel": ["Dormente de madeira inservível", "Dorm. inserv. (grafia rara)", "Dormente junta/solda",
                            "Falta de grampo", "Bitola aberta (larga)", "Bitola aberta (métrica)", "DEFEITO VISUAL",
                            "BONDEAMENTO", "V999Outros", "36MÁQUINA", "Falta recolher sucata"],
        "n": [2267, 3, 1216, 412, 186, 27, 1, 4, 16, 1, 8]})


def test_catalogo_anomalias_so_via():
    cat = catalogo_anomalias(_pares())
    cod = [c["c"] for c in cat]
    assert cod[:3] == ["DM01", "DM02", "FX04"]                       # mais usados primeiro
    assert not {"EN25", "SN11", "V999", "36", "GE02"} & set(cod)     # fora: não é de via / bitola métrica
    assert cod.count("DM01") == 1 and cat[0]["d"] == "Dormente de madeira inservível" and cat[0]["n"] == 2267
    fam = {c["c"]: c["f"] for c in cat}
    assert fam["FX04"] == "Fixação" and fam["SU01"] == "Sucata" and fam["GE01"] == "Geometria"
    assert {g[3] for g in GEOMETRIA if g[3] in ("GE03", "GE15")} <= set(cod)   # códigos da geometria entram pelo glossário
    # lista oficial do SAP completa o que ainda não apareceu em nota, depois dos usados
    assert {"TR06", "LA06", "DC01"} <= set(cod) and cod.index("TR06") > cod.index("SU01")
    assert not {"SN93", "IN01", "SI01", "V998"} & set(cod)              # da planilha, mas não são de via


def test_catalogo_reserva_glossario():
    for vazio in (None, pd.DataFrame()):
        cat = catalogo_anomalias(vazio)
        assert len(cat) > 100 and all(c["n"] == 0 for c in cat) and any(c["c"] == "DM01" for c in cat)


def test_limites_geometria_por_classe():
    lim = pd.DataFrame({
        "bitola": ["Larga"] * 4 + ["Métrica"], "classe": ["C.2-3", "C.1", "C.2-3", "C.1", "C.1"],
        "vel_min_kmh": [35, 0, 35, 0, 0], "vel_max_kmh": [40, 15, 40, 15, 15],
        "parametro": ["bitola_aberta_estatica", "bitola_aberta_estatica", "bitola_fechada", "alinhamento_transicao",
                      "torcao_10m"],
        "limite_mm": [32.0, 35.0, -13.0, 40.0, 99.0]})
    g = limites_geometria(lim)
    assert [c["c"] for c in g["classes"]] == ["C.1", "C.2-3"]         # da mais lenta à mais rápida
    assert g["par"]["bitola_aberta_estatica"] == {"C.2-3": 32.0, "C.1": 35.0}
    assert g["par"]["bitola_fechada"] == {"C.2-3": 13.0}              # limite em módulo
    assert "alinhamento_transicao" not in g["par"] and "torcao_10m" not in g["par"]   # não usado / outra bitola
    assert limites_geometria(None) == {"classes": [], "par": {}}


def test_layout_excel_e_payload_lancar():
    assert [c for c, _ in COLUNAS_SAP] == MODELO_SAP and ABA_SAP == "Carga de Dados Padrão SAP"
    sap = dict(COLUNAS_SAP)
    assert sap["ATIVO SAP"] is None and sap["ATIVO"] is None          # ficam vazios por enquanto
    assert sap["CÓD ANOMALIA"] == "codigo" and sap["TITULO"] == "titulo" and sap["DESCRIÇÃO SAP"] == "descricao_sap"
    campos = {f for _, f in COLUNAS_SENTINEL}
    assert {"id", "km", "linha", "sb", "siv", "codigo", "prioridade", "lat", "lon", "fotos", "medida_mm"} <= campos
    la = montar_guia(_dados(), _refs(), None, None, "2026-10-26", catalogo=_pares())["lancar"]
    assert la["prioridades"] == list(PRIORIDADES) == ["1-Muito alta", "2-Alta", "3-Média", "4-Baixa"]
    assert la["xlsx"]["sap"][0] == "Carga de Dados Padrão SAP" and len(la["xlsx"]["sap"][1]) == 21
    assert la["fixos"]["tipo_nota"] == "CT" and la["fixos"]["tipo_atividade"] == "YRD" and la["fixos"]["grupo_ativo"] == "OUTROS"
    assert {g["cod"] for g in la["geo"]} == {"GE01", "GE11", "GE15", "GE08", "GE05", "GE06", "GE09", "GE03"}
    assert la["regra"] == {"classe": "2-Alta", "c1": "1-Muito alta"} and la["nominal"] == 1600
    assert la["origem"] == "notas"
    assert montar_guia(_dados(), _refs(), None, None, "2026-10-26")["lancar"]["origem"] == "glossario"   # consulta falhou
    html = html_guia(montar_guia(_dados(), _refs(), None, None, "2026-10-26", catalogo=_pares())).decode("utf-8")
    campos_js = set()
    for _, f in list(COLUNAS_SAP) + list(COLUNAS_SENTINEL):
        if f:
            campos_js.add(f)
    bloco = html.split("function linhaExcel", 1)[1].split("function gerarExcel", 1)[0]
    faltam = [f for f in campos_js if f + ":" not in bloco]
    assert not faltam, faltam                                          # todo campo do layout existe no HTML
    assert "function lerCoordenadas" in html and 'id: "l-coord"' in html   # GPS não abre em arquivo local: colar coordenadas
    assert 'const CHAVE = "sentinel.itp.coleta"' in html               # chave fixa: Guia novo não apaga lançamentos


# ---------------------------------------------------------------- versão https
def test_pagina_web_sem_dados_e_le_o_arquivo_do_guia():
    import re
    arqs = arquivos_web()
    pag = arqs["index.html"].decode("utf-8")
    # pública: só o programa — nada da empresa nem do trecho
    for termo in ("MRS", "Sentinel", "Itirapina", "Pederneiras"):
        assert termo not in pag and termo not in arqs["README.md"].decode("utf-8")
    assert MARCA not in pag and "const D = window.__DADOS__;" in pag
    assert '<script type="text/plain" id="prog">' in pag and pag.count("<script>") == 1   # só o carregador roda sozinho
    assert "__FORMATO__" not in pag and f"FORMATO = {FORMATO}," in pag
    assert "<script src" not in pag and "@import" not in pag
    assert json.loads(arqs["manifest.webmanifest"])["start_url"] == "./"
    assert arqs["icone-192.png"][1:4] == b"PNG" and "icone-512.png" in arqs["sw.js"].decode("utf-8")
    # o carregador acha os dados no arquivo baixado do Sentinel com esta mesma expressão
    html = html_guia(montar_guia(_dados(), _refs(), None, None, "2026-10-26")).decode("utf-8")
    assert r"/^const D = (\{.*\});\s*$/m" in pag
    m = re.search(r"^const D = (\{.*\});\s*$", html, re.M)
    meta = json.loads(m.group(1))["meta"]
    assert meta["formato"] == FORMATO and meta["web"].startswith("https://") and meta["app"]


# ---------------------------------------------------------------- volta para o Sentinel
def _linha_coleta(**troca):
    from core.parser_coleta import COLUNAS
    base = dict.fromkeys(COLUNAS)
    base.update(id_lancamento="LABC1", data_hora="07/12/2026 16:23", responsavel="Marcos", matricula=99006426,
                km=210.5, km_fim=210.5, linha="LP", codigo_anomalia="GE01", anomalia="Bitola aberta (larga)",
                prioridade="1-Muito alta", quantidade=1, medida_mm=40.5, limite_mm=32, exportado_em="07/12/2026 16:30")
    base.update(troca)
    return base


def test_ler_coleta_xlsx_e_csv():
    import io
    from core.guia_campo import ABA_SENTINEL
    from core.parser_coleta import COLUNAS, ler_coleta
    linhas = pd.DataFrame([_linha_coleta(), _linha_coleta(id_lancamento="LABC2", km=None),      # sem km: fora
                           _linha_coleta(texto="de novo")])                                    # repetido: fica o último
    x = io.BytesIO()
    with pd.ExcelWriter(x) as w:
        linhas.to_excel(w, sheet_name="Planilha1", index=False)
        linhas.to_excel(w, sheet_name=ABA_SENTINEL, index=False)
    df, avisos = ler_coleta(io.BytesIO(x.getvalue()), "Coleta_ITP.xlsx")
    assert list(df.columns) == COLUNAS and len(df) == 1 and len(avisos) == 1
    r = df.iloc[0]
    assert r["texto"] == "de novo" and r["matricula"] == "99006426" and r["km"] == 210.5 and r["medida_mm"] == 40.5
    assert r["data_hora"] == pd.Timestamp("2026-12-07 16:23") and pd.isna(r["fotos"])
    # .csv do celular que não compartilha .xlsx: mesmo resultado
    c = linhas.to_csv(sep=";", index=False).encode("utf-8-sig")
    dc, _ = ler_coleta(io.BytesIO(c), "Coleta_ITP_Sentinel.csv")
    assert dc.iloc[0]["km"] == 210.5 and dc.iloc[0]["matricula"] == "99006426" and len(dc) == 1
    # quem abriu e salvou no Excel: a data vira data de verdade e continua valendo
    z = io.BytesIO()
    pd.DataFrame([_linha_coleta(data_hora=pd.Timestamp("2026-12-07 16:23"))]).to_excel(z, sheet_name=ABA_SENTINEL, index=False)
    dz, _ = ler_coleta(io.BytesIO(z.getvalue()), "editado.xlsx")
    assert len(dz) == 1 and dz.iloc[0]["data_hora"] == pd.Timestamp("2026-12-07 16:23")
    # arquivo que não é do Guia: aviso, nada gravável
    y = io.BytesIO()
    linhas.to_excel(y, sheet_name="Outra", index=False)
    vazio, av = ler_coleta(io.BytesIO(y.getvalue()), "x.xlsx")
    assert vazio.empty and "Sentinel" in av[0]

