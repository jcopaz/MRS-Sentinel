# =============================================================================
# core/parser_coleta.py — Lançamentos de campo que voltam do Guia
#
# ler_coleta(arquivo, nome) → (df, avisos), pura. Lê o que a aba "Lançar" do
# Guia de campo gera no celular: o .xlsx do "Gerar Excel" (aba "Sentinel") ou o
# "..._Sentinel.csv" do "Enviar" (o Android não compartilha .xlsx). As colunas são as de
# core/guia_campo.COLUNAS_SENTINEL — o layout tem uma fonte só.
# =============================================================================

import pandas as pd

from core.guia_campo import ABA_SENTINEL, COLUNAS_SENTINEL

COLUNAS = [c for c, _ in COLUNAS_SENTINEL]
NUMERICAS = ("km", "km_fim", "quantidade", "medida_mm", "limite_mm", "vma_kmh",
             "latitude", "longitude", "precisao_gps_m")
DATAS = ("data_hora", "exportado_em")


def _texto(s: pd.Series) -> pd.Series:
    """Texto limpo; vazio vira None."""
    t = s.astype("string").str.strip()
    return t.mask(t.isna() | (t == ""), None).astype(object)


def ler_coleta(arquivo, nome: str = "") -> tuple[pd.DataFrame, list[str]]:
    vazio = pd.DataFrame(columns=COLUNAS)
    try:
        if str(nome).lower().endswith(".csv"):
            df = pd.read_csv(arquivo, sep=";", dtype=object, encoding="utf-8-sig")
        else:
            abas = pd.read_excel(arquivo, sheet_name=None, dtype=object)
            if ABA_SENTINEL not in abas:
                return vazio, [f"{nome or 'Arquivo'}: sem a aba “{ABA_SENTINEL}” — não é um arquivo gerado pelo Guia de campo."]
            df = abas[ABA_SENTINEL]
    except Exception as e:
        return vazio, [f"{nome or 'Arquivo'}: não consegui ler ({e})."]
    faltam = [c for c in COLUNAS if c not in df.columns]
    if faltam:
        return vazio, [f"{nome or 'Arquivo'}: faltam colunas ({', '.join(faltam[:5])}"
                       f"{'…' if len(faltam) > 5 else ''}). Se for o .csv, use o que termina em _{ABA_SENTINEL}.csv."]
    df = df[COLUNAS].copy()
    for c in NUMERICAS:
        df[c] = pd.to_numeric(df[c].astype("string").str.replace(",", ".", regex=False), errors="coerce")
    for c in DATAS:      # texto do Guia; quem abriu e salvou no Excel pode ter virado data de verdade
        texto = pd.to_datetime(df[c].astype("string"), format="%d/%m/%Y %H:%M", errors="coerce")
        nativa = pd.to_datetime(df[c].map(lambda v: v if hasattr(v, "year") else None), errors="coerce")
        df[c] = texto.fillna(nativa)
    for c in COLUNAS:
        if c not in NUMERICAS and c not in DATAS:
            df[c] = _texto(df[c])
    df["responsavel"] = df["responsavel"].fillna("")
    df["matricula"] = df["matricula"].str.replace(r"\.0$", "", regex=True)      # lida como número no Excel
    avisos = []
    ok = df["id_lancamento"].notna() & df["km"].notna() & df["data_hora"].notna()
    if (~ok).any():
        avisos.append(f"{nome or 'Arquivo'}: {int((~ok).sum())} linha(s) sem id, km ou data foram ignoradas.")
    df = df[ok].drop_duplicates(["id_lancamento", "responsavel"], keep="last").reset_index(drop=True)
    return df, avisos
