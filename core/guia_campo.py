# =============================================================================
# core/guia_campo.py — Guia de campo km a km (HTML autocontido, abre offline)
#
# Junta o que as visões 🛤️ Trecho e 📷 Inspeção mostram num arquivo só, para o
# técnico usar no celular durante as marcações: por km — SB, pátio,
# velocidade, restrições (via × ANTT), dormentes por equipamento, defeitos
# ativos e inspeções de campo; e os pontos principais (Top 10 curvas, Top 10
# tangentes, restrições ANTT e de via, pontos críticos C/T).
#
# Lançamento de campo (aba "Lançar" do HTML): o técnico registra no celular o
# que encontra — um lançamento = uma futura nota SAP — e gera um Excel no
# próprio aparelho. Daqui saem o catálogo de anomalias (notas VP reais), os
# limites de geometria por classe de velocidade e o layout do Excel
# (COLUNAS_SAP = modelo de carga do SAP; COLUNAS_SENTINEL = detalhe que volta
# para o Sentinel). Os lançamentos ficam no aparelho até o técnico gerar/enviar
# o Excel; voltam para cá pelo upload de core/parser_coleta.py (itp_coleta_campo).
#
# Funções puras (sem Streamlit/banco):
#   montar_guia(dados, refs, ...) -> dict (vai como JSON dentro do HTML)
#   html_guia(payload) -> bytes   (core/guia_campo_modelo.html + dados embutidos)
#   arquivos_web() -> dict        (página https SEM dados, para o GPS do celular)
# Sem biblioteca externa no HTML: funciona sem internet.
# =============================================================================

import json
import struct
import zlib
from datetime import datetime
from pathlib import Path

import pandas as pd

from core.anomalias_sap import ANOMALIAS_VP_SAP
from core.analise_trecho import TRECHO_KM, faixas_sb, perfil_trecho, restricoes_trecho, sb_pelo_km
from core.eventos_restricao import motivo_legivel
from core.glossarios import GLOSSARIO_DEFEITOS
from core.parser_inspecao import montar_link, nivel_gravidade
from core.plano_itirapina import top_n

MODELO = Path(__file__).resolve().with_name("guia_campo_modelo.html")
MARCA = "/*__DADOS__*/null"
MODELO_WEB = MODELO.with_name("guia_campo_web.html")
# Endereço https do guia (GitHub Pages). Só o programa fica público; os dados do
# trecho continuam no arquivo baixado do Sentinel, que o técnico carrega lá.
GUIA_WEB_URL = "https://jcopaz.github.io/guia-campo/"
FORMATO = 1   # sobe quando o JSON muda de um jeito que a página antiga não lê


# region ====================== Lançamento de campo: catálogo, limites, Excel ====

# Famílias de VIA oferecidas no formulário (prefixo do código → família). Mais
# largo que FAMILIAS_VP de propósito: FX, DA, DP e SU existem nas notas reais.
FAMILIAS_CAMPO = {
    "DM": "Dormente", "DO": "Dormente", "DA": "Dormente", "DP": "Dormente", "DC": "Dormente", "AM": "AMV",
    "TR": "Trilho",
    "CS": "Cota Salvaguarda", "LA": "Lastro", "TJ": "Junta", "GE": "Geometria", "FX": "Fixação",
    "SD": "Solda", "GM": "Geral Manutenção", "SU": "Sucata",
}
PRIORIDADES = ("1-Muito alta", "2-Alta", "3-Média", "4-Baixa")   # só as 4 oficiais
BITOLA = "Larga"
BITOLA_NOMINAL_MM = 1600

# Medidas de geometria do formulário: (chave, rótulo, parâmetro em
# itp_limites_geometria, código da anomalia). Nivelamento não tem limite na
# tabela: o técnico escolhe a prioridade. GE15 (variação rápida) vem do
# glossário — não aparece nas notas de hoje.
GEOMETRIA = (
    ("bitola_aberta", "Bitola aberta", "bitola_aberta_estatica", "GE01"),
    ("bitola_fechada", "Bitola fechada", "bitola_fechada", "GE11"),
    ("variacao_bitola", "Variação rápida de bitola (5 m)", "variacao_rapida_bitola_5m", "GE15"),
    ("superelevacao", "Superelevação", "superelevacao_max_linha_tronco", "GE08"),
    ("torcao", "Torção (10 m)", "torcao_10m", "GE05"),
    ("empeno", "Empeno (20 m)", "empeno_20m", "GE06"),
    ("alinh_curva", "Alinhamento em curva (corda 20 m)", "desalinhamento_curva_20m", "GE09"),
    ("alinh_tangente", "Alinhamento em tangente (corda 20 m)", "desalinhamento_tangente_corda_20m", "GE09"),
    ("nivelamento", "Nivelamento", None, "GE03"),
)
# Sugestão de prioridade da geometria (PROPOSTA a confirmar): acima do limite
# da classe do km → REGRA_PRIORIDADE["classe"]; acima até do limite da classe
# mais lenta (C.1, 0–15 km/h) → REGRA_PRIORIDADE["c1"]. Dentro do limite não
# gera lançamento.
REGRA_PRIORIDADE = {"classe": "2-Alta", "c1": "1-Muito alta"}
# Valores fixos da carga do SAP e equipe padrão (decisões do Julio, 08/12/2026):
# tipo de nota sempre CT (corretiva), atividade YRD (inspeção de ronda), grupo de
# ativo OUTROS por enquanto.
FIXOS = {"equipe": "INSPEÇÃO RONDA", "grupo_ativo": "OUTROS", "tipo_nota": "CT", "tipo_atividade": "YRD"}

# Layout do Excel: (coluna, campo do lançamento). Trocar o layout = mexer só
# aqui. Os campos são os que o HTML monta em `linhaExcel()`; None = vazio.
# Aba 1 — carga de dados padrão do SAP ("Carga SAP.xlsx", 08/12/2026). ATIVO e
# ATIVO SAP ficam vazios por enquanto (os ativos do trecho ainda não estão
# cadastrados); curva/tangente aparece só no texto da DESCRIÇÃO SAP. TITULO =
# "KM<km> - <anomalia>". SB, linha, equipamento, GPS e fotos estão na aba 2.
ABA_SAP = "Carga de Dados Padrão SAP"
COLUNAS_SAP = (
    ("ID", None), ("COORDENAÇÃO", "sigla"), ("EQUIPE", "equipe"), ("TIPO DE NOTA", "tipo_nota"),
    ("TIPO DE ATIVIDADE", "tipo_atividade"), ("INTEGRANTES", "responsavel"), ("MATRÍCULA", "matricula"),
    ("DATA DE ABERTURA", "data"), ("PÁTIO", "patio"), ("ATIVO", None), ("ATIVO SAP", None),
    ("GRUPO ATIVO", "grupo_ativo"), ("KM INÍCIO", "km"), ("KM FIM", "km_fim"), ("DESCRIÇÃO", "descricao"),
    ("QUANTIDADE DA ANOMALIA", "quantidade_sap"), ("ANOMALIA", "anomalia"), ("CÓD ANOMALIA", "codigo"),
    ("TITULO", "titulo"), ("DESCRIÇÃO SAP", "descricao_sap"), ("PRIORIDADE", "prioridade"),
)
# Aba 2 — tudo o que o Sentinel precisa para casar depois com a nota aberta.
ABA_SENTINEL = "Sentinel"
COLUNAS_SENTINEL = (
    ("id_lancamento", "id"), ("data_hora", "data_hora"), ("responsavel", "responsavel"),
    ("matricula", "matricula"), ("equipe", "equipe"), ("km", "km"), ("km_fim", "km_fim"), ("linha", "linha"),
    ("sb", "sb"), ("patio", "patio"), ("equipamento_siv", "siv"), ("geometria_via", "ativo"),
    ("familia", "familia"), ("codigo_anomalia", "codigo"), ("anomalia", "anomalia"),
    ("prioridade", "prioridade"), ("prioridade_sugerida", "prioridade_sugerida"),
    ("quantidade", "quantidade"), ("parametro_geometria", "parametro"), ("medida_mm", "medida_mm"),
    ("limite_mm", "limite_mm"), ("classe_velocidade", "classe"), ("vma_kmh", "vma"),
    ("texto", "texto"), ("latitude", "lat"), ("longitude", "lon"), ("precisao_gps_m", "precisao"),
    ("fotos", "fotos"), ("base_guia", "base"), ("exportado_em", "exportado_em"),
)


def catalogo_anomalias(pares: pd.DataFrame | None) -> list:
    """
    [{c código, d descrição, f família, n notas}] das famílias de via, mais
    usadas primeiro. `pares` = code_codificacao × defeito_legivel × n (notas
    VP). A lista oficial do SAP (ANOMALIAS_VP_SAP) entra no fim com os códigos
    que ainda não apareceram em nota — e é a lista inteira se a consulta às
    notas falhar. Fora: códigos que não são de via e os de bitola métrica (o
    trecho é de bitola larga).
    """
    itens = {}
    if _tem(pares):
        for r in pares.sort_values("n", ascending=False).itertuples():
            cod, desc = str(r.code_codificacao or "").strip().upper(), str(r.defeito_legivel or "").strip()
            if cod and desc and cod not in itens:       # 1 descrição por código: a mais usada
                itens[cod] = (desc, int(r.n))
    for cod, desc in ANOMALIAS_VP_SAP.items():
        itens.setdefault(cod, (desc, 0))
    for _, _, _, cod in GEOMETRIA:                      # códigos que o formulário de geometria usa
        if cod not in itens and cod in GLOSSARIO_DEFEITOS:
            itens[cod] = (GLOSSARIO_DEFEITOS[cod], 0)
    out = [{"c": c, "d": d, "f": FAMILIAS_CAMPO[c[:2]], "n": n} for c, (d, n) in itens.items()
           if c[:2] in FAMILIAS_CAMPO and len(c) == 4 and c[2:].isdigit() and "métrica" not in d.lower()]
    return sorted(out, key=lambda x: (-x["n"], x["c"]))


def limites_geometria(limites: pd.DataFrame | None) -> dict:
    """{classes: [{c, a, b}] da mais lenta à mais rápida, par: {parâmetro: {classe: limite_mm}}}."""
    if not _tem(limites):
        return {"classes": [], "par": {}}
    lim = limites[limites["bitola"] == BITOLA] if "bitola" in limites.columns else limites
    usados = {p for _, _, p, _ in GEOMETRIA if p}
    cl = lim[["classe", "vel_min_kmh", "vel_max_kmh"]].drop_duplicates("classe").sort_values("vel_min_kmh")
    par = {}
    for r in lim[lim["parametro"].isin(usados) & lim["limite_mm"].notna()].itertuples():
        par.setdefault(r.parametro, {})[r.classe] = abs(float(r.limite_mm))
    return {"classes": [{"c": r.classe, "a": _v(r.vel_min_kmh, 0), "b": _v(r.vel_max_kmh, 0)}
                        for r in cl.itertuples()], "par": par}


def _lancar(refs: dict, catalogo: pd.DataFrame | None) -> dict:
    cat = catalogo_anomalias(catalogo)
    return {
        "cat": cat, "origem": "notas" if any(c["n"] for c in cat) else "glossario",
        "prioridades": list(PRIORIDADES),
        "geo": [{"k": k, "rot": rot, "par": par, "cod": cod} for k, rot, par, cod in GEOMETRIA],
        "lim": limites_geometria(refs.get("limites")),
        "regra": REGRA_PRIORIDADE, "nominal": BITOLA_NOMINAL_MM, "fixos": FIXOS,
        "xlsx": {"sap": [ABA_SAP, [list(c) for c in COLUNAS_SAP]],
                 "sentinel": [ABA_SENTINEL, [list(c) for c in COLUNAS_SENTINEL]]},
    }

# endregion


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
                data_base=None, versao: str = "", catalogo: pd.DataFrame | None = None) -> dict:
    """
    `q` = quadro por equipamento (plano × base × execução); `vagao` = defeitos do
    Vagão que pedem < 35 km/h com a coluna `coberto` (navegacao._vagao);
    `catalogo` = pares código × descrição × n das notas VP (aba "Lançar").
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
                 "app": "MRS Sentinel", "web": GUIA_WEB_URL, "formato": FORMATO,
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
        "lancar": _lancar(refs, catalogo),
    }


def html_guia(payload: dict) -> bytes:
    """Modelo + dados em JSON (</ escapado para não fechar o <script>)."""
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    modelo = MODELO.read_text(encoding="utf-8")
    if MARCA not in modelo:
        raise ValueError("core/guia_campo_modelo.html sem o marcador de dados")
    return modelo.replace(MARCA, js, 1).encode("utf-8")


# region ====================== Versão https (GPS do celular) ====================
# O Chrome só libera o GPS em página https. A página publicada leva só o programa
# (nenhum dado nem nome da empresa); o técnico escolhe nela o arquivo do Guia, que
# fica guardado no aparelho. Gerar a pasta: scripts/gerar_guia_web.py.

_SW = """// Guarda a página no aparelho: abre sem internet e se atualiza quando há rede.
const C = "guia-campo";
self.addEventListener("install", e => {
  e.waitUntil(caches.open(C).then(c => c.addAll(["./", "manifest.webmanifest", "icone-192.png", "icone-512.png"])));
  self.skipWaiting();
});
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(C), guardado = await c.match(r, {ignoreSearch: true});
    const rede = fetch(r).then(x => { if (x.ok) c.put(r, x.clone()); return x; });
    if (!guardado) return rede;
    // sinal fraco no trecho: espera a rede só 3 s e usa o que está guardado
    return Promise.race([rede, new Promise(ok => setTimeout(ok, 3000))]).then(x => x && x.ok ? x : guardado, () => guardado);
  })());
});
"""


def _icone(n: int) -> bytes:
    """PNG n×n sem biblioteca: fundo azul com dois trilhos e dormentes brancos."""
    azul, branco = b"\x1e\x3a\x5f", b"\xff\xff\xff"
    u = n / 16
    def cor(x, y):
        trilho = 5 <= x / u < 6 or 10 <= x / u < 11
        dormente = 3.5 <= x / u < 12.5 and (y / u) % 3 >= 2 and 2 <= y / u < 14
        return branco if (trilho and 2 <= y / u < 14) or dormente else azul
    linhas = b"".join(b"\x00" + b"".join(cor(x, y) for x in range(n)) for y in range(n))
    def bloco(tipo, dado):
        return struct.pack(">I", len(dado)) + tipo + dado + struct.pack(">I", zlib.crc32(tipo + dado))
    return (b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(linhas, 9)) + bloco(b"IEND", b""))


def arquivos_web() -> dict[str, bytes]:
    """Arquivos da página https: o programa do guia sem dados + o que a faz abrir offline."""
    pagina = MODELO.read_text(encoding="utf-8")
    for de, para in (
        (MARCA, "window.__DADOS__"),
        ("<body>", '<body class="sem-dados">'),
        ('<script>\n"use strict";', '<script type="text/plain" id="prog">\n"use strict";'),
        ('<meta name="viewport" content="width=device-width, initial-scale=1">',
         '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
         '<meta name="robots" content="noindex">\n<meta name="theme-color" content="#1e3a5f">\n'
         '<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icone-192.png">'),
        ("</body>", MODELO_WEB.read_text(encoding="utf-8").replace("__FORMATO__", str(FORMATO)) + "</body>"),
    ):
        if pagina.count(de) != 1:
            raise ValueError(f"core/guia_campo_modelo.html: esperava um único {de!r}")
        pagina = pagina.replace(de, para)
    manifesto = {"name": "Guia de campo", "short_name": "Guia de campo", "lang": "pt-BR", "start_url": "./",
                 "scope": "./", "display": "standalone", "background_color": "#f1f5f9", "theme_color": "#1e3a5f",
                 "icons": [{"src": f"icone-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]}
    return {
        "index.html": pagina.encode("utf-8"),
        "sw.js": _SW.encode("utf-8"),
        "manifest.webmanifest": json.dumps(manifesto, ensure_ascii=False, indent=1).encode("utf-8"),
        "icone-192.png": _icone(192), "icone-512.png": _icone(512),
        ".nojekyll": b"",
        "README.md": ("# Guia de campo\n\nPágina de apoio para uso em campo. Ela não contém dados: "
                      "cada pessoa carrega no próprio aparelho o arquivo que recebeu.\n").encode("utf-8"),
    }
# endregion
