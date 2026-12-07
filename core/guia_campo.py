# =============================================================================
# core/guia_campo.py — Guia de campo km a km (HTML autocontido, abre offline)
#
# Junta o que as visões 🛤️ Trecho e 📷 Inspeção mostram num arquivo só, para o
# técnico usar no celular durante as marcações: por km — SB, pátio,
# velocidade, restrições (via × ANTT), dormentes por equipamento, defeitos
# ativos e inspeções de campo; e os pontos principais (Top 10 curvas, Top 10
# tangentes, restrições ANTT e de via, pontos críticos C/T).
#
# Funções puras (sem Streamlit/banco):
#   montar_guia(dados, refs, ...) -> dict (vai como JSON dentro do HTML)
#   html_guia(payload) -> bytes   (core/guia_campo_modelo.html + dados embutidos)
# Sem biblioteca externa no HTML: funciona sem internet.
# =============================================================================

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from core.analise_trecho import TRECHO_KM, faixas_sb, perfil_trecho, restricoes_trecho, sb_pelo_km
from core.eventos_restricao import motivo_legivel
from core.parser_inspecao import montar_link, nivel_gravidade
from core.plano_itirapina import top_n

MODELO = Path(__file__).resolve().with_name("guia_campo_modelo.html")
MARCA = "/*__DADOS__*/null"


def _v(x, casas: int | None = None):
    """Valor pronto para JSON: NaN/NaT/'' → None; float arredondado."""
    if x is None or (not isinstance(x, (list, dict)) and pd.isna(x)):
        return None
    if isinstance(x, str):
        return x.strip() or None
    if isinstance(x, (pd.Timestamp, datetime)):
        return x.strftime("%d/%m/%Y %H:%M")
    if hasattr(x, "item"):
        x = x.item()
    if isinstance(x, float):
        return round(x, casas if casas is not None else 3)
    return x


def _tem(df) -> bool:
    return df is not None and len(df) > 0


def _equipamentos(dorm, q, top) -> list:
    if not _tem(dorm):
        return []
    rot = {}
    if _tem(top):
        rot = {(r.equipamento_siv, r.linha): ("C" if r.tipo == "curva" else "T") + str(int(r.rank_calc))
               for r in top.itertuples()}
    extra = {}
    if _tem(q):
        for r in q.drop_duplicates(["equipamento_siv", "linha"]).itertuples():
            extra[(r.equipamento_siv, r.linha)] = (r.dorm_travamento, r.pct_exec, r.ponto_critico, r.raio)
    out = []
    for r in dorm.sort_values("km_inicio").itertuples():
        ch = (r.equipamento_siv, r.linha)
        trav, ex, pc, raio_plano = extra.get(ch, (None, None, None, None))
        raio = getattr(r, "raio", None)
        raio = raio if pd.notna(raio) else raio_plano      # a Rev 1 não traz o raio; o plano traz
        out.append({"e": _v(r.equipamento_siv), "l": _v(r.linha), "a": _v(r.km_inicio), "b": _v(r.km_fim),
                    "geo": _v(getattr(r, "geometria_txt", None)), "raio": _v(raio, 0),
                    "taxa": _v(getattr(r, "taxa_pct", None), 1), "ins": _v(getattr(r, "qtd_inservivel", None), 0),
                    "m3": _v(getattr(r, "malhas_criticas", None), 0), "trav": _v(trav, 0), "exec": _v(ex, 0),
                    "pc": _v(pc), "top": rot.get(ch)})
    return out


def _top(top, q) -> list:
    if not _tem(top):
        return []
    ex = {}
    if _tem(q):
        ex = {(r.equipamento_siv, r.linha): (r.taxa_pct, r.pct_exec)
              for r in q.drop_duplicates(["equipamento_siv", "linha"]).itertuples()}
    out = []
    for r in top.itertuples():
        taxa, pct = ex.get((r.equipamento_siv, r.linha), (r.taxa_mz * 100 if pd.notna(r.taxa_mz) else None, None))
        out.append({"r": ("C" if r.tipo == "curva" else "T") + str(int(r.rank_calc)), "tipo": r.tipo,
                    "e": _v(r.equipamento_siv), "a": _v(r.km_inicio), "b": _v(r.km_fim), "raio": _v(r.raio, 0),
                    "sb": _v(r.sb), "trav": _v(r.dorm_travamento, 0), "taxa": _v(taxa, 1), "exec": _v(pct, 0)})
    return out


def _defeitos(defe, sem_restricao: set) -> list:
    """[km, defeito, grupo, classe, vel máx da classe, dias ativo, origem, lat, lon, vagão sem restrição, linha]"""
    if not _tem(defe):
        return []
    d = defe[defe["status"].fillna("Ativo") == "Ativo"] if "status" in defe.columns else defe
    d = d[d["km"].notna()].sort_values("km")
    g = lambda r, c, casas=None: _v(getattr(r, c, None), casas)   # noqa: E731
    return [[g(r, "km"), g(r, "nome_defeito"), g(r, "grupo"), g(r, "classe_via"), g(r, "vel_max_classe_kmh", 0),
             g(r, "dias_ativo", 0), g(r, "origem"), g(r, "latitude", 6), g(r, "longitude", 6),
             1 if getattr(r, "id", None) in sem_restricao else 0, g(r, "linha")] for r in d.itertuples()]


def _inspecoes(insp, midias, repos) -> list:
    if not _tem(insp):
        return []
    base_url = None
    if _tem(repos):
        ativo = repos[repos["ativo"].fillna(True)] if "ativo" in repos.columns else repos
        base_url = ativo.iloc[0]["base_url"] if len(ativo) else None
    por_msg = {}
    if _tem(midias):
        for m in midias.itertuples():
            por_msg.setdefault(m.msg_n, []).append({
                "n": _v(m.arquivo), "t": _v(m.tipo),
                "u": montar_link(base_url, getattr(m, "caminho_relativo", None), getattr(m, "url", None))})
    out = []
    for r in insp.sort_values("km", na_position="last").itertuples():
        taxa = getattr(r, "taxa_inserv_equip", None)
        out.append({"km": _v(r.km), "est": str(getattr(r, "km_fonte", "") or "").startswith("estim"),
                    "nivel": nivel_gravidade(getattr(r, "gravidade", None)), "grav": _v(getattr(r, "gravidade", None)),
                    "tema": _v(r.tema), "desc": _v(r.descricao), "acao": _v(getattr(r, "acao_sugerida", None)),
                    "local": _v(getattr(r, "local", None)), "pc": _v(getattr(r, "ponto_critico", None)),
                    "top": _v(getattr(r, "top10", None)), "linha": _v(getattr(r, "linha", None)),
                    "sb": _v(getattr(r, "sb", None)),
                    "data": _v(pd.to_datetime(getattr(r, "data_hora", None), errors="coerce")),
                    "e": _v(getattr(r, "equipamento_siv", None)),
                    "taxa": _v(taxa * 100, 0) if pd.notna(taxa) else None,
                    "midias": por_msg.get(r.msg_n, [])})
    return out


def montar_guia(dados: dict, refs: dict, q: pd.DataFrame | None = None, vagao: pd.DataFrame | None = None,
                data_base=None, versao: str = "") -> dict:
    """
    `q` = quadro por equipamento (plano × base × execução); `vagao` = defeitos do
    Vagão que pedem < 35 km/h com a coluna `coberto` (navegacao._vagao).
    """
    rel = dados.get("rel")
    tem_rel = _tem(rel)
    fx = dados.get("sb_faixas") if _tem(dados.get("sb_faixas")) else refs.get("sb_faixas")
    rA = restricoes_trecho(rel) if tem_rel else pd.DataFrame()
    perfil = perfil_trecho(rel) if tem_rel else pd.DataFrame()
    plano = refs.get("plano")
    top = top_n(plano, 10) if _tem(plano) else None
    sem = set(vagao.loc[~vagao["coberto"], "id"]) if _tem(vagao) and "id" in vagao.columns else set()
    pontos = refs.get("pontos")
    pts = pontos[pontos["ponto"].astype(str).str.match(r"^[CT]\d+$")] if _tem(pontos) else None
    est = refs.get("estacoes")
    return {
        "meta": {"trecho": "Itirapina–Pederneiras", "km": list(TRECHO_KM), "versao": versao,
                 "base": pd.to_datetime(data_base).strftime("%d/%m/%Y") if data_base is not None else None,
                 "gerado": datetime.now().strftime("%d/%m/%Y %H:%M")},
        "sb": [{"sb": r.sb, "a": _v(r.km_ini), "b": _v(r.km_fim)} for r in faixas_sb(None, fx).itertuples()],
        "pat": [{"c": _v(r.codigo), "n": _v(r.nome), "a": _v(r.km_inicio), "b": _v(r.km_fim)}
                for r in est.sort_values("km_inicio").itertuples()] if _tem(est) else [],
        "perfil": [[_v(r.km_de), _v(r.km_ate), _v(r.vma, 0), _v(r.v_prat, 0)] for r in perfil.itertuples()],
        "restr": [{"a": _v(r.a), "b": _v(r.b), "linha": _v(r.linha), "vel": _v(r.vel, 0),
                   "motivo": motivo_legivel(r.motivo), "cod": _v(r.motivo), "grupo": _v(r.grupo),
                   "sb": sb_pelo_km(r.a, fx)} for r in rA.sort_values("a").itertuples()] if len(rA) else [],
        "eq": _equipamentos(dados.get("dormentes"), q, top),
        "top": _top(top, q),
        "pontos": [{"p": r.ponto, "tipo": _v(r.tipo), "a": _v(r.km_inicio), "b": _v(r.km_fim),
                    "sb": _v(getattr(r, "secao", None))} for r in pts.sort_values("km_inicio").itertuples()]
        if _tem(pts) else [],
        "def": _defeitos(dados.get("defeitos"), sem),
        "insp": _inspecoes(dados.get("inspecao"), dados.get("midias"), refs.get("repositorios")),
    }


def html_guia(payload: dict) -> bytes:
    """Modelo + dados em JSON (</ escapado para não fechar o <script>)."""
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    modelo = MODELO.read_text(encoding="utf-8")
    if MARCA not in modelo:
        raise ValueError("core/guia_campo_modelo.html sem o marcador de dados")
    return modelo.replace(MARCA, js, 1).encode("utf-8")
