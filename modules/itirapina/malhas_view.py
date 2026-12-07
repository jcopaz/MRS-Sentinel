# =============================================================================
# modules/itirapina/malhas_view.py — Tabela de malhas de dormentes (M1..M10+)
#
# Usada no painel da janela (🛤️ Trecho, por equipamento) e no quadro por
# região (🎯 Travamento, por SB ou ponto crítico). Mostra dormentes (N ×
# ocorrências) ou ocorrências; linha TOTAL e Excel com os dois.
# =============================================================================

import pandas as pd
import streamlit as st

from core.exportacao import gerar_excel_bytes
from core.malhas_dormentes import MALHAS, com_total, rotulo

NC = st.column_config.NumberColumn
LEGENDA = ("Malha N = N dormentes inservíveis seguidos entre 2 bons (M1 = 1/0/1, M3 = 1/0/0/0/1). "
           "Dormentes = N × ocorrências; M10+ = 10 ou mais (dormentes contados como 10).")


def _excel(t: pd.DataFrame, chaves: dict, no_fim: dict) -> bytes:
    nomes = {**chaves, "km_inicio": "km de", "km_fim": "km até", "ext_km": "Extensão (km)",
             **{f"occ_{n}": f"{rotulo(n)} ocorrências" for n in MALHAS},
             **{f"dorm_{n}": f"{rotulo(n)} dormentes{' (mínimo)' if n == MALHAS[-1] else ''}" for n in MALHAS},
             "dorm_malha": "Dormentes em malha", "occ_crit": "Malhas ≥3 (ocorrências)",
             "dorm_crit": "Dormentes em malha ≥3", "dorm_km": "Dormentes em malha/km",
             "crit_km": "Malhas ≥3/km", **no_fim}
    return gerar_excel_bytes(t[[c for c in nomes if c in t.columns]].rename(columns=nomes), "Malhas")


def tabela_malhas_ui(t: pd.DataFrame, chaves: dict, key: str, arquivo: str, altura: int = 320,
                     no_fim: dict | None = None) -> None:
    """
    `t` vem de core.malhas_dormentes.tabela_malhas; `chaves` = coluna → rótulo
    do agrupamento; `no_fim` = colunas de texto mostradas por último (ex.: SB).
    """
    no_fim = no_fim or {}
    if t is None or t.empty:
        st.caption("Sem prospecção de dormentes aqui.")
        return
    modo = st.segmented_control("Mostrar", ["Dormentes", "Ocorrências"], default="Dormentes",
                                key=f"{key}_modo") or "Dormentes"
    p = "dorm" if modo == "Dormentes" else "occ"
    tt = com_total(t, next(iter(chaves)))
    cols = list(chaves) + ["km_inicio", "km_fim"] + [f"{p}_{n}" for n in MALHAS] + \
        ["dorm_malha", "dorm_crit", "dorm_km", "crit_km"] + list(no_fim)
    cfg = {**chaves, **no_fim,
           "km_inicio": NC("km de", format="%.1f"), "km_fim": NC("km até", format="%.1f"),
           **{f"{p}_{n}": NC(rotulo(n), format="%d", help=f"{n}{' ou mais' if n == MALHAS[-1] else ''} "
                             f"inservíveis seguidos — {modo.lower()}") for n in MALHAS},
           "dorm_malha": NC("Dorm. em malha", format="%d"),
           "dorm_crit": NC("Dorm. malha ≥3", format="%d", help="Dormentes em malhas de 3 ou mais."),
           "dorm_km": NC("Dorm./km", format="%.0f", help="Dormentes em malha por km de linha."),
           "crit_km": NC("Malhas ≥3/km", format="%.1f", help="Ocorrências de malha ≥ 3 por km de linha.")}
    st.dataframe(tt[cols], hide_index=True, use_container_width=True, height=altura, column_config=cfg)
    st.caption(LEGENDA)
    st.download_button("📥 Excel", _excel(tt, chaves, no_fim), file_name=arquivo, key=f"{key}_xls")
