# =============================================================================
# core/malhas_dormentes.py — Malhas de dormentes inservíveis por região
#
# Regra da Engenharia: "Malha N" = nº de OCORRÊNCIAS (clusters) de N
# dormentes inservíveis seguidos entre 2 bons (Malha 1 = 1/0/1, Malha 3 =
# 1/0/0/0/1). Dormentes da malha = N × ocorrências. Malha 10 = 10 ou mais
# (a Rev 1 traz "≥ 10"), então os dormentes dela são um piso.
# Conferido na planilha de jun/2026: Σ N × Malha N = 58.390 contra 58.420
# inservíveis (bate em 96% dos equipamentos; a diferença são as juntas).
#
# Exporta:
#   tabela_malhas(dorm, por) -> DataFrame agregado (ocorrências e dormentes
#                               por malha, total, ≥ 3 e densidade por km)
# =============================================================================

import numpy as np
import pandas as pd

MALHAS = tuple(range(1, 11))
CRITICA = 3   # malha crítica = 3 ou mais inservíveis seguidos


def rotulo(n: int) -> str:
    return f"M{n}+" if n == MALHAS[-1] else f"M{n}"


def tabela_malhas(dorm: pd.DataFrame, por: list[str]) -> pd.DataFrame:
    """
    Agrupa a prospecção por `por` (ex.: ["sb"], ["equipamento_siv", "linha"]).
    Colunas: occ_N e dorm_N (N = 1..10), ext_km, dorm_malha (Σ dormentes em
    malha), occ_crit / dorm_crit (malhas ≥ 3), dorm_km e crit_km (por km).
    """
    if dorm is None or dorm.empty:
        return pd.DataFrame()
    d = dorm.copy()
    for n in MALHAS:
        c = f"malha_{n}"
        d[f"occ_{n}"] = pd.to_numeric(d[c], errors="coerce").fillna(0) if c in d.columns else 0
        d[f"dorm_{n}"] = d[f"occ_{n}"] * n
    for c in ("km_inicio", "km_fim"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["ext_km"] = (d["km_fim"] - d["km_inicio"]).abs()
    for k in por:
        d[k] = d[k].fillna("—")
    num = ["ext_km"] + [f"{p}_{n}" for n in MALHAS for p in ("occ", "dorm")]
    g = d.groupby(por, sort=False).agg(km_inicio=("km_inicio", "min"), km_fim=("km_fim", "max"),
                                       **{c: (c, "sum") for c in num}).reset_index()
    g["dorm_malha"] = sum(g[f"dorm_{n}"] for n in MALHAS)
    g["occ_crit"] = sum(g[f"occ_{n}"] for n in MALHAS if n >= CRITICA)
    g["dorm_crit"] = sum(g[f"dorm_{n}"] for n in MALHAS if n >= CRITICA)
    ext = g["ext_km"].replace(0, np.nan)
    g["dorm_km"] = g["dorm_malha"] / ext
    g["crit_km"] = g["occ_crit"] / ext
    return g.sort_values("km_inicio").reset_index(drop=True)


def com_total(t: pd.DataFrame, col_rotulo: str) -> pd.DataFrame:
    """Acrescenta a linha TOTAL (densidades recalculadas pela extensão somada)."""
    if t.empty:
        return t
    s = {c: t[c].sum() for c in t.select_dtypes("number").columns}
    s["km_inicio"], s["km_fim"] = t["km_inicio"].min(), t["km_fim"].max()
    ext = s["ext_km"] or np.nan
    s["dorm_km"], s["crit_km"] = s["dorm_malha"] / ext, s["occ_crit"] / ext
    s[col_rotulo] = "TOTAL"
    return pd.concat([t, pd.DataFrame([s])], ignore_index=True)
