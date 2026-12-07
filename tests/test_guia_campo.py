"""
tests/test_guia_campo.py — Guia de campo km a km (core/guia_campo.py).
Dados sintéticos: não depende das fixtures do trecho.
"""

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.guia_campo import MARCA, html_guia, montar_guia  # noqa: E402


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
    assert "http://" not in html.replace("http://www.w3.org", "") and "<script src" not in html and "<link" not in html
    js = html.split("const D = ", 1)[1].split(";\n", 1)[0]
    assert json.loads(js)["meta"]["trecho"] == "Itirapina–Pederneiras"   # NaN/NaT não vazam para o JSON
