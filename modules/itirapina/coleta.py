# =============================================================================
# modules/itirapina/coleta.py — Lançamentos de campo (visão ⚙️ Dados)
#
# O que os técnicos lançaram no celular pelo Guia de campo (itp_coleta_campo,
# série contínua, sem base): envio dos arquivos "Coleta_ITP_….xlsx" que chegam
# na pasta do OneDrive (core/parser_coleta.py), tabela com filtro, Excel e
# exclusão. Cada lançamento é uma futura nota SAP — nada disso vai para `notas`.
# Fotos não entram: só o nome dos arquivos.
# =============================================================================

import pandas as pd
import streamlit as st

from auth.session import get_id
from core.exportacao import gerar_excel_bytes
from core.parser_coleta import ler_coleta
from database.queries import log_acesso
from database.queries_prospeccao import TRECHO_ITIRAPINA, TabelaAusente
from database.queries_trecho import apagar_coleta, get_coleta, salvar_coleta

MSG_TABELA = ("⚙️ Tabela `itp_coleta_campo` ausente — rode `database/schema_itirapina_coleta.sql` "
              "no SQL Editor do Supabase.")
VISTA = {"data_hora": "Data", "km": "km", "linha": "Linha", "sb": "SB", "anomalia": "Anomalia",
         "codigo_anomalia": "Cód.", "prioridade": "Prioridade", "quantidade": "Qtd.", "medida_mm": "Medida (mm)",
         "limite_mm": "Limite (mm)", "equipamento_siv": "Equipamento", "responsavel": "Responsável",
         "texto": "Observação", "latitude": "Lat.", "longitude": "Long."}


def _cfg() -> dict:
    return {**VISTA, "data_hora": st.column_config.DatetimeColumn("Data", format="DD/MM/YYYY HH:mm"),
            "km": st.column_config.NumberColumn("km", format="%.3f")}


def carregar_coleta() -> tuple[pd.DataFrame, str | None]:
    try:
        c = get_coleta(TRECHO_ITIRAPINA)
    except TabelaAusente:
        return pd.DataFrame(), MSG_TABELA
    except Exception as ex:
        return pd.DataFrame(), f"❌ Erro ao ler `itp_coleta_campo`: {ex}"
    if not c.empty:
        c["data_hora"] = pd.to_datetime(c["data_hora"], errors="coerce")
        for col in ("km", "km_fim", "quantidade", "medida_mm", "limite_mm", "latitude", "longitude"):
            c[col] = pd.to_numeric(c[col], errors="coerce")
    return c, None


def _upload() -> None:
    arqs = st.file_uploader("Arquivos Coleta_ITP_… gerados no Guia (.xlsx, ou o .csv que termina em _Sentinel)",
                            type=["xlsx", "csv"], accept_multiple_files=True, key="col_up")
    if not arqs:
        return
    partes = []
    for a in arqs:
        if a.name.lower().endswith("_sap.csv"):      # par do _Sentinel.csv: é a carga do SAP, não entra aqui
            continue
        df, avisos = ler_coleta(a, a.name)
        for av in avisos:
            st.warning(av)
        partes.append(df)
    if not partes:
        st.info("O arquivo _SAP.csv é a carga do SAP. Aqui entra o par dele, que termina em _Sentinel.csv.")
        return
    df = pd.concat(partes, ignore_index=True).drop_duplicates(["id_lancamento", "responsavel"], keep="last")
    if df.empty:
        return
    st.caption(f"{len(df)} lançamento(s) em {len(arqs)} arquivo(s). Os que já estão no Sentinel são atualizados, "
               "não duplicados.")
    st.dataframe(df[[c for c in VISTA if c in df.columns]], hide_index=True, use_container_width=True, height=220,
                 column_config=_cfg())
    if st.button("✅ Gravar lançamentos", key="col_ok", type="primary"):
        try:
            n = salvar_coleta(TRECHO_ITIRAPINA, df, get_id())
        except TabelaAusente:
            st.error(MSG_TABELA)
            return
        except Exception as ex:
            st.error(f"Erro ao gravar: {ex}")
            return
        log_acesso(get_id(), "upload_coleta_itirapina", {"registros": n})
        st.success(f"✅ {n} lançamento(s) gravados (repetidos atualizados).")
        st.rerun()


def tabela_coleta(c: pd.DataFrame, altura: int = 300) -> None:
    """Só leitura — também usada no painel da visão 🛤️ Trecho."""
    st.dataframe(c[[k for k in VISTA if k in c.columns]].sort_values("km"), hide_index=True,
                 use_container_width=True, height=altura,
                 column_config=_cfg())


def render_coleta(pode_editar: bool) -> None:
    c, aviso = carregar_coleta()
    if aviso:
        st.warning(aviso)
    if pode_editar:
        with st.expander("📤 Carregar lançamentos do Guia de campo", expanded=c.empty):
            _upload()
    if c.empty:
        if not aviso:
            st.info("📭 Nenhum lançamento de campo carregado ainda.")
        return
    c1, c2 = st.columns([2, 3])
    prios = c1.multiselect("Prioridade", sorted(c["prioridade"].dropna().unique()), key="col_f_prio",
                           placeholder="Todas")
    ini, fim = c["data_hora"].min().date(), c["data_hora"].max().date()
    per = c2.date_input("Período", (ini, fim), format="DD/MM/YYYY", key="col_f_per")
    f = c[c["prioridade"].isin(prios)] if prios else c
    if isinstance(per, tuple) and len(per) == 2:
        f = f[(f["data_hora"].dt.date >= per[0]) & (f["data_hora"].dt.date <= per[1])]
    st.caption(f"{len(f)} lançamento(s) · " + " · ".join(
        f"{p} {n}" for p, n in f["prioridade"].fillna("—").value_counts().sort_index().items()))
    cols = ["id"] + [k for k in VISTA if k in f.columns]
    if pode_editar:
        tab = f[cols].sort_values("data_hora", ascending=False)
        tab.insert(0, "apagar", False)
        ed = st.data_editor(tab, hide_index=True, use_container_width=True, height=320, key="col_tab",
                            disabled=[x for x in tab.columns if x != "apagar"],
                            column_config={"id": None, "apagar": "Apagar", **_cfg()})
        ids = ed.loc[ed["apagar"], "id"].tolist()
        if ids and st.button(f"🗑️ Apagar {len(ids)} lançamento(s)", key="col_del"):
            apagar_coleta(ids)
            log_acesso(get_id(), "apagar_coleta_itirapina", {"ids": ids})
            st.rerun()
    else:
        tabela_coleta(f, 320)
    st.download_button("📥 Excel", gerar_excel_bytes(f.drop(columns=["id", "trecho", "enviado_por"], errors="ignore"),
                                                     "Lancamentos"),
                       file_name="lancamentos_campo_itirapina.xlsx", key="col_xls")
